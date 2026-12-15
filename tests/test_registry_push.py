# SPDX-License-Identifier: AGPL-3.0-or-later
"""Pushing to a registry, against a fake one."""

import base64
import hashlib
import json
from dataclasses import dataclass, field
from http import HTTPStatus
from pathlib import Path

import pytest
import pytest_asyncio
from aiohttp import web
from conftest import MakeManifest
from pytest_aiohttp import AiohttpServer
from yarl import URL

from slipstage.errors import PushError, RegistryError
from slipstage.registry import Repository, retry
from slipstage.stages import push
from slipstage.stages.export import Slip

LOGIN = "Basic " + base64.b64encode(b"alice:secret").decode()


@dataclass
class FakeRegistry:
    """A registry that wants a login and keeps what is pushed. Uploads go to `storage`, if it's set."""

    blobs: dict[str, bytes] = field(default_factory=dict)
    manifests: dict[str, bytes] = field(default_factory=dict)
    requests: list[str] = field(default_factory=list)
    storage: URL | None = None
    storage_logins: list[str | None] = field(default_factory=list)
    failures: int = 0
    digest: str | None = None

    async def handle(self, request: web.Request) -> web.Response:
        self.requests.append(f"{request.method} {request.path}")
        if request.headers.get("Authorization") != LOGIN:
            return web.Response(status=HTTPStatus.UNAUTHORIZED, headers={"WWW-Authenticate": 'Basic realm="x"'})
        if self.failures:
            self.failures -= 1
            return web.Response(status=HTTPStatus.SERVICE_UNAVAILABLE)
        match request.method, request.path.rsplit("/", 2)[1:]:
            case "HEAD", [_, digest]:
                return web.Response(status=HTTPStatus.OK if digest in self.blobs else HTTPStatus.NOT_FOUND)
            case "POST", _:
                upload = str(self.storage / "upload") if self.storage else "/upload"
                return web.Response(status=HTTPStatus.ACCEPTED, headers={"Location": upload})
            case "PUT", ["manifests", tag]:
                self.manifests[tag] = await request.read()
                return self.stored(self.manifests[tag])
            case _:
                return await self.upload(request)

    async def upload(self, request: web.Request) -> web.Response:
        self.storage_logins.append(request.headers.get("Authorization"))
        data = await request.read()
        self.blobs[request.query["digest"]] = data
        return self.stored(data)

    def stored(self, data: bytes) -> web.Response:
        digest = self.digest or f"sha256:{hashlib.sha256(data).hexdigest()}"
        return web.Response(status=HTTPStatus.CREATED, headers={"Docker-Content-Digest": digest})


@pytest_asyncio.fixture
async def registry(aiohttp_server: AiohttpServer, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeRegistry:
    """A fake registry that is ghcr.io to slipstage, with a login for it."""
    fake = FakeRegistry()
    app = web.Application()
    app.router.add_route("*", "/{path:.*}", fake.handle)
    server = await aiohttp_server(app)
    monkeypatch.setattr(Repository, "origin", lambda _: server.make_url("").origin())
    auth = tmp_path / "auth.json"
    auth.write_text(json.dumps({"auths": {"ghcr.io": {"auth": LOGIN.removeprefix("Basic ")}}}))
    monkeypatch.setenv("REGISTRY_AUTH_FILE", str(auth))
    monkeypatch.setattr(retry, "RETRY_DELAYS", (0, 0))
    return fake


@pytest.fixture
def slip(tmp_path: Path) -> Slip:
    path = tmp_path / "my-os.slip"
    path.write_bytes(b"compressed disk")
    return Slip.model_validate({"path": path, "digest": sha256(path.read_bytes()), "size": path.stat().st_size})


def sha256(data: bytes) -> str:
    return f"sha256:{hashlib.sha256(data).hexdigest()}"


TARGET = push.target("ghcr.io/owner/my-os", ["1.0", "latest"])


async def test_pushes_the_disk_and_tags_it_last(
    registry: FakeRegistry, slip: Slip, make_manifest: MakeManifest
) -> None:
    pushed = await push.run(make_manifest(version="1.0", license="MIT"), slip, TARGET)
    assert registry.blobs == {sha256(b"{}"): b"{}", slip.digest: b"compressed disk"}
    assert registry.manifests["1.0"] == registry.manifests["latest"]
    assert pushed.digest == sha256(registry.manifests["latest"])
    assert registry.requests[-2:] == [f"PUT /v2/owner/my-os/manifests/{tag}" for tag in ("1.0", "latest")]
    manifest = json.loads(registry.manifests["latest"])
    assert manifest["artifactType"] == "application/vnd.slipstage"
    assert manifest["layers"][0]["annotations"] == {"org.opencontainers.image.title": "my-os.slip"}
    assert manifest["annotations"] == {
        "org.opencontainers.image.title": "My OS",
        "org.opencontainers.image.description": "test",
        "org.opencontainers.image.version": "1.0",
        "org.opencontainers.image.licenses": "MIT",
    }


async def test_skips_blobs_the_registry_has(registry: FakeRegistry, slip: Slip, make_manifest: MakeManifest) -> None:
    registry.blobs = {sha256(b"{}"): b"{}", slip.digest: b"compressed disk"}
    await push.run(make_manifest(), slip, TARGET)
    assert not [call for call in registry.requests if call.startswith("POST")]


async def test_keeps_the_login_from_other_hosts(
    registry: FakeRegistry, slip: Slip, make_manifest: MakeManifest, aiohttp_server: AiohttpServer
) -> None:
    storage = web.Application()
    storage.router.add_put("/upload", registry.upload)
    registry.storage = (await aiohttp_server(storage)).make_url("")
    await push.run(make_manifest(), slip, TARGET)
    assert registry.storage_logins == [None, None]


async def test_does_not_log_in_to_other_hosts(
    registry: FakeRegistry, slip: Slip, make_manifest: MakeManifest, aiohttp_server: AiohttpServer
) -> None:
    async def challenge(_: web.Request) -> web.Response:
        return web.Response(status=HTTPStatus.UNAUTHORIZED, headers={"WWW-Authenticate": "Basic"})

    storage = web.Application()
    storage.router.add_put("/upload", challenge)
    registry.storage = (await aiohttp_server(storage)).make_url("")
    with pytest.raises(RegistryError, match="slipstage only sends one to"):
        await push.run(make_manifest(), slip, TARGET)


async def test_tries_again_when_the_registry_is_busy(
    registry: FakeRegistry, slip: Slip, make_manifest: MakeManifest
) -> None:
    registry.failures = 2
    assert await push.run(make_manifest(), slip, TARGET)


async def test_gives_up_on_a_registry_that_stays_busy(
    registry: FakeRegistry, slip: Slip, make_manifest: MakeManifest
) -> None:
    registry.failures = 3
    with pytest.raises(RegistryError, match="503 Service Unavailable"):
        await push.run(make_manifest(), slip, TARGET)


async def test_refuses_a_blob_stored_under_another_digest(
    registry: FakeRegistry, slip: Slip, make_manifest: MakeManifest
) -> None:
    registry.digest = "sha256:other"
    with pytest.raises(RegistryError, match="stored sha256:other"):
        await push.run(make_manifest(), slip, TARGET)


async def test_reports_a_registry_that_is_down(
    slip: Slip, make_manifest: MakeManifest, monkeypatch: pytest.MonkeyPatch, unused_tcp_port: int
) -> None:
    monkeypatch.setattr(retry, "RETRY_DELAYS", ())
    monkeypatch.setattr(Repository, "origin", lambda _: URL(f"http://127.0.0.1:{unused_tcp_port}"))
    with pytest.raises(RegistryError, match=r"127\.0\.0\.1"):
        await push.run(make_manifest(), slip, TARGET)


@pytest.mark.usefixtures("registry")
async def test_reports_a_disk_that_is_gone(slip: Slip, make_manifest: MakeManifest) -> None:
    slip.path.unlink()
    with pytest.raises(PushError, match="No such file"):
        await push.run(make_manifest(), slip, TARGET)
