#!/usr/bin/env python3
"""OnchainWatcher CLI — AI-powered token analysis from the terminal."""

import json
import sys

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.columns import Columns
from rich import box

from src.agents.orchestrator import Orchestrator
from src.core.config import Config
from src.core.tracker import TokenTracker
from src.models import TokenInfo

console = Console()


def print_banner():
    banner = Text()
    banner.append("  ╔═══════════════════════════════════════╗\n", style="cyan")
    banner.append("  ║   ", style="cyan")
    banner.append("OnchainWatcher", style="bold white")
    banner.append(" v1.0.0              ║\n", style="cyan")
    banner.append("  ║   Multi-Agent Token Analysis System   ║\n", style="cyan")
    banner.append("  ╚═══════════════════════════════════════╝\n", style="cyan")
    console.print(banner)


@click.group()
@click.option("--config", "-c", default=None, help="Config file path")
@click.pass_context
def cli(ctx, config):
    """OnchainWatcher — AI-powered multi-chain token analysis."""
    ctx.ensure_object(dict)
    ctx.obj["config"] = Config(config)


@cli.command()
@click.argument("address")
@click.option("--chain", "-n", default="ethereum", help="Chain name")
@click.option("--output", "-o", default=None, help="Save report to file")
@click.pass_context
def analyze(ctx, address, chain, output):
    """Analyze a token contract."""
    print_banner()

    config = ctx.obj["config"]
    orchestrator = Orchestrator(config)

    # Create token info
    token = TokenInfo(
        address=address,
        name="",
        symbol="",
        decimals=18,
        total_supply=0,
        chain=chain,
    )

    console.print(f"\n  [cyan]▸[/cyan] Analyzing [bold]{address}[/bold] on {chain}...\n")

    with console.status("[bold green]Running multi-agent analysis..."):
        report = orchestrator.analyze(token)

    # Risk panel
    risk_color = {"LOW": "green", "MEDIUM": "yellow", "HIGH": "red", "CRITICAL": "red bold"}
    risk_style = risk_color.get(report.risk.level, "white")

    risk_table = Table(box=box.SIMPLE_HEAVY, show_header=False, padding=(0, 2))
    risk_table.add_column("Check", style="dim")
    risk_table.add_column("Status")
    risk_table.add_row("Honeypot", _bool_icon(report.risk.honeypot_risk))
    risk_table.add_row("Mint", _bool_icon(report.risk.mint_risk))
    risk_table.add_row("Pause", _bool_icon(report.risk.pause_risk))
    risk_table.add_row("Blacklist", _bool_icon(report.risk.blacklist_risk))
    risk_table.add_row("Proxy", _bool_icon(report.risk.proxy_risk))
    risk_table.add_row("Ownership", "RENOUNCED ✓" if report.risk.ownership_renounced else "ACTIVE ⚠")

    console.print(Panel(
        risk_table,
        title=f"[bold]RISK ANALYSIS[/bold] — Score: [{risk_style}]{report.risk.score}/100 ({report.risk.level})[/{risk_style}]",
        border_style=risk_style,
    ))

    # Holder panel
    holder_table = Table(box=box.SIMPLE_HEAVY, show_header=False, padding=(0, 2))
    holder_table.add_column("Metric", style="dim")
    holder_table.add_column("Value")
    holder_table.add_row("Total Holders", f"{report.holders.total_holders:,}")
    holder_table.add_row("Top 10%", f"{report.holders.top10_pct:.1f}%")
    holder_table.add_row("Top 50%", f"{report.holders.top50_pct:.1f}%")
    holder_table.add_row("Gini Coeff", f"{report.holders.gini:.3f}")
    holder_table.add_row("Whales (≥1%)", str(len(report.holders.whales)))

    console.print(Panel(
        holder_table,
        title="[bold]HOLDER CONCENTRATION[/bold]",
        border_style="blue",
    ))

    # Liquidity panel
    liq_table = Table(box=box.SIMPLE_HEAVY, show_header=False, padding=(0, 2))
    liq_table.add_column("Metric", style="dim")
    liq_table.add_column("Value")
    liq_table.add_row("Total Liquidity", f"${report.liquidity.total_usd:,.0f}")
    liq_table.add_row("Pools", str(report.liquidity.pool_count))
    liq_table.add_row("Locked", f"{report.liquidity.locked_pct:.1f}%")
    liq_table.add_row("Unlocked", f"${report.liquidity.unlocked_usd:,.0f}")

    if report.liquidity.dex_breakdown:
        for dex, usd in report.liquidity.dex_breakdown.items():
            liq_table.add_row(f"  ↳ {dex}", f"${usd:,.0f}")

    console.print(Panel(
        liq_table,
        title="[bold]LIQUIDITY DEPTH[/bold]",
        border_style="yellow",
    ))

    # Overall verdict
    rec_color = {"SAFE": "green", "CAUTION": "yellow", "AVOID": "red bold"}
    rec_style = rec_color.get(report.recommendation, "white")

    verdict = Text()
    verdict.append(f"  Score: {report.overall_score}/100\n", style="bold")
    verdict.append(f"  Verdict: ", style="dim")
    verdict.append(f"{report.recommendation}", style=rec_style)

    console.print(Panel(verdict, title="[bold]VERDICT[/bold]", border_style=rec_style))

    # Findings
    all_findings = (
        report.risk.findings
        + report.holders.findings
        + report.liquidity.findings
    )
    if all_findings:
        console.print("\n  [bold]Findings:[/bold]")
        for f in all_findings:
            console.print(f"    • {f}")

    # Save to file
    if output:
        data = {
            "token": report.token.address,
            "chain": report.token.chain,
            "risk_score": report.risk.score,
            "risk_level": report.risk.level,
            "holder_top10_pct": report.holders.top10_pct,
            "gini": report.holders.gini,
            "liquidity_usd": report.liquidity.total_usd,
            "overall_score": report.overall_score,
            "recommendation": report.recommendation,
            "findings": all_findings,
        }
        with open(output, "w") as f:
            json.dump(data, f, indent=2)
        console.print(f"\n  [dim]Report saved to {output}[/dim]")

    console.print()


@cli.command()
@click.pass_context
def usage(ctx):
    """Show token usage and cost breakdown."""
    config = ctx.obj["config"]
    tracker = TokenTracker(config.db_path)

    total = tracker.get_total_usage()
    daily = tracker.get_daily_summary(7)
    agents = tracker.get_agent_breakdown()

    print_banner()

    # Total summary
    summary = Table(box=box.ROUNDED, title="Total Usage")
    summary.add_column("Metric", style="dim")
    summary.add_column("Value", justify="right")
    summary.add_row("Total Calls", f"{total['total_calls']:,}")
    summary.add_row("Input Tokens", f"{total['input_tokens']:,}")
    summary.add_row("Output Tokens", f"{total['output_tokens']:,}")
    summary.add_row("Total Cost", f"${total['total_cost_usd']:.4f}")
    console.print(summary)

    # Agent breakdown
    if agents:
        agent_table = Table(box=box.ROUNDED, title="Per-Agent Breakdown")
        agent_table.add_column("Agent")
        agent_table.add_column("Calls", justify="right")
        agent_table.add_column("Input Tokens", justify="right")
        agent_table.add_column("Output Tokens", justify="right")
        agent_table.add_column("Cost", justify="right")
        for a in agents:
            agent_table.add_row(
                a["agent"],
                f"{a['calls']:,}",
                f"{a['input_tokens']:,}",
                f"{a['output_tokens']:,}",
                f"${a['cost_usd']:.4f}",
            )
        console.print(agent_table)

    # Daily summary
    if daily:
        daily_table = Table(box=box.ROUNDED, title="Last 7 Days")
        daily_table.add_column("Date")
        daily_table.add_column("Calls", justify="right")
        daily_table.add_column("Tokens", justify="right")
        daily_table.add_column("Cost", justify="right")
        for d in daily:
            daily_table.add_row(
                d["date"],
                f"{d['calls']:,}",
                f"{d['input_tokens'] + d['output_tokens']:,}",
                f"${d['cost_usd']:.4f}",
            )
        console.print(daily_table)

    console.print()


def _bool_icon(val: bool) -> str:
    return "DETECTED ⚠" if val else "CLEAR ✓"


if __name__ == "__main__":
    cli()
