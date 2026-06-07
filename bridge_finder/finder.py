"""Main bridge finder — route discovery and optimization."""

from __future__ import annotations

from typing import Optional

from .bridges.across import AcrossBridge
from .bridges.base import BaseBridge, BridgeRoute
from .bridges.hop import HopBridge
from .bridges.stargate import StargateBridge
from .bridges.synapse import SynapseBridge


class BridgeFinder:
    """Discover and rank bridge routes across multiple protocols.

    Usage::

        finder = BridgeFinder()
        routes = finder.find_routes("ethereum", "arbitrum", "USDC", 1000)
        for r in routes:
            print(r.bridge, r.fee, r.estimated_time)
    """

    def __init__(self, bridges: Optional[list[BaseBridge]] = None):
        self.bridges = bridges or [
            StargateBridge(),
            AcrossBridge(),
            HopBridge(),
            SynapseBridge(),
        ]

    def find_routes(
        self,
        from_chain: str,
        to_chain: str,
        token: str,
        amount: float,
        sort_by: str = "fee",
    ) -> list[BridgeRoute]:
        """Find all available routes and return them sorted.

        Args:
            from_chain: Source chain name (e.g. "ethereum").
            to_chain: Destination chain name.
            token: Token symbol (e.g. "USDC").
            amount: Amount to bridge.
            sort_by: Sort key — "fee" (cheapest), "time" (fastest),
                     or "security" (safest).

        Returns:
            Sorted list of BridgeRoute objects.
        """
        routes: list[BridgeRoute] = []
        for bridge in self.bridges:
            route = bridge.get_route(from_chain, to_chain, token, amount)
            if route is not None:
                routes.append(route)

        sort_keys = {
            "fee": lambda r: r.fee,
            "time": lambda r: r.estimated_time,
            "security": lambda r: -r.security_score,  # higher is better
        }
        key_fn = sort_keys.get(sort_by, sort_keys["fee"])
        routes.sort(key=key_fn)
        return routes

    def best_route(
        self,
        from_chain: str,
        to_chain: str,
        token: str,
        amount: float,
        sort_by: str = "fee",
    ) -> Optional[BridgeRoute]:
        """Return only the single best route, or None."""
        routes = self.find_routes(from_chain, to_chain, token, amount, sort_by)
        return routes[0] if routes else None

    def get_bridge(self, name: str) -> Optional[BaseBridge]:
        """Look up a bridge adapter by name."""
        name_lower = name.lower()
        for bridge in self.bridges:
            if bridge.name.lower() == name_lower:
                return bridge
        return None
