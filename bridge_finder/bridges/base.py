"""Abstract base class for bridge adapters."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class BridgeRoute:
    """A single bridge route between two chains."""

    bridge: str
    from_chain: str
    to_chain: str
    token: str
    amount: float
    fee: float  # in USD
    estimated_time: int  # in minutes
    security_score: float  # 0-10
    max_amount: Optional[float] = None
    min_amount: Optional[float] = None
    extra: dict = field(default_factory=dict)

    @property
    def effective_amount(self) -> float:
        """Amount received after fees."""
        return self.amount - self.fee

    @property
    def fee_pct(self) -> float:
        """Fee as a percentage of the amount."""
        return (self.fee / self.amount) * 100 if self.amount else 0


@dataclass
class ChainConfig:
    """Chain-specific configuration."""

    chain_id: int
    name: str
    native_token: str
    rpc_url: str = ""
    explorer_url: str = ""


class BaseBridge(ABC):
    """Abstract bridge adapter.

    Subclasses must implement the four abstract methods below.
    """

    name: str = "unknown"
    supported_chains: list[str] = []
    supported_tokens: list[str] = []

    @abstractmethod
    def get_fee(
        self,
        from_chain: str,
        to_chain: str,
        token: str,
        amount: float,
    ) -> float:
        """Return the bridge fee in USD for the given transfer."""

    @abstractmethod
    def get_estimated_time(self, from_chain: str, to_chain: str) -> int:
        """Return estimated transfer time in minutes."""

    @abstractmethod
    def supports_route(self, from_chain: str, to_chain: str, token: str) -> bool:
        """Return True if this bridge supports the given route."""

    @abstractmethod
    def get_security_score(self) -> float:
        """Return a security score from 0 (risky) to 10 (secure)."""

    def get_route(
        self,
        from_chain: str,
        to_chain: str,
        token: str,
        amount: float,
    ) -> Optional[BridgeRoute]:
        """Build a BridgeRoute if the bridge supports the route."""
        if not self.supports_route(from_chain, to_chain, token):
            return None

        fee = self.get_fee(from_chain, to_chain, token, amount)
        return BridgeRoute(
            bridge=self.name,
            from_chain=from_chain,
            to_chain=to_chain,
            token=token,
            amount=amount,
            fee=fee,
            estimated_time=self.get_estimated_time(from_chain, to_chain),
            security_score=self.get_security_score(),
        )
