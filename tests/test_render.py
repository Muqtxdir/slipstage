# SPDX-License-Identifier: AGPL-3.0-or-later

import json
from pathlib import Path

import pytest
from pytest_regressions.file_regression import FileRegressionFixture

from slipstage.enums import Engine, Registry
from slipstage.manifest import Manifest
from slipstage.plugins.base import Copy, Mount, Run
from slipstage.stages.build.render import mount, render, write

CONTAINERFILES = Path(__file__).parent / "containerfiles"


@pytest.mark.parametrize("engine", list(Engine))
@pytest.mark.parametrize("name", ["base-only", "debian", "fedora", "archlinux"])
def test_matches_its_golden_file(name: str, engine: Engine, file_regression: FileRegressionFixture) -> None:
    """After an intended change, `pytest --force-regen` rewrites the files: review their diff."""
    manifest = Manifest.from_yaml((CONTAINERFILES / f"{name}.yaml").read_text(encoding="utf-8"))
    golden = CONTAINERFILES / f"{name}.{engine}.Containerfile"
    file_regression.check(render(manifest, engine, Registry.GHCR), fullpath=golden)


def test_mount_formats_cache_and_tmpfs_per_engine() -> None:
    assert mount(Mount(target="/cache", cache="apt"), Engine.DOCKER) == (
        "--mount=type=cache,id=apt,target=/cache,sharing=locked"
    )
    assert mount(Mount(target="/tmp"), Engine.DOCKER) == "--mount=type=tmpfs,target=/tmp"
    assert mount(Mount(target="/tmp", size="2g"), Engine.DOCKER) == "--mount=type=tmpfs,target=/tmp,size=2g"
    assert mount(Mount(target="/tmp", size="2g"), Engine.PODMAN) == "--mount=type=tmpfs,target=/tmp,tmpfs-size=2g"


def test_write_handles_run_shell_mounts_and_copy() -> None:
    run = Run(
        what="build.tools",
        argv=["echo hello", "world"],
        shell=True,
        env={"A": "1"},
        mounts=[Mount(target="/tmp")],
    )
    assert write(run, Engine.DOCKER) == (
        "# build.tools\nRUN --mount=type=tmpfs,target=/tmp \\\n"
        '    ["env", "A=1", "sh", "-euxo", "pipefail", "-c", "echo hello", "sh", "world"]'
    )
    assert write(Copy(stage="other", source="/src", target="/dst"), Engine.DOCKER) == (
        "COPY --link --from=other /src /dst"
    )


def test_run_keeps_values_as_individual_json_arguments() -> None:
    command = write(Run(what="x", argv=["echo", 'say "hi"', "$(id)", "café"]), Engine.DOCKER)
    encoded = command.removeprefix("# x\nRUN ")
    assert json.loads(encoded) == ["echo", 'say "hi"', "$(id)", "café"]
