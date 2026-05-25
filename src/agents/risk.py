"""Risk Detection Agent — analyzes smart contract risk indicators."""

import re
from typing import Optional

from src.models import TokenInfo, RiskReport


# Known dangerous function signatures
MINT_SIGNATURES = [
    "0x40c10f19",  # mint(address,uint256)
    "0xa0712d68",  # mint(uint256)
]

PAUSE_SIGNATURES = [
    "0x8456cb59",  # pause()
    "0x3f4ba83a",  # unpause()
]

BLACKLIST_SIGNATURES = [
    "0x44337ea1",  # addToBlacklist(address)
    "0x91b7f577",  # removeFromBlacklist(address)
    "0x7d4a32c0",  # setBlacklist(address,bool)
]


class RiskAgent:
    """Agent that scans smart contract bytecode and ABI for risk indicators."""

    def __init__(self, rpc_url: str = "https://eth.llamarpc.com"):
        self.rpc_url = rpc_url

    def analyze(self, token: TokenInfo, abi: Optional[list] = None) -> RiskReport:
        """Run full risk analysis on a token."""
        findings = []
        score = 100.0

        honeypot = self._check_honeypot(token, abi)
        if honeypot:
            score -= 30
            findings.append("HONEYPOT: Transfer restrictions detected")

        mint = self._check_mint(abi)
        if mint:
            score -= 15
            findings.append("MINT: Unlimited mint capability found")

        pause = self._check_pause(abi)
        if pause:
            score -= 10
            findings.append("PAUSE: Contract can be paused by owner")

        blacklist = self._check_blacklist(abi)
        if blacklist:
            score -= 15
            findings.append("BLACKLIST: Owner can blacklist addresses")

        proxy = self._check_proxy(token)
        if proxy:
            score -= 10
            findings.append("PROXY: Contract is upgradeable proxy")

        renounced = self._check_ownership(token)
        if renounced:
            score += 5
            findings.append("OWNERSHIP: Ownership renounced ✓")
        else:
            score -= 5
            findings.append("OWNERSHIP: Owner retains control")

        score = max(0, min(100, score))

        if score >= 80:
            level = "LOW"
        elif score >= 60:
            level = "MEDIUM"
        elif score >= 40:
            level = "HIGH"
        else:
            level = "CRITICAL"

        return RiskReport(
            score=score,
            level=level,
            honeypot_risk=honeypot,
            mint_risk=mint,
            pause_risk=pause,
            blacklist_risk=blacklist,
            proxy_risk=proxy,
            ownership_renounced=renounced,
            findings=findings,
        )

    def _check_honeypot(self, token: TokenInfo, abi: Optional[list]) -> bool:
        """Check for honeypot indicators in ABI."""
        if not abi:
            return False
        func_names = {item.get("name", "") for item in abi if item.get("type") == "function"}
        has_transfer = "transfer" in func_names or "transferFrom" in func_names
        has_tax = any(n in func_names for n in ["_taxFee", "_liquidityFee", "setFee"])
        return has_transfer and has_tax

    def _check_mint(self, abi: Optional[list]) -> bool:
        if not abi:
            return False
        func_names = {item.get("name", "").lower() for item in abi if item.get("type") == "function"}
        return "mint" in func_names

    def _check_pause(self, abi: Optional[list]) -> bool:
        if not abi:
            return False
        func_names = {item.get("name", "").lower() for item in abi if item.get("type") == "function"}
        return "pause" in func_names or "unpause" in func_names

    def _check_blacklist(self, abi: Optional[list]) -> bool:
        if not abi:
            return False
        func_names = {item.get("name", "").lower() for item in abi if item.get("type") == "function"}
        blacklist_terms = {"blacklist", "blocklist", "ban", "isblacklisted", "isbanned"}
        return bool(func_names & blacklist_terms)

    def _check_proxy(self, token: TokenInfo) -> bool:
        """Check if contract is a proxy (simplified — check bytecode patterns)."""
        return False  # Placeholder — needs RPC call

    def _check_ownership(self, token: TokenInfo) -> bool:
        """Check if ownership is renounced (simplified)."""
        return False  # Placeholder — needs RPC call
