"""`videoforge generate` commands - run a generation job."""
from __future__ import annotations

import asyncio
import json

import typer
from rich.console import Console

console = Console()
gen_app = typer.Typer(help="Generate a video", no_args_is_help=True)


def _run(coro) -> None:
    asyncio.run(coro)


@gen_app.command("run")
def generate_run(
    prompt: str = typer.Option(..., "--prompt", "-p", help="Video prompt"),
    engine: str = typer.Option("mock", "--engine", "-e", help="Engine id"),
    width: int = typer.Option(1280, "--width"),
    height: int = typer.Option(720, "--height"),
    duration: float = typer.Option(5.0, "--duration", "-d"),
    negative_prompt: str = typer.Option("", "--negative", "-n"),
    seed: int | None = typer.Option(None, "--seed", "-s"),
    project_id: int | None = typer.Option(None, "--project"),
    user_id: int = typer.Option(1, "--user"),
    wait: bool = typer.Option(True, "--wait/--no-wait", help="Wait for completion"),
) -> None:
    """Create a generation job and (optionally) wait for it to finish."""
    from videoforge.db.session import SessionLocal
    from videoforge.schemas.job import GenerationParams, JobCreate
    from videoforge.services.generation_service import GenerationService
    from videoforge.services.video_service import VideoService

    params = GenerationParams(
        width=width, height=height, duration_seconds=duration, seed=seed
    )
    data = JobCreate(
        project_id=project_id,
        engine=engine,
        prompt=prompt,
        negative_prompt=negative_prompt or None,
        parameters=params,
    )

    async def _run_job() -> None:
        async with SessionLocal() as session:
            job = await GenerationService.create_job(session, user_id, data)
            console.print(f"[blue]Job created: {job.id} ({job.engine})[/blue]")
            if not wait:
                console.print(f"Status: {job.status}")
                return
            # Poll until terminal
            import time

            from videoforge.config.constants import JOB_TERMINAL_STATES

            for _ in range(120):
                refreshed = await GenerationService.get_job(session, job.id, user_id)
                if refreshed is None:
                    break
                if refreshed.status in JOB_TERMINAL_STATES:
                    console.print(f"[green]✅ Job {refreshed.status}: {refreshed.status}[/green]")
                    if refreshed.video_id:
                        video = await VideoService.get_owned(session, refreshed.video_id, user_id)
                        if video:
                            console.print(f"Video #{video.id}: {video.file_path or video.url}")
                    if refreshed.error_message:
                        console.print(f"[red]Error: {refreshed.error_message}[/red]")
                    return
                await asyncio.sleep(1)
            console.print("[yellow]Timed out waiting for job; check `videoforge jobs show`[/yellow]")

    _run(_run_job())


@gen_app.command("storyboard")
def generate_storyboard(
    project_id: int = typer.Option(..., "--project"),
    script_id: int = typer.Option(..., "--script"),
    engine: str = typer.Option("mock", "--engine"),
    user_id: int = typer.Option(1, "--user"),
) -> None:
    """Expand a script into per-scene generation jobs (storyboard)."""
    from videoforge.db.session import SessionLocal
    from videoforge.llm.storyboard import StoryboardGenerator
    from videoforge.schemas.job import GenerationParams, JobCreate
    from videoforge.services.generation_service import GenerationService
    from videoforge.services.script_service import ScriptService

    async def _run() -> None:
        async with SessionLocal() as session:
            script = await ScriptService.get(session, script_id)
            if script is None:
                console.print("[red]Script not found[/red]")
                return
            scenes = await ScriptService.scenes(script)
            shots = StoryboardGenerator().build(
                {"scenes": scenes, "title": script.title}, engine=engine
            )
            console.print(f"Creating {len(shots)} scene jobs...")
            for shot in shots:
                data = JobCreate(
                    project_id=project_id,
                    engine=shot["engine"],
                    prompt=shot["prompt"],
                    parameters=GenerationParams(
                        width=shot["width"],
                        height=shot["height"],
                        duration_seconds=shot["duration_seconds"],
                        seed=shot["seed"],
                    ),
                )
                job = await GenerationService.create_job(session, user_id, data)
                console.print(f"  [blue]{job.id[:8]}[/blue] scene {shot['index']}: {shot['prompt'][:50]}")

    _run(_run())
