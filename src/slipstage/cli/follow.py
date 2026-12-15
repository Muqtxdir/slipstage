# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Following a stage's output: its latest line on a terminal, every line without one. With --debug the log shows it.
"""

from collections import deque
from collections.abc import AsyncGenerator
from contextlib import AbstractContextManager, nullcontext

from rich.text import Text

from slipstage.cli.terminal import console
from slipstage.errors import SlipstageError


def spinner(title: str, *, logged: bool = False) -> AbstractContextManager[object]:
    """
    A spinner while a stage without output runs, or nothing if its logs are on the terminal.
    """
    return nullcontext() if logged else console.status(f"[bold]{title}")


async def follow(title: str, output: AsyncGenerator[str], *, logged: bool = False) -> None:
    """
    Run a stage by iterating its output. Prints nothing if it is `logged` to the terminal already.
    """
    if logged or not console.is_terminal:
        async for line in output:
            if not logged:
                console.out(line)
        return
    # What to show if the stage fails
    tail: deque[str] = deque(maxlen=20)
    with console.status(f"[bold]{title}") as status:
        try:
            async for line in output:
                tail.append(line)
                label = Text.assemble((title, "bold"), "  ", Text.from_ansi(line, style="dim"))
                # The spinner and its space take two columns
                label.truncate(console.width - 2, overflow="ellipsis")
                status.update(label)
        except SlipstageError:
            if tail:
                console.out(*tail, sep="\n")
            raise


__all__ = ["follow", "spinner"]
