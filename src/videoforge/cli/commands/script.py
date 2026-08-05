"""`videoforge script` commands - script generation."""
from __future__ import annotations

import asyncio

import typer
from rich.console import Console

console = Console()
script_app = typer.Typer(help="Script generation", no_args_is_help=True)


def _run(coro) -> None:
    asyncio.run(coro)


@script_app.command("generate")
def script_generate(
    project_id: int = typer.Option(..., "--project"),
    topic: str = typer.Option(..., "--topic", "-t"),
    genre: str = typer.Option("科技宣传", "--genre", "-g"),
    duration: float = typer.Option(30.0, "--duration", "-d"),
    language: str = typer.Option("zh", "--language"),
    user_id: int = typer.Option(1, "--user"),
) -> None:
    """Generate a story script (LLM or template)."""
    from videoforge.services.script_service import ScriptService

    async def _run_gen() -> None:
        from videoforge.db.session import SessionLocal

        async with SessionLocal() as session:
            script = await ScriptService.generate_and_create(
                session,
                user_id=user_id,
                project_id=project_id,
                topic=topic,
                genre=genre,
                duration_seconds=duration,
                language=language,
            )
            console.print(f"[green]✅ Script #{script.id}: {script.title}[/green]")
            console.print(script.content)

    _run(_run_gen())


@script_app.command("show")
def script_show(script_id: int = typer.Argument(...)) -> None:
    """Show a saved script with its scenes."""
    from videoforge.services.script_service import ScriptService

    async def _show() -> None:
        from videoforge.db.session import SessionLocal

        async with SessionLocal() as session:
            script = await ScriptService.get(session, script_id)
            if script is None:
                console.print("[red]Script not found[/red]")
                return
            console.print(f"[bold]{script.title}[/bold] ({script.genre})")
            console.print(script.content)
            scenes = await ScriptService.scenes(script)
            console.print(f"\n[blue]{len(scenes)} scenes[/blue]")

    _run(_show())
