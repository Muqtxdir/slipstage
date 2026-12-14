# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The build stage. Builds the manifest's Containerfile as `localhost/slipstage/<slug>`.
"""

import json
from collections.abc import AsyncGenerator

from slipstage.stages.build.render import render, stages
from slipstage.engine.build import build
from slipstage.engine.client import Connection
from slipstage.enums import Registry
from slipstage.errors import BuildError
from slipstage.manifest import Manifest
from slipstage.plugins.base import Run
from slipstage.stages.build.constants import REPOSITORY


def image(manifest: Manifest) -> str:
    """
    Return the system image name.
    """
    return f"{REPOSITORY}/{manifest.slug}"


def failed_step(message: str, manifest: Manifest) -> str | None:
    """
    Return the `what` of the RUN that caused a build error, such as `build.tools`.
    """
    for stage in stages(manifest):
        for instruction in stage.instructions:
            if not isinstance(instruction, Run):
                continue
            command = " ".join(instruction.command)
            # Podman quotes the command verbatim, and Docker escapes quotes and backslashes the way JSON does. Both
            # end with a closing quote, so a command can't match a longer one that starts with it
            if f'{command}"' in message or json.dumps(command, ensure_ascii=False) in message:
                return instruction.what
    return None


async def run(
    connection: Connection, manifest: Manifest, *, registry: Registry | None = None, no_cache: bool = False
) -> AsyncGenerator[str]:
    """
    Build the system image and yield its output. A BuildError names the failing step.
    """
    containerfile = render(manifest, connection.engine, registry)
    try:
        async for line in build(connection, containerfile, image(manifest), no_cache=no_cache):
            yield line
    except BuildError as exc:
        step = failed_step(str(exc), manifest)
        if step is None:
            raise
        raise BuildError(str(exc), step=step) from exc
