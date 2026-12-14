# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The export stage. Streams the disk out of its volume into `<slug>.raw.zst`, in seekable zstd, on the host.

The archive API sends the whole disk because its tar isn't sparse, so the disk is compressed as it arrives and
never lands on the host uncompressed.
"""

import asyncio
import hashlib
import io
import tarfile
from collections.abc import Buffer
from pathlib import Path
from typing import override

from aiodocker import DockerError
from aiodocker.types import JSONObject
from aiohttp import StreamReader
from pydantic import BaseModel, ByteSize, ConfigDict, Field
from pyzstd import SeekableZstdFile

from slipstage.engine.client import Connection
from slipstage.errors import ExportError
from slipstage.logger import logger
from slipstage.manifest import Manifest
from slipstage.stages.disk import Disk
from slipstage.stages.export.constants import CHUNK_SIZE, FRAME_SIZE, SUFFIX


class Exported(BaseModel):
    """
    The compressed disk on the host and its digests.
    """

    model_config = ConfigDict(frozen=True)

    path: Path
    digest: str = Field(description="sha256 of the compressed file, used as the artifact layer's digest")
    size: ByteSize
    disk_digest: str = Field(description="sha256 of the raw disk, the same however it is compressed")
    disk_size: ByteSize


async def run(connection: Connection, manifest: Manifest, disk: Disk, directory: Path) -> Exported:
    """
    Export `disk` to `directory`. Raises ExportError on failure.
    """
    path = directory / f"{manifest.slug}{SUFFIX}"
    # The archive API needs a container, so create one with the volume and never start it
    config: JSONObject = {"Image": disk.tools, "HostConfig": {"Mounts": [disk.mount]}}
    logger.info("exporting the disk to {}", path)
    try:
        container = await connection.docker.containers.create(config)
        try:
            # aiodocker's get_archive() reads the whole tar into memory, so stream the request directly
            async with connection.docker._query(
                f"containers/{container.id}/archive", "GET", params={"path": disk.path}
            ) as response:
                try:
                    body = _Body(response.content, asyncio.get_running_loop())
                    exported = await asyncio.to_thread(_write, body, path)
                finally:
                    # On Docker, removing the container hangs while its archive is half read
                    response.close()
        finally:
            await container.delete(force=True)
    except DockerError as exc:
        raise ExportError(exc.message) from exc
    except OSError as exc:
        msg = f"can't write {path}: {exc}"
        raise ExportError(msg) from exc
    logger.info("exported {}: {} to {}", path, exported.disk_size.human_readable(), exported.size.human_readable())
    logger.debug("digests: {} (file), {} (disk)", exported.digest, exported.disk_digest)
    return exported


class _Body(io.RawIOBase):
    """
    Exposes the response body as a file to a worker thread. Each read waits on the event loop for more bytes.
    """

    def __init__(self, content: StreamReader, loop: asyncio.AbstractEventLoop) -> None:
        self.content = content
        self.loop = loop

    @override
    def readable(self) -> bool:
        return True

    @override
    def readinto(self, buffer: Buffer) -> int:
        view = memoryview(buffer).cast("B")
        data = asyncio.run_coroutine_threadsafe(self.content.read(len(view)), self.loop).result()
        view[: len(data)] = data
        return len(data)


def _write(body: _Body, path: Path) -> Exported:
    """
    Compress the disk to `path`. Runs in a worker thread because every file operation blocks.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    # Write to a temporary name and rename, so a failed export never leaves a partial file
    partial = path.with_name(f".{path.name}.partial")
    try:
        disk_digest, disk_size = _compress(body, partial)
        partial.replace(path)
    finally:
        partial.unlink(missing_ok=True)
    return Exported(
        path=path,
        digest=_digest(path),
        size=ByteSize(path.stat().st_size),
        disk_digest=disk_digest,
        disk_size=ByteSize(disk_size),
    )


def _compress(body: _Body, partial: Path) -> tuple[str, int]:
    """
    Compress the disk from the archive's tar into seekable zstd at the default level. Returns its sha256 and size.
    """
    disk = hashlib.sha256()
    with tarfile.open(fileobj=body, mode="r|") as tar:
        member = tar.next()
        source = tar.extractfile(member) if member else None
        if member is None or source is None:
            msg = "the disk's archive holds no file"
            raise ExportError(msg)
        with SeekableZstdFile(partial, "w", max_frame_content_size=FRAME_SIZE) as out:
            while chunk := source.read(CHUNK_SIZE):
                disk.update(chunk)
                out.write(chunk)
    return f"sha256:{disk.hexdigest()}", member.size


def _digest(path: Path) -> str:
    """
    Return a file's sha256 in OCI digest form.
    """
    with path.open("rb") as file:
        return f"sha256:{hashlib.file_digest(file, 'sha256').hexdigest()}"


__all__ = ["Exported", "run"]
