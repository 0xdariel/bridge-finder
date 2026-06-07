"""Synapse Protocol bridge adapter.

Synapse uses a cross-chain messaging layer combined with liquidity pools
on each supported chain.
https://synapseprotocol.com
"""

from __future__ import annotations

from .base import BaseBridge


class SynapseBridge(BaseBridge):
    name = "Synapse"
    supported_chains = [
        "ethereum", "arbitrum", "optimism", "polygon",
        "bsc", "avalanche", "base",
    ]
    supported_tokens = ["ETH", "WETH", "USDC", "USDT", "DAI", "WBTC", "FRAX"]

    _swap_fee_bps = 0.0005  # 5 bps swap fee
    _gas_flat_usd = {
        ("ethereum", "arbitrum"): 1.00,
        ("ethereum", "optimism"): 1.00,
        ("ethereum", "polygon"): 0.60,
        ("ethereum", "bsc"): 0.50,
        ("ethereum", "avalanche"): 0.70,
        ("ethereum", "base"): 0.80,
        ("arbitrum", "ethereum"): 2.80,
        ("optimism", "ethereum"): 2.80,
        ("polygon", "ethereum"): 2.00,
        ("bsc", "ethereum"): 1.50,
        ("avalanche", "ethereum"): 1.80,
        ("base", "ethereum"): 2.20,
    }

    def supports_route(self, from_chain: str, to_chain: str, token: str) -> bool:
        return (
            from_chain in self.supported_chains
            and to_chain in self.supported_chains
            and from_chain != to_chain
            and token in self.supported_tokens
        )

    def get_fee(self, from_chain: str, to_chain: str, token: str, amount: float) -> float:
        swap = amount * self._swap_fee_bps
        gas = self._gas_flat_usd.get((from_chain, to_chain), 1.00)
        return round(swap + gas, 4)

    def get_estimated_time(self, from_chain: str, to_chain: str) -> int:
        if from_chain == "ethereum" or to_chain == "ethereum":
            return 8
        return 3

    def get_security_score(self) -> float:
        return 6.5  # Has experienced exploits in the past; lower score
