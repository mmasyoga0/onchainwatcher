"""Multi-Agent Orchestrator — coordinates risk, holder, and liquidity agents."""

import time
from datetime import datetime, timezone
from typing import Optional

from src.agents.risk import RiskAgent
from src.agents.holder import HolderAgent
from src.agents.liquidity import LiquidityAgent
from src.core.config import Config
from src.core.tracker import TokenTracker
from src.models import TokenInfo, FullReport


class Orchestrator:
    """Coordinates all analysis agents and produces unified report."""

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.risk_agent = RiskAgent(self.config.rpc_url)
        self.holder_agent = HolderAgent(
            self.config.rpc_url,
            whale_threshold=self.config.whale_threshold,
        )
        self.liquidity_agent = LiquidityAgent(self.config.rpc_url)
        self.tracker = TokenTracker(self.config.db_path)

    def analyze(self, token: TokenInfo) -> FullReport:
        """Run all agents in sequence and combine results."""
        start = time.time()

        risk = self.risk_agent.analyze(token)
        holders = self.holder_agent.analyze(token)
        liquidity = self.liquidity_agent.analyze(token)

        # Weighted overall score
        overall = (
            risk.score * 0.40
            + max(0, 100 - holders.top10_pct) * 0.30
            + min(100, liquidity.total_usd / 10_000) * 0.30
        )

        if overall >= 70:
            recommendation = "SAFE"
        elif overall >= 45:
            recommendation = "CAUTION"
        else:
            recommendation = "AVOID"

        duration_ms = int((time.time() - start) * 1000)

        # Log to tracker
        self.tracker.log_analysis(
            token.address,
            overall,
            recommendation,
            duration_ms,
            token.chain,
        )

        return FullReport(
            token=token,
            risk=risk,
            holders=holders,
            liquidity=liquidity,
            overall_score=round(overall, 1),
            recommendation=recommendation,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
