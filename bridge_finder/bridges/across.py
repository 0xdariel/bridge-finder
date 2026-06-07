"""Across Protocol bridge adapter.

Across uses UMA's optimistic oracle for validation with a competitive
relayer network. Known for low fees and fast confirmations.
https://across.to
"""

from __future__ import annotations

from .base import BaseBridge


class AcrossBridge(BaseBridge):
    name = "Across"
    supported_chains = [
        "ethereum", "arbitrum", "optimism", "polygon",
        "base", "zksync",
    ]
    supported_tokens = ["ETH", "WETH", "USDC", "USDT", "DAI", "WBTC"]

    # Approximate per-route fee model (bps + flat gas)
    _lp_fee_bps = 0.0004  # 4 bps typical
    _gas_flat_usd = {
        ("ethereum", "arbitrum"): 1.20,
        ("ethereum", "optimism"): 1.20,
        ("ethereum", "polygon"): 0.80,
        ("ethereum", "base"): 1.00,
        ("ethereum", "zksync"): 1.50,
        ("arbitrum", "ethereum"): 3.00,
        ("optimism", "ethereum"): 3.00,
        ("polygon", "ethereum"): 2.00,
        ("base", "ethereum"): 2.50,
        ("zksync", "ethereum"): 3.50,
    }

    def supports_route(self, from_chain: str, to_chain: str, token: str) -> bool:
        return (
            from_chain in self.supported_chains
            and to_chain in self.supported_chains
            and from_chain != to_chain
            and token in self.supported_tokens
        )

    def get_fee(self, from_chain: str, to_chain: str, token: str, amount: float) -> float:
        lp = amount * self._lp_fee_bps
        gas = self._gas_flat_usd.get((from_chain, to_chain), 1.00)
        return round(lp + gas, 4)

    def get_estimated_time(self, from_chain: str, to_chain: str) -> int:
        # Across is known for speed: 1-4 min on most routes
        if from_chain == "ethereum" or to_chain == "ethereum":
            return 3
        return 1

    def get_security_score(self) -> float:
        return 8.0  # UMA oracle, audited, battle-tested
