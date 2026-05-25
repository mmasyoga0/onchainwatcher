"""Liquidity Depth Agent — analyzes DEX liquidity pools."""

from typing import Optional

from src.models import TokenInfo, LiquidityReport


class LiquidityAgent:
    """Agent that analyzes liquidity depth and lock status across DEXes."""

    def __init__(self, rpc_url: str = "https://eth.llamarpc.com"):
        self.rpc_url = rpc_url

    def analyze(self, token: TokenInfo, pools: Optional[list] = None) -> LiquidityReport:
        """Run liquidity depth analysis."""
        if not pools:
            pools = self._fetch_pools(token)

        if not pools:
            return LiquidityReport(
                total_usd=0,
                pool_count=0,
                locked_pct=0,
                unlocked_usd=0,
                locked_usd=0,
                findings=["No liquidity pools found"],
            )

        total_usd = sum(p.get("liquidity_usd", 0) for p in pools)
        locked_usd = sum(
            p.get("liquidity_usd", 0)
            for p in pools
            if p.get("locked", False)
        )
        unlocked_usd = total_usd - locked_usd
        locked_pct = (locked_usd / total_usd * 100) if total_usd > 0 else 0

        # DEX breakdown
        dex_breakdown = {}
        for p in pools:
            dex = p.get("dex", "unknown")
            if dex not in dex_breakdown:
                dex_breakdown[dex] = 0
            dex_breakdown[dex] += p.get("liquidity_usd", 0)

        findings = []
        if total_usd < 10_000:
            findings.append(f"LOW LIQUIDITY: Only ${total_usd:,.0f} across {len(pools)} pools")
        elif total_usd < 100_000:
            findings.append(f"MODERATE LIQUIDITY: ${total_usd:,.0f} across {len(pools)} pools")

        if locked_pct < 50 and total_usd > 0:
            findings.append(f"UNLOCKED RISK: Only {locked_pct:.1f}% of liquidity is locked")
        elif locked_pct >= 90:
            findings.append(f"LOCKED: {locked_pct:.1f}% of liquidity is locked ✓")

        # Check for single pool dependency
        if len(pools) == 1:
            findings.append("SINGLE POOL: All liquidity in one pool — high rug risk")

        return LiquidityReport(
            total_usd=total_usd,
            pool_count=len(pools),
            locked_pct=locked_pct,
            unlocked_usd=unlocked_usd,
            locked_usd=locked_usd,
            dex_breakdown=dex_breakdown,
            findings=findings,
        )

    def _fetch_pools(self, token: TokenInfo) -> list:
        """Fetch pools from DEX APIs (placeholder — needs real API)."""
        return []
