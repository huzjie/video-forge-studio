"""`videoforge jobs` commands - job management."""
from __future__ import annotations

import asyncio

import typer
from rich.console import Console
from rich.table import Table

console = Console()
jobs_app = typer.Typer(help="Manage generation jobs", no_args_is_help=True)


def _run(coro) -> None:
    asyncio.run(coro)


@jobs_app.command("list")
def jobs_list(
    status: str | None = typer.Option(None, "--status", "-s"),
    user_id: int = typer.Option(1, "--user"),
    limit: int = typer.Option(20, "--limit"),
) -> None:
    """List recent generation jobs."""
    from videoforge.services.generation_service import GenerationService

    async def _list() -> None:
        from videoforge.db.session import SessionLocal

        async with SessionLocal() as session:
            jobs = await GenerationService.list_jobs(
                session, user_id, status=status, limit=limit
            )
            table = Table(title="Generation Jobs")
            table.add_column("ID", style="cyan")
            table.add_column("Engine")
            table.add_column("Status")
            table.add_column("Progress")
            table.add_column("Prompt (truncated)")
            for job in jobs:
                table.add_row(
                    job.id[:8],
                    job.engine,
                    job.status,
                    f"{job.progress:.0%}",
                    job.prompt[:40],
                )
            console.print(table)

    _run(_list())


@jobs_app.command("show")
def jobs_show(
    job_id: str = typer.Argument(...),
    user_id: int = typer.Option(1, "--user"),
) -> None:
    """Show job details."""
    from videoforge.services.generation_service import GenerationService

    async def _show() -> None:
        from videoforge.db.session import SessionLocal

        async with SessionLocal() as session:
            job = await GenerationService.get_job(session, job_id, user_id)
            if job is None:
                console.print("[red]Job not found[/red]")
                return
            console.print(f"[bold]Job {job.id}[/bold]")
            console.print(f"  Engine: {job.engine} ({job.model or '-'})")
            console.print(f"  Status: {job.status} ({job.progress:.0%})")
            console.print(f"  Prompt: {job.prompt}")
            console.print(f"  Created: {job.created_at}")
            console.print(f"  Video ID: {job.video_id or '-'}")
            if job.error_message:
                console.print(f"[red]  Error: {job.error_message}[/red]")

    _run(_show())


@jobs_app.command("cancel")
def jobs_cancel(
    job_id: str = typer.Argument(...),
    user_id: int = typer.Option(1, "--user"),
) -> None:
    """Cancel a running job."""
    from videoforge.config.constants import JOB_STATUS_CANCELLED

    async def _cancel() -> None:
        from videoforge.db.session import SessionLocal

        async with SessionLocal() as session:
            job = await GenerationService.get_job(session, job_id, user_id)
            if job is None:
                console.print("[red]Job not found[/red]")
                return
            job.status = JOB_STATUS_CANCELLED
            await session.commit()
            console.print("[green]Job cancelled[/green]")

    _run(_cancel())
