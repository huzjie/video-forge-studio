"""`videoforge models` commands - engine discovery."""
from __future__ import annotations

import asyncio

import typer
from rich.console import Console
from rich.table import Table

console = Console()
models_app = typer.Typer(help="List engines/models", no_args_is_help=True)


def _run(coro) -> None:
    asyncio.run(coro)


@models_app.command("list")
def models_list() -> None:
    """List all registered engines with configuration status."""
    from videoforge.engines.registry import EngineRegistry

    registry = EngineRegistry()
    table = Table(title="Video Generation Engines")
    table.add_column("Engine ID", style="cyan")
    table.add_column("Name")
    table.add_column("Configured")
    table.add_column("Capabilities")
    for engine in registry.available():
        caps = engine.capabilities()
        table.add_row(
            engine.engine_id,
            engine.display_name,
            "✅" if engine.configured() else "❌",
            f"max {caps.max_duration_seconds}s, i2v={caps.supports_image_input}",
        )
    console.print(table)


@models_app.command("health")
def models_health() -> None:
    """Run health checks against all configured engines."""
    from videoforge.engines.registry import EngineRegistry

    registry = EngineRegistry()

    async def _health() -> None:
        results = await registry.health()
        table = Table(title="Engine Health")
        table.add_column("Engine")
        table.add_column("Configured")
        table.add_column("Reachable")
        table.add_column("Latency (ms)")
        table.add_column("Error")
        for r in results:
            table.add_row(
                r["engine"],
                "✅" if r["configured"] else "❌",
                ("✅" if r.get("reachable") else "❌") if r["configured"] else "-",
                str(r.get("latency_ms", "-")),
                r.get("error", "-"),
            )
        console.print(table)

    _run(_health())
