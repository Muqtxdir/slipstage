# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The `slipstage` command's entry point.
"""

from traceback import walk_tb

import typer
from pydantic import ValidationError

from slipstage.cli import auth
from slipstage.cli.build import build_command
from slipstage.cli.check import check_command
from slipstage.cli.clean import clean_command
from slipstage.cli.init import init_command
from slipstage.cli.push import push_command
from slipstage.cli.terminal import setup
from slipstage.cli.utilities import print_version, setting
from slipstage.errors import SlipstageError
from slipstage.logger import logger
from slipstage.settings import Settings

# Local variables may hold secrets
app = typer.Typer(name="slipstage", add_completion=False, no_args_is_help=True, pretty_exceptions_show_locals=False)
app.command(name="init")(init_command)
app.command(name="check")(check_command)
app.command(name="build")(build_command)
app.command(name="push")(push_command)
app.command(name="clean")(clean_command)
app.add_typer(auth.app, name="auth")


@app.callback()
def root(
    context: typer.Context,
    *,
    _version: bool = typer.Option(False, "--version", callback=print_version, is_eager=True, help="Show the version."),
    debug: bool = setting("debug", "--debug/--no-debug"),
) -> None:
    """
    Build a bootable disk from the slipstage.yaml in the current folder and push it to a registry.
    """
    try:
        settings = Settings(debug=debug)
    except ValidationError as exc:
        msg = "; ".join(f"SLIPSTAGE_{str(error['loc'][0]).upper()}: {error['msg']}" for error in exc.errors())
        raise typer.BadParameter(msg) from exc
    setup(settings)
    context.obj = settings


def main() -> None:
    """
    Run the command. A SlipstageError ends it with its message and exit code 1.
    """
    try:
        app()
    except SlipstageError as exc:
        # Logged as from where it was raised, not from here
        *_, (frame, line) = walk_tb(exc.__traceback__)
        logger.patch(lambda record: record.update({"name": frame.f_globals["__name__"], "line": line})).error("{}", exc)
        raise SystemExit(1) from None
