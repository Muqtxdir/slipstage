# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Find engine endpoints that aiodocker doesn't discover on its own.
"""

import asyncio
import os
import sys
from pathlib import Path

from platformdirs import user_runtime_path

from slipstage.errors import EngineUnreachableError
from slipstage.logger import logger


async def podman_url() -> str:
    """
    Return Podman's API URL: the local socket on Linux, otherwise the default machine's endpoint.
    """
    if sys.platform == "linux":
        # Rootful Podman listens under /run and rootless Podman under $XDG_RUNTIME_DIR
        runtime = Path("/run") if os.geteuid() == 0 else user_runtime_path()
        return f"unix://{runtime}/podman/podman.sock"
    # Python on Windows has no AF_UNIX, so use the machine's named pipe instead of its socket
    if sys.platform == "win32":
        pipe = await _machine("{{.ConnectionInfo.PodmanPipe.Path}}")
        return "npipe://" + pipe.replace("\\", "/")
    return "unix://" + await _machine("{{.ConnectionInfo.PodmanSocket.Path}}")


def docker_url() -> str | None:
    """
    Return rootless Docker's socket URL if the socket exists. aiodocker doesn't look there.
    """
    if sys.platform != "linux":
        return None
    socket = user_runtime_path() / "docker.sock"
    if not socket.is_socket():
        return None
    logger.debug("rootless docker's socket is at {}", socket)
    return f"unix://{socket}"


async def _machine(field: str) -> str:
    """
    Read a field of the default Podman machine. Only the podman CLI knows the machine's name and endpoint.
    """
    try:
        process = await asyncio.create_subprocess_exec(
            "podman",
            "machine",
            "inspect",
            f"--format={field}",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
    except FileNotFoundError as exc:
        msg = "podman isn't installed: there's no podman on PATH"
        raise EngineUnreachableError(msg) from exc
    out, err = await process.communicate()
    if process.returncode:
        msg = f"podman has no machine to connect to ({err.decode().strip()}): create one with `podman machine init`"
        raise EngineUnreachableError(msg)
    value = out.decode().strip()
    logger.debug("podman machine inspect: {} is {}", field, value)
    return value
