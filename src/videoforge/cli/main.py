"""VideoForge Studio CLI - Typer application.

Usage:
    videoforge init db
    videoforge init ensure-admin
    videoforge generate --prompt "..." --engine mock
    videoforge script generate --topic "..." --project 1
    videoforge jobs list
    videoforge models list
    videoforge eval --video 1
    videoforge serve
"""
from __future__ import annotations

import logging
from typing import Optional

import typer
from rich.console import Console

from videoforge.config.logging import setup_logging

console = Console()
app = typer.Typer(
    name="videoforge",
    help="VideoForge Studio CLI - video generation orchestration platform.",
    no_args_is_help=True,
    add_completion=False,
)


@app.callback()
def main_callback(verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose logging")) -> None:
    setup_logging(logging.DEBUG if verbose else logging.INFO)


# Register sub-command groups
from videoforge.cli.commands import eval as eval_cmd  # noqa: E402
from videoforge.cli.commands import generate as gen_cmd  # noqa: E402
from videoforge.cli.commands import init as init_cmd  # noqa: E402
from videoforge.cli.commands import jobs as jobs_cmd  # noqa: E402
from videoforge.cli.commands import models as models_cmd  # noqa: E402
from videoforge.cli.commands import script as script_cmd  # noqa: E402
from videoforge.cli.commands import serve as serve_cmd  # noqa: E402

app.add_typer(init_cmd.init_app, name="init", help="Initialize database & admin")
app.add_typer(gen_cmd.gen_app, name="generate", help="Generate a video")
app.add_typer(script_cmd.script_app, name="script", help="Script generation")
app.add_typer(jobs_cmd.jobs_app, name="jobs", help="Manage generation jobs")
app.add_typer(models_cmd.models_app, name="models", help="List engines/models")
app.add_typer(eval_cmd.eval_app, name="eval", help="Evaluate videos")
app.add_typer(serve_cmd.serve_app, name="serve", help="Run services")


if __name__ == "__main__":
    app()
