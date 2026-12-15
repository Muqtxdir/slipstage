# SPDX-License-Identifier: AGPL-3.0-or-later
"""
`slipstage clean`: removes what builds left in the engine.
"""

import asyncio

import typer

from slipstage.cli.utilities import ENGINE, project, settings_of
from slipstage.engine.client import connect
from slipstage.enums import Engine
from slipstage.manifest import Manifest
from slipstage.settings import Settings
from slipstage.stages import clean


def clean_command(context: typer.Context, *, engine: Engine = ENGINE) -> None:
    """
    Remove the system image and anything an interrupted build left behind. Keeps the disk.
    """
    settings = settings_of(context, engine=engine)
    asyncio.run(_clean(project(), settings))


async def _clean(manifest: Manifest, settings: Settings) -> None:
    """
    Connect to the engine and clean it.
    """
    async with connect(settings.engine, settings.engine_url) as connection:
        await clean.run(connection, manifest)


__all__ = ["clean_command"]
