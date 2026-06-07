"""Bridge security rating engine."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .bridges.base import BaseBridge
from .bridges.stargate import StargateBridge
from .bridges.across import AcrossBridge
from .bridges.hop import HopBridge
from .bridges.synapse import SynapseBridge


@dataclass
class SecurityRating:
    """Security rating for a bridge protocol."""

    bridge: str
    score: float  # 0-10
    summary: str
    audit_count: int
    total_value_secured: str  # descriptive, e.g. "$10B+"
    has_bug_bounty: bool
    incidents: int  # number of known incidents


# Static security data — in production this would come from an API/DB
_RATINGS: dict[str, dict] = {
    "Stargate": {
        "score": 8.5,
        "summary": "LayerZero-based with unified liquidity pools. Audited by multiple firms. Large TVL and battle-tested.",
        "audit_count": 4,
        "tvs": "$15B+",
        "bug_bounty": True,
        "incidents": 0,
    },
    "Across": {
        "score": 8.0,
        "summary": "UMA optimistic oracle for validation. Competitive relayer network. Clean track record.",
        "audit_count": 3,
        "tvs": "$8B+",
        "bug_bounty": True,
        "incidents": 0,
    },
    "Hop": {
        "score": 7.5,
        "summary": "AMM + bonder model. Audited, but AMM introduces additional smart contract risk.",
        "audit_count": 2,
        "tvs": "$3B+",
        "bug_bounty": True,
        "incidents": 0,
    },
    "Synapse": {
        "score": 6.5,
        "summary": "Cross-chain messaging + pools. Has experienced security incidents in the past.",
        "audit_count": 2,
        "tvs": "$5B+",
        "bug_bounty": True,
        "incidents": 1,
    },
}


class SecurityRatings:
    """Query and compare bridge security ratings."""

    def __init__(self, bridges: Optional[list[BaseBridge]] = None):
        self.bridges = bridges or [
            StargateBridge(),
            AcrossBridge(),
            HopBridge(),
            SynapseBridge(),
        ]

    def get_rating(self, bridge_name: str) -> Optional[SecurityRating]:
        """Get the security rating for a specific bridge."""
        data = _RATINGS.get(bridge_name)
        if not data:
            return None
        return SecurityRating(
            bridge=bridge_name,
            score=data["score"],
            summary=data["summary"],
            audit_count=data["audit_count"],
            total_value_secured=data["tvs"],
            has_bug_bounty=data["bug_bounty"],
            incidents=data["incidents"],
        )

    def get_all_ratings(self) -> dict[str, SecurityRating]:
        """Get security ratings for all known bridges."""
        return {
            name: self.get_rating(name)
            for name in _RATINGS
        }

    def top_bridges(self, min_score: float = 7.0) -> list[SecurityRating]:
        """Return bridges above a minimum security score, sorted descending."""
        ratings = sorted(
            self.get_all_ratings().values(),
            key=lambda r: r.score,
            reverse=True,
        )
        return [r for r in ratings if r.score >= min_score]
