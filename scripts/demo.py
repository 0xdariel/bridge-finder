#!/usr/bin/env python3
"""Bridge Finder — interactive demo script."""

from bridge_finder.finder import BridgeFinder
from bridge_finder.fees import FeeComparator
from bridge_finder.security import SecurityRatings


def main():
    finder = BridgeFinder()
    comparator = FeeComparator()
    security = SecurityRatings()

    print("=" * 60)
    print("🔗 Bridge Finder — Cross-Chain Bridge Aggregator Demo")
    print("=" * 60)

    # 1. Find routes
    print("\n📡 Finding routes: Ethereum → Arbitrum (1000 USDC)\n")
    routes = finder.find_routes("ethereum", "arbitrum", "USDC", 1000)
    for r in routes:
        print(f"  {r.bridge:12s}  fee=${r.fee:<8.4f}  time={r.estimated_time}min  "
              f"security={r.security_score}/10  out=${r.effective_amount:.2f}")

    best = routes[0] if routes else None
    if best:
        print(f"\n  ✓ Best option: {best.bridge} (fee ${best.fee:.2f}, ~{best.estimated_time} min)")

    # 2. Compare fees
    print("\n💰 Fee comparison: Ethereum → Optimism (5 ETH)\n")
    comparison = comparator.compare("ethereum", "optimism", "ETH", 5)
    for r in comparison.routes:
        print(f"  {r.bridge:12s}  fee=${r.fee:<8.4f}  ({r.fee_pct:.3f}%)")

    # 3. Security ratings
    print("\n🛡️  Security ratings:\n")
    for name, rating in security.get_all_ratings().items():
        print(f"  {name:12s}  {rating.score}/10 — {rating.summary}")

    # 4. Multi-chain routes
    print("\n🌐 Fastest L2→L2: Arbitrum → Polygon (500 USDC)\n")
    fast = finder.find_routes("arbitrum", "polygon", "USDC", 500, sort_by="time")
    for r in fast:
        print(f"  {r.bridge:12s}  fee=${r.fee:<8.4f}  time={r.estimated_time}min")

    print("\n✅ Demo complete!\n")


if __name__ == "__main__":
    main()
