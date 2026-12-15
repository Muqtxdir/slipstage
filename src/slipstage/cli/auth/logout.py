# SPDX-License-Identifier: AGPL-3.0-or-later
"""
`slipstage auth logout`: removes the login the engine keeps.
"""

import typer

from slipstage.cli.utilities import ENGINE, run_engine, settings_of
from slipstage.enums import Engine


def logout_command(
    context: typer.Context,
    registry: str = typer.Argument(help="The registry, such as ghcr.io."),
    *,
    engine: Engine = ENGINE,
) -> None:
    """
    Log out of a registry through podman or docker.
    """
    settings = settings_of(context, engine=engine)
    run_engine(settings.engine, "logout", registry)


__all__ = ["logout_command"]
