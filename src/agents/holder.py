"""Holder Concentration Agent — analyzes token distribution."""

from typing import Optional

from src.models import TokenInfo, HolderReport


class HolderAgent:
    """Agent that analyzes holder concentration and whale distribution."""

    def __init__(self, rpc_url: str = "https://eth.llamarpc.com", whale_threshold: float = 1.0):
        self.rpc_url = rpc_url
        self.whale_threshold = whale_threshold

    def analyze(self, token: TokenInfo, holders: Optional[list] = None) -> HolderReport:
        """Run holder concentration analysis."""
        if not holders:
            holders = self._fetch_holders(token)

        if not holders:
            return HolderReport(
                total_holders=0,
                top10_pct=0,
                top50_pct=0,
                gini=0,
                whale_threshold=self.whale_threshold,
                findings=["No holder data available"],
            )

        # Sort by balance descending
        holders.sort(key=lambda x: x["balance"], reverse=True)
        total_supply = sum(h["balance"] for h in holders)

        if total_supply == 0:
            return HolderReport(
                total_holders=len(holders),
                top10_pct=0,
                top50_pct=0,
                gini=0,
                whale_threshold=self.whale_threshold,
                findings=["Zero total supply"],
            )

        # Calculate concentrations
        top10_bal = sum(h["balance"] for h in holders[:10])
        top50_bal = sum(h["balance"] for h in holders[:50])
        top10_pct = (top10_bal / total_supply) * 100
        top50_pct = (top50_bal / total_supply) * 100

        # Gini coefficient
        gini = self._calc_gini([h["balance"] for h in holders])

        # Identify whales
        whales = [
            {"address": h["address"], "pct": (h["balance"] / total_supply) * 100}
            for h in holders
            if (h["balance"] / total_supply) * 100 >= self.whale_threshold
        ]

        findings = []
        if top10_pct > 80:
            findings.append(f"EXTREME CONCENTRATION: Top 10 hold {top10_pct:.1f}% of supply")
        elif top10_pct > 50:
            findings.append(f"HIGH CONCENTRATION: Top 10 hold {top10_pct:.1f}% of supply")

        if gini > 0.9:
            findings.append(f"GINI: {gini:.3f} — extremely unequal distribution")
        elif gini > 0.7:
            findings.append(f"GINI: {gini:.3f} — concentrated distribution")

        if len(whales) > 5:
            findings.append(f"WHALES: {len(whales)} wallets hold ≥{self.whale_threshold}% each")

        return HolderReport(
            total_holders=len(holders),
            top10_pct=top10_pct,
            top50_pct=top50_pct,
            gini=gini,
            whale_threshold=self.whale_threshold,
            whales=whales,
            findings=findings,
        )

    def _fetch_holders(self, token: TokenInfo) -> list:
        """Fetch holders from API (placeholder — needs real API)."""
        return []

    @staticmethod
    def _calc_gini(balances: list) -> float:
        """Calculate Gini coefficient from balance list."""
        if not balances or len(balances) < 2:
            return 0.0
        sorted_bal = sorted(balances)
        n = len(sorted_bal)
        total = sum(sorted_bal)
        if total == 0:
            return 0.0
        cumulative = 0
        gini_sum = 0
        for i, val in enumerate(sorted_bal):
            cumulative += val
            gini_sum += (2 * (i + 1) - n - 1) * val
        return gini_sum / (n * total)
