"""Shared utilities for Bridge Finder."""

from __future__ import annotations

from rich.console import Console
from rich.table import Table

from .bridges.base import BridgeRoute

console = Console()


def format_usd(value: float) -> str:
    """Format a float as a USD string."""
    if value < 0.01:
        return f"${value:.4f}"
    return f"${value:,.2f}"


def format_time(minutes: int) -> str:
    """Format minutes into a human-readable string."""
    if minutes < 1:
        return "<1 min"
    if minutes < 60:
        return f"{minutes} min"
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours}h {mins}m" if mins else f"{hours}h"


def format_score(score: float) -> str:
    """Format a security score with a colour indicator."""
    if score >= 8.0:
        return f"[green]{score}/10[/green]"
    if score >= 6.0:
        return f"[yellow]{score}/10[/yellow]"
    return f"[red]{score}/10[/red]"


def routes_table(routes: list[BridgeRoute], title: str = "Bridge Routes") -> Table:
    """Build a Rich table from a list of BridgeRoute objects."""
    table = Table(title=title, show_lines=True)
    table.add_column("Bridge", style="cyan bold")
    table.add_column("Fee", style="green")
    table.add_column("Fee %", style="dim")
    table.add_column("Est. Time", style="yellow")
    table.add_column("Security", style="magenta")
    table.add_column("Amount Out", style="bold green")

    for r in routes:
        table.add_row(
            r.bridge,
            format_usd(r.fee),
            f"{r.fee_pct:.3f}%",
            format_time(r.estimated_time),
            format_score(r.security_score),
            format_usd(r.effective_amount),
        )
    return table


def chains_table(chains: list[str]) -> Table:
    """Build a Rich table of supported chains."""
    table = Table(title="Supported Chains", show_lines=False)
    table.add_column("#", style="dim")
    table.add_column("Chain", style="cyan")
    for i, c in enumerate(chains, 1):
        table.add_row(str(i), c.title())
    return table
