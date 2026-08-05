"""Retry utilities built on tenacity with sane defaults."""
from __future__ import annotations

from typing import Callable, TypeVar

from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

T = TypeVar("T")


def with_retry(
    exceptions: tuple[type[Exception], ...] = (Exception,),
    attempts: int = 3,
    min_wait: float = 1.0,
    max_wait: float = 10.0,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Decorator adding exponential-backoff retry to an async/sync callable."""
    return retry(
        retry=retry_if_exception_type(exceptions),
        stop=stop_after_attempt(attempts),
        wait=wait_exponential(multiplier=min_wait, max=max_wait),
        reraise=True,
    )


__all__ = ["with_retry"]
