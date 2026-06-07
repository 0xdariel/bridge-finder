"""Hop Protocol bridge adapter.

Hop uses a system of bridge tokens (hTokens) and AMMs on each chain
to enable fast cross-chain transfers.
https://hop.exchange
"""

from __future__ import annotations

from .base import BaseBridge


class HopBridge(BaseBridge):
    name = "Hop"
    supported_chains = [
        "ethereum", "arbitrum", "optimism", "polygon", "gnosis",
    ]
    supported_tokens = ["ETH", "USDC", "USDT", "DAI", "WETH", "MATIC"]

    _bonder_fee_bps = 0.0003  # 3 bps bonder fee
    _amm_fee_bps = 0.0004     # 4 bps AMM swap fee
    _gas_flat_usd = {
        ("ethereum", "arbitrum"): 1.50,
        ("ethereum", "optimism"): 1.50,
        ("ethereum", "polygon"): 1.00,
        ("ethereum", "gnosis"): 0.80,
        ("arbitrum", "ethereum"): 3.50,
        ("optimism", "ethereum"): 3.50,
        ("polygon", "ethereum"): 2.50,
        ("gnosis", "ethereum"): 2.00,
    }

    def supports_route(self, from_chain: str, to_chain: str, token: str) -> bool:
        return (
            from_chain in self.supported_chains
            and to_chain in self.supported_chains
            and from_chain != to_chain
            and token in self.supported_tokens
        )

    def get_fee(self, from_chain: str, to_chain: str, token: str, amount: float) -> float:
        bonder = amount * self._bonder_fee_bps
        amm = amount * self._amm_fee_bps
        gas = self._gas_flat_usd.get((from_chain, to_chain), 1.20)
        return round(bonder + amm + gas, 4)

    def get_estimated_time(self, from_chain: str, to_chain: str) -> int:
        if from_chain == "ethereum" or to_chain == "ethereum":
            return 15  # L1 confirmation takes longer
        return 5  # L2-to-L2 via bonder is faster

    def get_security_score(self) -> float:
        return 7.5  # Audited, but AMM + bonder model adds some risk
