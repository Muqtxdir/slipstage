# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The terminal: rich's console on stderr, and the logs on it. Only front ends import it.
"""

from rich.console import Console
from rich.text import Text

from slipstage.logger import DEBUG_FORMAT, FORMAT, logger, without_output
from slipstage.settings import Settings

# stdout is left for results, so scripts can read them
console = Console(stderr=True, highlight=False)


def setup(settings: Settings) -> None:
    """
    Enable slipstage's logs and show them on the console, as `settings.debug` says.
    """
    logger.remove()
    logger.enable("slipstage")
    logger.add(
        lambda message: console.print(Text.from_ansi(message.rstrip()), soft_wrap=True),
        level="DEBUG" if settings.debug else "INFO",
        format=DEBUG_FORMAT if settings.debug else FORMAT,
        filter=None if settings.debug else without_output,
        colorize=True,  # the console drops the colours where they don't belong
    )


__all__ = ["console", "setup"]
