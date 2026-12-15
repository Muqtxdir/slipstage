# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Removing what a stage leaves in the engine.
"""

from collections.abc import Awaitable

from aiodocker import DockerError

from slipstage.logger import logger


async def remove(what: str, deletion: Awaitable[object]) -> None:
    """
    Await `deletion`, only warning if it fails, so it never hides a stage's own result or error.
    """
    try:
        await deletion
    except DockerError as exc:
        logger.warning("couldn't remove {}: {}", what, exc.message)


__all__ = ["remove"]
