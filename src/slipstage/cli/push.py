# SPDX-License-Identifier: AGPL-3.0-or-later
"""
`slipstage push`: pushes the built disk to a registry.
"""

import asyncio
from pathlib import Path

import typer

from slipstage.cli.follow import spinner
from slipstage.cli.utilities import project, settings_of
from slipstage.logger import log_to_file
from slipstage.manifest import Manifest
from slipstage.settings import Settings
from slipstage.stages import export, push


def push_command(
    context: typer.Context,
    repository: str = typer.Argument(help="Where to push, such as ghcr.io/owner/name."),
    *,
    tag: list[str] | None = typer.Option(None, "--tag", "-t", show_default="the version", help="Repeat for more."),
) -> None:
    """
    Push the disk in the current folder and print its reference.
    """
    manifest = project()
    tags = tag or ([manifest.version] if manifest.version else [])
    if not tags:
        msg = "the manifest has no version to use as the tag, so give one"
        raise typer.BadParameter(msg, param_hint="--tag")
    target = push.target(repository, tags)
    log_to_file(manifest.slug)
    typer.echo(asyncio.run(_push(manifest, target, settings_of(context))))


async def _push(manifest: Manifest, target: push.Target, settings: Settings) -> str:
    """
    Push the exported disk and return the reference that pulls exactly it.
    """
    with spinner("push", logged=settings.debug):
        pushed = await push.run(manifest, await export.find(manifest, Path()), target)
    return f"{pushed.repository}@{pushed.digest}"


__all__ = ["push_command"]
