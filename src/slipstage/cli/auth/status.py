# SPDX-License-Identifier: AGPL-3.0-or-later
"""
`slipstage auth status`: shows the logins push would use.
"""

import asyncio

import typer

from slipstage.errors import RegistryError
from slipstage.logger import logger
from slipstage.registry.login import find_login, registries


def status_command() -> None:
    """
    Show the registries you're logged in to. Doesn't check that they still accept the login.
    """
    if not asyncio.run(_show()):
        msg = "not logged in to any registry: run `slipstage auth login`"
        raise RegistryError(msg)


async def _show() -> bool:
    """
    Print each registry and its username. Returns whether there were any.
    """
    found = False
    for registry in registries():
        try:
            credential = await find_login(registry)
        except RegistryError as exc:
            # One broken helper shouldn't hide the other logins
            logger.warning("{}: {}", registry, exc)
            continue
        if not credential.empty:
            typer.echo(f"{registry}: logged in as {credential.username}")
            found = True
    return found


__all__ = ["status_command"]
