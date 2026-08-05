"""`videoforge serve` commands - run API & workers locally."""
from __future__ import annotations

import typer
from rich.console import Console

console = Console()
serve_app = typer.Typer(help="Run services", no_args_is_help=True)


@serve_app.command("api")
def serve_api(
    host: str = typer.Option("0.0.0.0", "--host"),
    port: int = typer.Option(8000, "--port"),
    reload: bool = typer.Option(False, "--reload"),
) -> None:
    """Run the FastAPI server."""
    import uvicorn

    console.print(f"[green]Starting API on {host}:{port}[/green]")
    uvicorn.run("videoforge.main:app", host=host, port=port, reload=reload)


@serve_app.command("worker")
def serve_worker(
    queues: str = typer.Option("default,generation,evaluation,cleanup", "--queues", "-q"),
    concurrency: int = typer.Option(4, "--concurrency", "-c"),
) -> None:
    """Run the Celery worker."""
    from videoforge.workers.celery_app import celery_app

    console.print(f"[green]Starting worker (queues: {queues})[/green]")
    celery_app.worker_main(
        [
            "worker",
            "-l",
            "info",
            "-Q",
            queues,
            "--concurrency",
            str(concurrency),
        ]
    )


@serve_app.command("beat")
def serve_beat() -> None:
    """Run the Celery beat scheduler."""
    from videoforge.workers.celery_app import celery_app

    console.print("[green]Starting beat scheduler[/green]")
    celery_app.worker_main(["beat", "-l", "info"])
