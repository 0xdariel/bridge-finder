"""Fee comparison engine."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .bridges.base import BaseBridge
from .bridges.stargate import StargateBridge
from .bridges.across import AcrossBridge
from .bridges.hop import HopBridge
from .bridges.synapse import SynapseBridge


@dataclass
class FeeComparison:
    """Result of a fee comparison across bridges."""

    from_chain: str
    to_chain: str
    token: str
    amount: float
    routes: list  # list of BridgeRoute, sorted by fee


class FeeComparator:
    """Compare fees across all supported bridges."""

    def __init__(self, bridges: Optional[list[BaseBridge]] = None):
        self.bridges = bridges or [
            StargateBridge(),
            AcrossBridge(),
            HopBridge(),
            SynapseBridge(),
        ]

    def compare(
        self,
        from_chain: str,
        to_chain: str,
        token: str,
        amount: float,
    ) -> FeeComparison:
        """Compare fees across all bridges for a given transfer."""
        routes = []
        for bridge in self.bridges:
            route = bridge.get_route(from_chain, to_chain, token, amount)
            if route:
                routes.append(route)

        routes.sort(key=lambda r: r.fee)
        return FeeComparison(
            from_chain=from_chain,
            to_chain=to_chain,
            token=token,
            amount=amount,
            routes=routes,
        )

    def cheapest(
        self,
        from_chain: str,
        to_chain: str,
        token: str,
        amount: float,
    ) -> Optional[str]:
        """Return the name of the cheapest bridge, or None."""
        comp = self.compare(from_chain, to_chain, token, amount)
        return comp.routes[0].bridge if comp.routes else None
