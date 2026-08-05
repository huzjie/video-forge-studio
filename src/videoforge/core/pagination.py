"""Pagination helpers."""
from __future__ import annotations

from typing import TypeVar

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from videoforge.schemas.common import Page

T = TypeVar("T")


async def paginate_query(
    session: AsyncSession,
    stmt: Select,
    page: int,
    page_size: int,
    order_by: object | None = None,
) -> Page:
    """Execute a select query with pagination, returning a Page wrapper."""
    page = max(1, page)
    page_size = max(1, min(page_size, 100))

    # Count total rows
    count_stmt = select(func.count()).select_from(stmt.order_by(None).subquery())
    total = (await session.execute(count_stmt)).scalar_one()

    if order_by is not None:
        stmt = stmt.order_by(order_by)

    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    rows = (await session.execute(stmt)).scalars().all()

    pages = max(1, -(-total // page_size)) if total else 0
    return Page(items=list(rows), total=total, page=page, page_size=page_size, pages=pages)


__all__ = ["paginate_query"]
