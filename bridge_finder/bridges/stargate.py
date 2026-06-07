"""Stargate Finance bridge adapter.

Stargate is a fully composable liquidity transport protocol built on LayerZero.
It uses unified liquidity pools with instant guaranteed finality.
https://stargate.finance
"""

from __future__ import annotations

from .base import BaseBridge


# Stargate fee tiers (bps of amount)
_FEE_BPS = 0.0006  # 6 bps typical LP fee


class StargateBridge(BaseBridge):
    name = "Stargate"
    supported_chains = [
        "ethereum", "arbitrum", "optimism", "polygon",
        "bsc", "avalanche", "base",
    ]
    supported_tokens = ["USDC", "USDT", "DAI", "ETH", "WETH"]

    _chain_ids = {
        "ethereum": 101, "arbitrum": 110, "optimism": 111,
        "polygon": 109, "bsc": 102, "avalanche": 106, "base": 184,
    }

    _gas_overhead_usd = {
        ("ethereum", "arbitrum"): 0.50,
        ("ethereum", "optimism"): 0.50,
        ("ethereum", "polygon"): 0.30,
        ("ethereum", "bsc"): 0.25,
        ("ethereum", "avalanche"): 0.35,
        ("ethereum", "base"): 0.40,
        ("arbitrum", "ethereum"): 2.00,
        ("optimism", "ethereum"): 2.00,
        ("polygon", "ethereum"): 1.50,
        ("bsc", "ethereum"): 1.00,
        ("avalanche", "ethereum"): 1.20,
        ("base", "ethereum"): 1.80,
    }

    def supports_route(self, from_chain: str, to_chain: str, token: str) -> bool:
        return (
            from_chain in self.supported_chains
            and to_chain in self.supported_chains
            and from_chain != to_chain
            and token in self.supported_tokens
        )

    def get_fee(self, from_chain: str, to_chain: str, token: str, amount: float) -> float:
        lp_fee = amount * _FEE_BPS
        gas = self._gas_overhead_usd.get((from_chain, to_chain), 1.00)
        return round(lp_fee + gas, 4)

    def get_estimated_time(self, from_chain: str, to_chain: str) -> int:
        if from_chain == "ethereum" or to_chain == "ethereum":
            return 4  # ~2-5 min for L1 involvement
        return 2  # L2-to-L2 is typically <2 min

    def get_security_score(self) -> float:
        return 8.5  # LayerZero-based, audited, large TVL
