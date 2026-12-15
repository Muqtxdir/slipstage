# SPDX-License-Identifier: AGPL-3.0-or-later
"""
An authorized HTTP session with one registry.
"""

from collections.abc import AsyncGenerator
from contextlib import AbstractContextManager, asynccontextmanager, nullcontext
from http import HTTPStatus
from pathlib import Path
from typing import IO, Self

from aiohttp import ClientError, ClientResponse, ClientSession, ClientTimeout
from pydantic import BaseModel, ConfigDict
from yarl import URL

from slipstage.errors import RegistryError
from slipstage.registry.auth import authorize
from slipstage.registry.login import Credential, find_login
from slipstage.registry.reference import Repository


class Session(BaseModel):
    """
    The connection, login and granted authorization for one registry.
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)

    http: ClientSession
    origin: URL
    credential: Credential
    scope: str
    authorization: str | None = None

    @classmethod
    @asynccontextmanager
    async def open(cls, repository: Repository, *, plain_http: bool = False) -> AsyncGenerator[Self]:
        """
        Open a session for pushing to `repository`.
        """
        credential = await find_login(repository)
        origin = repository.origin(plain_http=plain_http)
        scope = f"repository:{repository.name}:pull,push"
        # No total timeout: a disk upload takes as long as it takes
        timeout = ClientTimeout(total=None, sock_connect=30, sock_read=300)
        async with ClientSession(timeout=timeout, headers={"User-Agent": "slipstage"}) as http:
            # Every request runs inside this block
            try:
                yield cls(http=http, origin=origin, credential=credential, scope=scope)
            except ClientError as exc:
                msg = f"{origin}: {exc}"
                raise RegistryError(msg) from exc

    @asynccontextmanager
    async def request(
        self,
        method: str,
        url: URL,
        *,
        ok: set[HTTPStatus],
        headers: dict[str, str] | None = None,
        content: bytes | Path | None = None,
    ) -> AsyncGenerator[ClientResponse]:
        """
        Send a request, answering one challenge. Raises RegistryError unless the status is in `ok`.
        """
        for attempt in range(2):
            sent = (headers or {}) | self._authorization(url)
            # A sent body can't be resent, so only HEAD and GET follow redirects
            with _body(content) as data:
                async with self.http.request(
                    method, url, headers=sent, data=data, allow_redirects=method in {"HEAD", "GET"}
                ) as response:
                    if response.status == HTTPStatus.UNAUTHORIZED and not attempt:
                        await self._answer(response)
                        continue
                    await _check_status(response, ok)
                    yield response
                    return

    def _authorization(self, url: URL) -> dict[str, str]:
        """
        The granted `Authorization`, for this registry only.
        """
        return {"Authorization": self.authorization} if self.authorization and url.origin() == self.origin else {}

    async def _answer(self, response: ClientResponse) -> None:
        """
        Answer a 401's challenge.
        """
        if response.url.origin() != self.origin:
            msg = f"{response.url.origin()} asked for a login, and slipstage only sends one to {self.origin}"
            raise RegistryError(msg)
        header = response.headers.get("WWW-Authenticate", "")
        self.authorization = await authorize(self.http, self.credential, self.origin, header, self.scope)


def _body(content: bytes | Path | None) -> AbstractContextManager[bytes | IO[bytes] | None]:
    """
    `content` as a request body, closing files afterwards.
    """
    return content.open("rb") if isinstance(content, Path) else nullcontext(content)


async def _check_status(response: ClientResponse, ok: set[HTTPStatus]) -> None:
    """
    Raise RegistryError unless the status is in `ok`.
    """
    if response.status not in ok:
        # Queries may hold upload state or signed tokens
        request = f"{response.method} {response.url.with_query(None)}"
        raise RegistryError.refused(request, response.status, await response.read())


__all__ = ["Session"]
