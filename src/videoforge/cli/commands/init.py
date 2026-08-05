"""`videoforge init` commands: database and admin setup."""
from __future__ import annotations

import asyncio

import typer
from rich.console import Console

from videoforge.config.settings import get_settings
from videoforge.db.base import Base

console = Console()
init_app = typer.Typer(help="Initialize database & admin", no_args_is_help=True)


def _run(coro) -> None:
    asyncio.run(coro)


@init_app.command("db")
def init_db() -> None:
    """Create all tables in the database (dev-friendly; prefer alembic)."""
    from videoforge.db import models  # noqa: F401
    from videoforge.db.session import engine

    async def _create() -> None:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        await engine.dispose()

    _run(_create())
    console.print("[green]✅ Database tables created.[/green]")


@init_app.command("ensure-admin")
def ensure_admin() -> None:
    """Create the admin account if missing."""
    from videoforge.services.auth_service import AuthService

    _run(AuthService.ensure_admin())
    settings = get_settings()
    console.print(f"[green]✅ Admin ensured: {settings.admin_email}[/green]")


@init_app.command("seed-demo")
def seed_demo() -> None:
    """Seed a demo project with a generated script and one mock video."""
    from videoforge.services.script_service import ScriptService
    from videoforge.services.project_service import ProjectService
    from videoforge.db.session import SessionLocal
    from videoforge.db.models.user import User
    from sqlalchemy import select
    from videoforge.schemas.project import ProjectCreate

    async def _seed() -> None:
        async with SessionLocal() as session:
            result = await session.execute(select(User).where(User.is_admin.is_(True)))
            admin = result.scalars().first()
            if admin is None:
                console.print("[red]No admin user; run `videoforge init ensure-admin` first.[/red]")
                return
            project = await ProjectService.create(
                session,
                admin.id,
                ProjectCreate(
                    name="Demo Project - 未来城市",
                    description="自动生成的演示项目",
                    settings={"theme": "sci-fi"},
                ),
            )
            script = await ScriptService.generate_and_create(
                session,
                admin.id,
                project.id,
                topic="未来城市",
                genre="科技宣传",
                duration_seconds=30.0,
                language="zh",
            )
            console.print(
                f"[green]✅ Demo seeded: project #{project.id}, script #{script.id} "
                f"({script.title})[/green]"
            )

    _run(_seed())
