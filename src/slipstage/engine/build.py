# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Build a Containerfile through the engine's `/build` API. The same request works on Docker and Podman.
"""

import base64
import io
import tarfile
from collections.abc import AsyncGenerator
from typing import Final

from aiodocker import DockerError
from aiodocker.jsonstream import json_stream_stream

from slipstage.engine.buildkit.control_pb2 import StatusResponse
from slipstage.engine.client import Connection
from slipstage.errors import BuildError
from slipstage.logger import command_output, logger

# The only file in the build context, and the name the build reads it by
_CONTAINERFILE: Final = "Containerfile"

# Each engine ignores the other's parameters, so one request works on both.
# version=2 selects BuildKit on Docker. Podman always builds with buildah.
# pull=1 pulls base images again every time, because tags like :latest move.
# jobs=0 lets Podman build every ready stage in parallel.
# rm and forcerm make buildah remove its working containers, even after a failed build.
_PARAMETERS: Final = {
    "version": "2",
    "pull": "1",
    "jobs": "0",
    "rm": "1",
    "forcerm": "1",
    "dockerfile": _CONTAINERFILE,
}


async def build(connection: Connection, containerfile: str, tag: str, *, no_cache: bool = False) -> AsyncGenerator[str]:
    """
    Build `containerfile` as `tag` and yield its output line by line.

    Each step is yielded as it starts, followed by its RUN output. Podman sends buildah's text and Docker sends
    BuildKit progress, which is decoded here. Raises BuildError if the build fails.
    """
    parameters = {**_PARAMETERS, "t": tag, "nocache": "1" if no_cache else "0"}
    logger.info("building {} with {}", tag, connection.engine)
    logger.debug("build parameters: {}", parameters)
    # BuildKit resends a step whenever it changes, so each name is shown only once
    started: set[str] = set()
    try:
        # aiodocker's images.build() can't pass version or jobs, so send the request directly
        async with connection.docker._query(
            "build",
            "POST",
            params=parameters,
            data=_context(containerfile),
            headers={"content-type": "application/x-tar"},
        ) as response:
            # Build errors arrive in the stream of a 200 response, and json_stream_stream raises DockerStreamError
            async for message in json_stream_stream(response):
                match message:
                    case {"stream": str(text)}:
                        lines = text.splitlines()
                    case {"id": "moby.buildkit.trace", "aux": str(trace)}:
                        lines = _progress(StatusResponse.FromString(base64.b64decode(trace)), started)
                    case _:
                        lines = []
                for line in lines:
                    command_output.debug("{}", line)  # Pass the line as an argument so loguru leaves its braces alone
                    yield line
    except DockerError as exc:
        raise BuildError(exc.message.strip()) from exc  # Podman's message ends with a newline
    logger.info("built {}", tag)


def _progress(status: StatusResponse, started: set[str]) -> list[str]:
    """
    Turn BuildKit progress into lines. A step's name appears once, when it starts, followed by its output.
    """
    lines = []
    for vertex in status.vertexes:
        if vertex.HasField("started") and vertex.digest not in started:
            started.add(vertex.digest)
            lines.append(vertex.name)
    for log in status.logs:
        lines += log.msg.decode(errors="replace").splitlines()
    return lines


def _context(containerfile: str) -> bytes:
    """
    Return the build context: a ustar tar holding only the Containerfile. Both engines misread tarfile's default.
    """
    data = containerfile.encode()
    info = tarfile.TarInfo(_CONTAINERFILE)
    info.size = len(data)
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        tar.addfile(info, io.BytesIO(data))
    return buffer.getvalue()
