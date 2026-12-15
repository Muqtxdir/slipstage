# SPDX-License-Identifier: AGPL-3.0-or-later
"""
What the commands share.
"""

import subprocess
from importlib.metadata import version
from pathlib import Path
from typing import Any, Final

import typer

from slipstage.enums import Engine
from slipstage.errors import EngineError
from slipstage.manifest import Manifest
from slipstage.settings import Settings
from slipstage.stages import check


def setting(field: str, *names: str) -> Any:
    """
    An option for a setting, with the default, description and environment variable `Settings` gives it.
    """
    info = Settings.model_fields[field]
    about = info.description or ""
    envvar = f"{Settings.model_config['env_prefix']}{field.upper()}"
    return typer.Option(info.default, *names, envvar=envvar, help=f"{about[:1].upper()}{about[1:]}.")


ENGINE: Final = setting("engine", "--engine")


def print_version(show: bool) -> None:
    """
    Print the version and exit.
    """
    if show:
        typer.echo(version("slipstage"))
        raise typer.Exit


def settings_of(context: typer.Context, **options: object) -> Settings:
    """
    The root command's settings, with the command's own options.
    """
    settings: Settings = context.obj
    return settings.model_copy(update=options)


def project() -> Manifest:
    """
    The checked manifest in the current folder.
    """
    _, manifest = check.run(Path())
    return manifest


def run_engine(engine: Engine, *args: str) -> None:
    """
    Run the engine's own command in this terminal, exiting with its status if it fails.
    """
    try:
        status = subprocess.run([engine, *args], check=False).returncode
    except FileNotFoundError as exc:
        msg = f"{engine} isn't installed: there's no {engine} on PATH"
        raise EngineError(msg) from exc
    if status:
        raise typer.Exit(status)


__all__ = ["ENGINE", "print_version", "project", "run_engine", "setting", "settings_of"]
