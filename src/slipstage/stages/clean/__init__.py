# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Clean: removes a manifest's system image, and the containers and volumes an interrupted run left behind.
"""

from http import HTTPStatus

from aiodocker import DockerError
from aiodocker.volumes import DockerVolume

from slipstage.engine.client import Connection
from slipstage.errors import EngineError
from slipstage.logger import logger
from slipstage.manifest import Manifest
from slipstage.stages.build import image
from slipstage.stages.disk.constants import LABEL


async def run(connection: Connection, manifest: Manifest) -> None:
    """
    Remove what `manifest`'s builds left in the engine. Raises EngineError on failure.
    """
    docker = connection.docker
    ours = {"label": [f"{LABEL}={manifest.slug}"]}
    try:
        # Containers first, since they hold the volumes and the image
        for container in await docker.containers.list(all=True, filters=ours):
            await container.delete(force=True)
            logger.info("removed container {}", container.id)
        # aiodocker 0.27 doesn't type volumes.list or DockerVolume
        for found in (await docker.volumes.list(filters=ours))["Volumes"] or []:  # type: ignore[no-untyped-call]
            await DockerVolume(docker, found["Name"]).delete()  # type: ignore[no-untyped-call]
            logger.info("removed volume {}", found["Name"])
        await _remove_image(connection, image(manifest))
    except DockerError as exc:
        raise EngineError(exc.message) from exc


async def _remove_image(connection: Connection, name: str) -> None:
    """
    Remove an image, if it's there.
    """
    try:
        await connection.docker.images.delete(name)
    except DockerError as exc:
        if exc.status != HTTPStatus.NOT_FOUND:
            raise
        logger.info("no image {}", name)
    else:
        logger.info("removed image {}", name)


__all__ = ["run"]
