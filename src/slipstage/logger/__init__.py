# SPDX-License-Identifier: AGPL-3.0-or-later
"""
slipstage's logger. It stays disabled until a front end enables it and adds sinks.

A front end sets it up like this:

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

# Command output. It goes to the log file, and a console can drop it with without_output
command_output: Final = logger.bind(output=True)


def without_output(record: Mapping[str, Any]) -> bool:
    """
    Sink filter that drops command output.
    """
    return not record["extra"].get("output", False)


def log_to_file(slug: str, *, directory: Path = LOG_DIRECTORY) -> int:
    """
    Log DEBUG and above to a new file in `directory`/`slug` for each run. Keeps the 10 newest files.
    """
    # diagnose=True would write traceback variables, including secrets, to disk
    return logger.add(directory / slug / "slipstage_{time}.log", level="DEBUG", retention=10, diagnose=False)


__all__ = ["LOG_DIRECTORY", "command_output", "log_to_file", "logger", "without_output"]
