# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The disk stage. systemd-repart writes the built system as one GPT disk into a fresh volume.

repart runs in the `systemd-repart` tools container on the host's architecture, outside the Containerfile, with the
system image mounted read-only. The layout in `repart/*.conf` is the installer's contract and isn't configurable.
"""

import io
import tarfile
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from importlib.resources import files
from typing import ClassVar, Final

from aiodocker import DockerError
from aiodocker.types import JSONObject
from pydantic import BaseModel, ByteSize, ConfigDict, TypeAdapter

from slipstage.engine.client import Connection
from slipstage.enums import Registry, Tool
from slipstage.errors import DiskError
from slipstage.logger import command_output, logger
from slipstage.manifest import Manifest
from slipstage.stages.build import image
from slipstage.stages.disk.constants import DEFINITIONS, DISK, OUT, ROOT, SEED, SOURCE_DATE_EPOCH


class Partition(BaseModel):
    """
    A partition from repart's `--json=short` report.
    """

    type: str
    label: str
    raw_size: ByteSize


_REPORT: Final = TypeAdapter(list[Partition])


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
async def new(connection: Connection, manifest: Manifest, registry: Registry | None = None) -> AsyncGenerator[Disk]:
    """
    Pull the tools image and create a fresh volume for the disk.

    The volume is removed on exit, since repart won't overwrite an existing disk.
    """
    tools = Tool.SYSTEMD_REPART.image(manifest.from_.registry(registry))
    try:
        logger.info("pulling {}", tools)
        await connection.docker.images.pull(tools)
        # Untyped in aiodocker 0.27
        created = await connection.docker.volumes.create({"Labels": {"slipstage": "disk"}})  # type: ignore[no-untyped-call]
    except DockerError as exc:
        raise DiskError(exc.message) from exc
    try:
        yield Disk(volume=created.name, tools=tools)
    finally:
        await created.delete()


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
        "Env": [f"SOURCE_DATE_EPOCH={SOURCE_DATE_EPOCH}"],
        # Image mounts are read-only on both engines, and Podman rejects an explicit ReadOnly
        "HostConfig": {
            "Mounts": [
                {"Type": "image", "Source": image(manifest), "Target": ROOT},
                disk.mount,
            ]
        },
    }
    try:
        container = await connection.docker.containers.create(config)
    except DockerError as exc:
        raise DiskError(exc.message) from exc
    try:
        await container.put_archive("/", _definitions())  # type: ignore[no-untyped-call]  # Untyped in aiodocker 0.27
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
        partitions = _REPORT.validate_json("".join(await container.log(stdout=True)))
    except DockerError as exc:
        raise DiskError(exc.message) from exc
    finally:
        await container.delete(force=True)
    logger.info(
        "wrote the disk: {}", ", ".join(f"{each.label} {each.raw_size.human_readable()}" for each in partitions)
    )


def _definitions() -> bytes:
    """
    Pack repart/*.conf into a tar for the archive API, under `DEFINITIONS`, which the tools image lacks.
    """
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for definition in (files(__name__) / "repart").iterdir():
            data = definition.read_bytes()
            info = tarfile.TarInfo(f"{DEFINITIONS.lstrip('/')}/{definition.name}")
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


__all__ = ["Disk", "new", "run"]
