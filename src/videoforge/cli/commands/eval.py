"""`videoforge eval` commands - video quality evaluation."""
from __future__ import annotations

import asyncio

import typer
from rich.console import Console

console = Console()
eval_app = typer.Typer(help="Evaluate videos", no_args_is_help=True)


def _run(coro) -> None:
    asyncio.run(coro)


@eval_app.command("video")
def eval_video(
    video_id: int = typer.Argument(...),
    user_id: int = typer.Option(1, "--user"),
) -> None:
    """Run quality evaluation on a video and print the report."""
    from videoforge.services.evaluation_service import EvaluationService
    from videoforge.services.video_service import VideoService

    async def _eval() -> None:
        from videoforge.db.session import SessionLocal

        async with SessionLocal() as session:
            video = await VideoService.get_owned(session, video_id, user_id)
            if video is None:
                console.print("[red]Video not found[/red]")
                return
            evaluation = await EvaluationService.evaluate_video(session, video)
            console.print(
                f"[bold]Video #{video.id} evaluation[/bold] "
                f"score={evaluation.overall_score:.2f} "
                f"passed={'✅' if evaluation.passed else '❌'}"
            )
            console.print(evaluation.report or "")

    _run(_eval())


@eval_app.command("list")
def eval_list(
    video_id: int = typer.Argument(...),
    user_id: int = typer.Option(1, "--user"),
) -> None:
    """List all evaluations for a video."""
    from videoforge.services.evaluation_service import EvaluationService
    from videoforge.services.video_service import VideoService

    async def _list() -> None:
        from videoforge.db.session import SessionLocal

        async with SessionLocal() as session:
            video = await VideoService.get_owned(session, video_id, user_id)
            if video is None:
                console.print("[red]Video not found[/red]")
                return
            evals = await EvaluationService.list_for_video(session, video_id)
            for evaluation in evals:
                console.print(
                    f"#{evaluation.id} score={evaluation.overall_score:.2f} "
                    f"passed={'✅' if evaluation.passed else '❌'} {evaluation.created_at}"
                )

    _run(_list())
