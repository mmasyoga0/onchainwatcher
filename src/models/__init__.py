"""Token analysis models."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TokenInfo:
    """Basic token metadata from on-chain."""
    address: str
    name: str
    symbol: str
    decimals: int
    total_supply: float
    chain: str = "ethereum"
    deployer: Optional[str] = None
    creation_tx: Optional[str] = None
    verified: bool = False


@dataclass
class RiskReport:
    """Risk analysis output."""
    score: float          # 0-100, higher = safer
    level: str            # LOW / MEDIUM / HIGH / CRITICAL
    honeypot_risk: bool
    mint_risk: bool
    pause_risk: bool
    blacklist_risk: bool
    proxy_risk: bool
    ownership_renounced: bool
    findings: list = field(default_factory=list)


@dataclass
class HolderReport:
    """Holder concentration analysis."""
    total_holders: int
    top10_pct: float      # % supply held by top 10
    top50_pct: float      # % supply held by top 50
    gini: float           # 0-1, higher = more concentrated
    whale_threshold: float
    whales: list = field(default_factory=list)
    findings: list = field(default_factory=list)


@dataclass
class LiquidityReport:
    """Liquidity analysis output."""
    total_usd: float
    pool_count: int
    locked_pct: float     # % liquidity locked
    unlocked_usd: float
    locked_usd: float
    dex_breakdown: dict = field(default_factory=dict)
    findings: list = field(default_factory=list)


@dataclass
class FullReport:
    """Combined analysis from all agents."""
    token: TokenInfo
    risk: RiskReport
    holders: HolderReport
    liquidity: LiquidityReport
    overall_score: float
    recommendation: str   # SAFE / CAUTION / AVOID
    timestamp: str = ""
