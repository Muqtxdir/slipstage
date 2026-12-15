# SPDX-License-Identifier: AGPL-3.0-or-later
"""
slipstage's logger. It stays disabled until a front end enables it and adds sinks.

`slipstage.logger.terminal.setup(settings)` does both for a terminal, and `log_to_file` adds a file for each run.
"""

from collections.abc import Mapping
from typing import Any, Final

from loguru import logger

from slipstage.settings.paths import Paths

logger.disable("slipstage")

# How log lines read on a console, and with `Settings.debug`
FORMAT: Final = "<level>{level: <7}</level> {message}"
DEBUG_FORMAT: Final = "<level>{level: <7}</level> <green>{time:HH:mm:ss}</green> <cyan>{name}:{line}</cyan> {message}"

# Command output. It goes to the log file, and a console can drop it with without_output
command_output: Final = logger.bind(output=True)


def without_output(record: Mapping[str, Any]) -> bool:
    """
    Sink filter that drops command output.
    """
    return not record["extra"].get("output", False)


def log_to_file(slug: str) -> int:
    """
    Log DEBUG and above to a new file for each run of `slug`. Keeps the 10 newest files.
    """
    # diagnose=True would write traceback variables, including secrets, to disk
    return logger.add(Paths().log_dir / slug / "slipstage_{time}.log", level="DEBUG", retention=10, diagnose=False)


__all__ = ["DEBUG_FORMAT", "FORMAT", "command_output", "log_to_file", "logger", "without_output"]
