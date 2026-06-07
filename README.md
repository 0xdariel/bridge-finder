# 🔗 Bridge Finder

Cross-chain bridge aggregator — find the cheapest, fastest & safest bridge for your cross-chain transfers.

## Features

- **Route Discovery** — Find all available bridge routes between any two chains
- **Fee Comparison** — Compare fees across Stargate, Across, Hop, Synapse and more
- **Security Ratings** — Get security scores for each bridge protocol
- **Time Estimation** — Know how long your transfer will take
- **CLI Interface** — Full command-line tool powered by Click + Rich

## Supported Bridges

| Bridge | Chains | Type |
|--------|--------|------|
| [Stargate](https://stargate.finance) | Ethereum, Arbitrum, Optimism, Polygon, BSC, Avalanche | Liquidity pool |
| [Across](https://across.to) | Ethereum, Arbitrum, Optimism, Polygon, Base, zkSync | UMA optimistic |
| [Hop](https://hop.exchange) | Ethereum, Arbitrum, Optimism, Polygon, Gnosis | AMM + HTLC |
| [Synapse](https://synapseprotocol.com) | Ethereum, Arbitrum, Optimism, Polygon, BSC, Avalanche, Base | Messaging + pool |

## Installation

```bash
pip install bridge-finder
```

Or from source:

```bash
git clone https://github.com/0xdariel/bridge-finder.git
cd bridge-finder
pip install -e ".[dev]"
```

## Quick Start

### Find the best bridge route

```bash
bridge-finder find --from ethereum --to arbitrum --token USDC --amount 1000
```

### Compare fees across all bridges

```bash
bridge-finder compare --from ethereum --to optimism --token ETH --amount 1
```

### Check bridge security ratings

```bash
bridge-finder security
```

### List all available routes

```bash
bridge-finder routes --from ethereum
```

## Python API

```python
from bridge_finder.finder import BridgeFinder
from bridge_finder.fees import FeeComparator
from bridge_finder.security import SecurityRatings

# Find the best route
finder = BridgeFinder()
routes = finder.find_routes(
    from_chain="ethereum",
    to_chain="arbitrum",
    token="USDC",
    amount=1000,
)

for route in routes:
    print(f"{route.bridge}: fee=${route.fee:.2f}, time={route.estimated_time}min")

# Compare fees
comparator = FeeComparator()
comparison = comparator.compare("ethereum", "arbitrum", "USDC", 1000)

# Security ratings
ratings = SecurityRatings()
for bridge, rating in ratings.get_all_ratings().items():
    print(f"{bridge}: {rating.score}/10 — {rating.summary}")
```

## Configuration

Copy `.env.example` to `.env` and fill in your API keys:

```bash
cp .env.example .env
```

## Architecture

```
bridge_finder/
├── __init__.py        # Package metadata
├── cli.py             # Click CLI commands
├── finder.py          # Route discovery & optimization
├── bridges/
│   ├── base.py        # Abstract bridge interface
│   ├── stargate.py    # Stargate Finance adapter
│   ├── across.py      # Across Protocol adapter
│   ├── hop.py         # Hop Protocol adapter
│   └── synapse.py     # Synapse Protocol adapter
├── security.py        # Security rating engine
├── fees.py            # Fee comparison engine
└── utils.py           # Shared utilities
```

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
```

## License

MIT License — see [LICENSE](LICENSE) for details.
