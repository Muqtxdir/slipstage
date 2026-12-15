# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The disk stage: systemd-repart, in its tools container, writes the system image as a GPT disk into a fresh volume.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from importlib.resources import files
from typing import ClassVar

from aiodocker import DockerError
from aiodocker.types import JSONObject
from pydantic import BaseModel, ByteSize, ConfigDict, TypeAdapter

from slipstage.engine.cleanup import remove
from slipstage.engine.client import Connection
from slipstage.engine.tar import pack
from slipstage.enums import Registry, Tool
from slipstage.errors import DiskError
from slipstage.logger import command_output, logger
from slipstage.manifest import Manifest
from slipstage.stages.build import image
from slipstage.stages.disk.constants import DEFINITIONS, DISK, LABEL, OUT, ROOT, SEED, SOURCE_DATE_EPOCH


class Partition(BaseModel):
    """
    A partition from repart's `--json=short` report.
    """

    label: str
    raw_size: ByteSize


class Disk(BaseModel):
    """
    The volume repart writes a run's disk to, and the tools image used to mount it.
    """

    model_config = ConfigDict(frozen=True)

    volume: str
    tools: str
    path: ClassVar[str] = f"{OUT}/{DISK}"

    @property
    def mount(self) -> JSONObject:
        """
        The volume mount used by the disk's containers.
        """
        return {"Type": "volume", "Source": self.volume, "Target": OUT}


@asynccontextmanager
async def new(connection: Connection, manifest: Manifest, registry: Registry) -> AsyncGenerator[Disk]:
    """
    Pull the tools image and create a fresh volume, removed on exit since repart won't overwrite a disk.
    """
    tools = Tool.SYSTEMD_REPART.image(registry)
    try:
        logger.debug("pulling {}", tools)
        await connection.docker.images.pull(tools)
        # aiodocker 0.27 doesn't type volumes.create or put_archive
        created = await connection.docker.volumes.create({"Labels": {LABEL: manifest.slug}})  # type: ignore[no-untyped-call]
    except DockerError as exc:
        raise DiskError(exc.message) from exc
    try:
        yield Disk(volume=created.name, tools=tools)
    finally:
        await remove(f"volume {created.name}", created.delete())


async def run(connection: Connection, manifest: Manifest, disk: Disk) -> AsyncGenerator[str]:
    """
    Write the system to `disk` and yield repart's output. Raises DiskError on failure.
    """
    argv = [
        "--offline=yes",
        "--empty=create",
        "--size=auto",
        "--dry-run=no",
        "--json=short",
        f"--seed={SEED}",
        f"--architecture={manifest.arch.systemd}",
        f"--definitions={DEFINITIONS}",
        disk.path,
    ]
    config: JSONObject = {
        "Image": disk.tools,
        "Cmd": argv,
        "Labels": {LABEL: manifest.slug},
        "Env": [f"SOURCE_DATE_EPOCH={SOURCE_DATE_EPOCH}"],
        # Image mounts are read-only on both engines, and Podman rejects an explicit ReadOnly
        "HostConfig": {
            "NetworkMode": "none",
            "Mounts": [
                {"Type": "image", "Source": image(manifest), "Target": ROOT},
                disk.mount,
            ],
        },
    }
    try:
        container = await connection.docker.containers.create(config)
    except DockerError as exc:
        raise DiskError(exc.message) from exc
    try:
        await container.put_archive("/", _definitions())  # type: ignore[no-untyped-call]
        await container.start()
        async for line in container.log(stdout=True, stderr=True, follow=True):
            for each in line.splitlines():
                command_output.debug("{}", each)
                yield each
        status = await container.wait()
        if status["StatusCode"] != 0:
            msg = f"systemd-repart exited with {status['StatusCode']}"
            raise DiskError(msg)
        # stdout holds only the --json=short report. repart logs to stderr
        partitions = TypeAdapter(list[Partition]).validate_json("".join(await container.log(stdout=True)))
    except DockerError as exc:
        raise DiskError(exc.message) from exc
    finally:
        await remove(f"container {container.id}", container.delete(force=True))
    logger.info(
        "wrote the disk: {}", ", ".join(f"{each.label} {each.raw_size.human_readable()}" for each in partitions)
    )


def _definitions() -> bytes:
    """
    Pack repart/*.conf into a tar under `DEFINITIONS`, which the tools image lacks.
    """
    prefix = DEFINITIONS.lstrip("/")
    return pack({f"{prefix}/{each.name}": each.read_bytes() for each in (files(__name__) / "repart").iterdir()})


__all__ = ["Disk", "new", "run"]
