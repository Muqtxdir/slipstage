# SPDX-License-Identifier: AGPL-3.0-or-later
"""
`slipstage auth login`: logs in with the engine, which keeps the login. slipstage never stores one.
"""

import typer

from slipstage.cli.utilities import ENGINE, run_engine, settings_of
from slipstage.enums import Engine


def login_command(
    context: typer.Context,
    registry: str = typer.Argument(help="The registry, such as ghcr.io."),
    *,
    username: str | None = typer.Option(None, "--username", "-u", help="Asked for if not given."),
    password_stdin: bool = typer.Option(False, "--password-stdin", help="Read the password from stdin, as in CI."),
    engine: Engine = ENGINE,
) -> None:
    """
    Log in to a registry through podman or docker.
    """
    settings = settings_of(context, engine=engine)
    options = [f"--username={username}"] if username else []
    if password_stdin:
        options.append("--password-stdin")
    run_engine(settings.engine, "login", *options, registry)


__all__ = ["login_command"]
