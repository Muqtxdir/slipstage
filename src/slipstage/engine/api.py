# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The two requests aiodocker's public API can't make, through its private `Docker._query`. Its only uses.
"""

from collections.abc import AsyncGenerator, Mapping
from contextlib import asynccontextmanager

from aiohttp import ClientResponse

from slipstage.engine.client import Connection


@asynccontextmanager
async def build(connection: Connection, params: Mapping[str, str], context: bytes) -> AsyncGenerator[ClientResponse]:
    """
    POST `/build` with a tar `context`. `images.build()` can't pass `version` or `jobs`.
    """
    async with connection.docker._query(
        "build", "POST", params=dict(params), data=context, headers={"content-type": "application/x-tar"}
    ) as response:
        yield response


@asynccontextmanager
async def archive(connection: Connection, container: str, path: str) -> AsyncGenerator[ClientResponse]:
    """
    Stream `path` from `container` as a tar. `get_archive()` reads it all into memory, too much for a disk.
    """
    async with connection.docker._query(f"containers/{container}/archive", "GET", params={"path": path}) as response:
        yield response


__all__ = ["archive", "build"]
