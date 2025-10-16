"""Utilities to integrate tensor logic experiments with Weights & Biases."""

from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Generator

try:
    import wandb
except ModuleNotFoundError:  # pragma: no cover
    wandb = None  # type: ignore
else:  # pragma: no cover
    if not hasattr(wandb, "init"):
        wandb = None  # type: ignore


@contextmanager
def wandb_logging(config: dict[str, Any], run_name: str | None = None) -> Generator[Any, None, None]:
    """Context manager that yields an active wandb run if wandb is available."""

    if wandb is None:
        yield None
        return

    run = wandb.init(project=config.get("project", "tensor-logic"), name=run_name, config=config)
    try:
        yield run
    finally:
        wandb.finish()



def to_histogram(data: Any) -> Any:
    """Return a wandb Histogram when wandb is available, otherwise the raw data."""

    if wandb is None:
        return data
    return wandb.Histogram(data)
