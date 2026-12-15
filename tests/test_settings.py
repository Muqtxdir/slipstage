# SPDX-License-Identifier: AGPL-3.0-or-later

from pathlib import Path

import pytest
from pydantic import ValidationError

from slipstage.enums import Engine, Registry
from slipstage.settings import Paths, Settings


def test_settings_read_environment_and_keep_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SLIPSTAGE_ENGINE", "docker")
    monkeypatch.setenv("SLIPSTAGE_NO_CACHE", "true")
    settings = Settings()
    assert settings.engine is Engine.DOCKER
    assert settings.no_cache
    assert settings.registry is Registry.GHCR
    with pytest.raises(ValidationError, match="frozen"):
        settings.debug = True  # type: ignore[misc]


def test_settings_validates_engine_endpoint_scheme() -> None:
    with pytest.raises(ValidationError, match="String should match pattern"):
        Settings(engine_url="unsupported://socket")


def test_paths_order_auth_files_and_choose_log_directory(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr("slipstage.settings.paths.user_log_path", lambda *_args, **_kwargs: tmp_path / "logs")
    for variable in ("REGISTRY_AUTH_FILE", "XDG_RUNTIME_DIR", "DOCKER_CONFIG"):
        monkeypatch.delenv(variable, raising=False)
    paths = Paths(
        registry_auth_file=tmp_path / "explicit.json",
        xdg_runtime_dir=tmp_path / "runtime",
        docker_config=tmp_path / "docker",
    )
    assert paths.auth_files == [
        tmp_path / "explicit.json",
        tmp_path / "runtime" / "containers" / "auth.json",
        Path.home() / ".config" / "containers" / "auth.json",
        tmp_path / "docker" / "config.json",
    ]
    assert paths.log_dir == tmp_path / "logs"
    assert Paths().auth_files[:2] == [
        Path.home() / ".config" / "containers" / "auth.json",
        Path.home() / ".docker" / "config.json",
    ]
