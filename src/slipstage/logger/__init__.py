# SPDX-License-Identifier: AGPL-3.0-or-later
"""
slipstage's logger: off until a front end enables it and adds its sinks.

    logger.enable("slipstage")
    logger.add(sys.stderr, level="DEBUG" if settings.debug else "INFO", filter=without_output)
    sink = log_to_file(manifest.slug)
"""

from collections.abc import Mapping
from pathlib import Path
from typing import Any, Final

from loguru import logger
from platformdirs import user_log_path

logger.disable("slipstage")

LOG_DIRECTORY: Final = user_log_path("slipstage", appauthor=False)

# what commands print: kept in the log file, left out of a console that shows it from the events
command_output: Final = logger.bind(output=True)


def without_output(record: Mapping[str, Any]) -> bool:
    """
    A sink filter that drops commands' output.
    """
    return not record["extra"].get("output", False)


def log_to_file(slug: str, *, directory: Path = LOG_DIRECTORY, keep: int = 10) -> int:
    """
    Log DEBUG and up to a new file per run in `directory`/`slug`, keeping the newest `keep`.
    """
    # diagnose would write traceback variables, secrets included, to disk
    return logger.add(directory / slug / "slipstage_{time}.log", level="DEBUG", retention=keep, diagnose=False)


__all__ = ["LOG_DIRECTORY", "command_output", "log_to_file", "logger", "without_output"]
