#!/usr/bin/env python3
"""OnchainWatcher REST API Server — FastAPI-based token analysis endpoint."""

import os
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from src.agents.orchestrator import Orchestrator
from src.core.config import Config
from src.models import TokenInfo

app = FastAPI(
    title="OnchainWatcher API",
    description="AI-powered multi-chain token analysis",
    version="1.0.0",
)

config = Config(os.getenv("ONCHAINWATCHER_CONFIG"))
orchestrator = Orchestrator(config)


class AnalyzeRequest(BaseModel):
    address: str
    chain: str = "ethereum"


class AnalyzeResponse(BaseModel):
    token: str
    chain: str
    risk_score: float
    risk_level: str
    holder_top10_pct: float
    gini: float
    liquidity_usd: float
    overall_score: float
    recommendation: str
    findings: list


@app.get("/health")
def health():
    return {"status": "ok", "version": "1.0.0"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze_token(req: AnalyzeRequest):
    """Analyze a token contract and return risk/holder/liquidity report."""
    token = TokenInfo(
        address=req.address,
        name="",
        symbol="",
        decimals=18,
        total_supply=0,
        chain=req.chain,
    )
    report = orchestrator.analyze(token)
    return AnalyzeResponse(
        token=report.token.address,
        chain=report.token.chain,
        risk_score=report.risk.score,
        risk_level=report.risk.level,
        holder_top10_pct=report.holders.top10_pct,
        gini=report.holders.gini,
        liquidity_usd=report.liquidity.total_usd,
        overall_score=report.overall_score,
        recommendation=report.recommendation,
        findings=(
            report.risk.findings
            + report.holders.findings
            + report.liquidity.findings
        ),
    )


@app.get("/usage")
def get_usage():
    """Get token usage statistics."""
    from src.core.tracker import TokenTracker
    tracker = TokenTracker(config.db_path)
    return {
        "total": tracker.get_total_usage(),
        "daily": tracker.get_daily_summary(7),
        "agents": tracker.get_agent_breakdown(),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=config.api_host, port=config.api_port)
