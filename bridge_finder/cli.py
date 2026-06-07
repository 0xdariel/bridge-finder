"""CLI interface for Bridge Finder."""

from __future__ import annotations

import click
from rich.console import Console

from . import SUPPORTED_CHAINS, SUPPORTED_TOKENS, __version__
from .fees import FeeComparator
from .finder import BridgeFinder
from .security import SecurityRatings
from .utils import chains_table, console, routes_table

finder = BridgeFinder()
comparator = FeeComparator()
ratings = SecurityRatings()


@click.group()
@click.version_option(version=__version__, prog_name="bridge-finder")
def cli():
    """🔗 Bridge Finder — cross-chain bridge aggregator.

    Find the cheapest, fastest & safest bridge for your cross-chain transfers.
    """


@cli.command()
@click.option("--from", "from_chain", required=True, help="Source chain")
@click.option("--to", "to_chain", required=True, help="Destination chain")
@click.option("--token", required=True, help="Token to bridge (e.g. USDC, ETH)")
@click.option("--amount", required=True, type=float, help="Amount to bridge")
@click.option("--sort", default="fee", type=click.Choice(["fee", "time", "security"]),
              help="Sort results by fee, time, or security")
def find(from_chain: str, to_chain: str, token: str, amount: float, sort: str):
    """Find the best bridge route for a transfer."""
    from_chain = from_chain.lower()
    to_chain = to_chain.lower()
    token = token.upper()

    if from_chain not in SUPPORTED_CHAINS:
        console.print(f"[red]Unknown chain:[/red] {from_chain}")
        console.print(chains_table(SUPPORTED_CHAINS))
        raise SystemExit(1)

    if to_chain not in SUPPORTED_CHAINS:
        console.print(f"[red]Unknown chain:[/red] {to_chain}")
        console.print(chains_table(SUPPORTED_CHAINS))
        raise SystemExit(1)

    routes = finder.find_routes(from_chain, to_chain, token, amount, sort_by=sort)

    if not routes:
        console.print(f"[yellow]No routes found for {token} {from_chain} → {to_chain}[/yellow]")
        raise SystemExit(1)

    console.print(f"\n[bold]Routes for {amount} {token}:[/bold] "
                  f"{from_chain.title()} → {to_chain.title()}\n")
    console.print(routes_table(routes, title=f"{from_chain.title()} → {to_chain.title()}"))
    console.print(f"\n[bold green]✓ Best option:[/bold green] {routes[0].bridge} "
                  f"(fee: ${routes[0].fee:.2f}, ~{routes[0].estimated_time} min)\n")


@cli.command()
@click.option("--from", "from_chain", required=True, help="Source chain")
@click.option("--to", "to_chain", required=True, help="Destination chain")
@click.option("--token", required=True, help="Token to bridge")
@click.option("--amount", required=True, type=float, help="Amount to bridge")
def compare(from_chain: str, to_chain: str, token: str, amount: float):
    """Compare fees across all supported bridges."""
    from_chain = from_chain.lower()
    to_chain = to_chain.lower()
    token = token.upper()

    result = comparator.compare(from_chain, to_chain, token, amount)

    if not result.routes:
        console.print(f"[yellow]No routes found for {token} {from_chain} → {to_chain}[/yellow]")
        raise SystemExit(1)

    console.print(f"\n[bold]Fee comparison for {amount} {token}:[/bold] "
                  f"{from_chain.title()} → {to_chain.title()}\n")
    console.print(routes_table(result.routes, title="Fee Comparison"))

    cheapest = result.routes[0]
    most_exp = result.routes[-1]
    savings = most_exp.fee - cheapest.fee
    console.print(f"\n[green]Cheapest:[/green] {cheapest.bridge} (${cheapest.fee:.2f})")
    console.print(f"[red]Most expensive:[/red] {most_exp.bridge} (${most_exp.fee:.2f})")
    console.print(f"[bold]You save ${savings:.2f} by choosing {cheapest.bridge}[/bold]\n")


@cli.command()
@click.option("--bridge", default=None, help="Show rating for a specific bridge")
def security(bridge: str):
    """Show security ratings for all bridges."""
    if bridge:
        rating = ratings.get_rating(bridge)
        if not rating:
            console.print(f"[red]Unknown bridge:[/red] {bridge}")
            raise SystemExit(1)
        console.print(f"\n[bold cyan]{rating.bridge}[/bold cyan] — Score: {rating.score}/10")
        console.print(f"  {rating.summary}")
        console.print(f"  Audits: {rating.audit_count}")
        console.print(f"  TVS: {rating.total_value_secured}")
        console.print(f"  Bug bounty: {'✓' if rating.has_bug_bounty else '✗'}")
        console.print(f"  Known incidents: {rating.incidents}\n")
    else:
        all_ratings = ratings.get_all_ratings()
        console.print("\n[bold]Bridge Security Ratings[/bold]\n")
        for name, r in sorted(all_ratings.items(), key=lambda x: x[1].score, reverse=True):
            console.print(f"  [cyan]{name}[/cyan]: {r.score}/10 — {r.summary}")
        console.print()


@cli.command()
@click.option("--from", "from_chain", default=None, help="Filter by source chain")
def routes(from_chain: str):
    """List all available bridge routes."""
    if from_chain:
        from_chain = from_chain.lower()
        chains = [c for c in SUPPORTED_CHAINS if c != from_chain]
        console.print(f"\n[bold]Routes from {from_chain.title()}[/bold]\n")
        for bridge in finder.bridges:
            available = [
                c for c in chains
                if bridge.supports_route(from_chain, c, "USDC")
            ]
            if available:
                console.print(f"  [cyan]{bridge.name}[/cyan]: {', '.join(c.title() for c in available)}")
        console.print()
    else:
        console.print("\n[bold]All Supported Chains[/bold]")
        console.print(chains_table(SUPPORTED_CHAINS))
        console.print("\n[bold]All Supported Bridges[/bold]\n")
        for bridge in finder.bridges:
            chains_str = ", ".join(c.title() for c in bridge.supported_chains)
            console.print(f"  [cyan]{bridge.name}[/cyan]: {chains_str}")
        console.print()
