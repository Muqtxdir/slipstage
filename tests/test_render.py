# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The render stage: Containerfiles compared with golden files, and the helpers every RUN is written with.
"""

import json
from pathlib import Path

import pytest

from slipstage.core.render import cache, render, run
from slipstage.enums import Engine
from slipstage.manifest import Manifest

CONTAINERFILES = Path(__file__).parent / "containerfiles"


@pytest.mark.parametrize("engine", list(Engine))
@pytest.mark.parametrize("name", ["base-only"])
def test_matches_its_golden_file(name: str, engine: Engine) -> None:
    manifest = Manifest.from_yaml((CONTAINERFILES / f"{name}.yaml").read_text(encoding="utf-8"))
    golden = CONTAINERFILES / f"{name}.{engine}.Containerfile"
    assert render(manifest, engine) == golden.read_text(encoding="utf-8")


def test_run_is_exec_form_under_what_its_for() -> None:
    assert run(["apt-get", "install", "git"], what="build.apps") == '# build.apps\nRUN ["apt-get", "install", "git"]'


def test_run_sets_its_environment_with_env() -> None:
    assert run(["true"], what="x", env=["A=1", "B=2"]).endswith('RUN ["env", "A=1", "B=2", "true"]')


def test_run_puts_each_mount_on_its_own_line() -> None:
    assert run(["true"], what="x", mounts=["--mount=a", "--mount=b"]) == (
        '# x\nRUN --mount=a \\\n    --mount=b \\\n    ["true"]'
    )


@pytest.mark.parametrize("value", ["a; rm -rf /", 'say "hi"', "$(id)", "café"])
def test_run_keeps_each_value_one_argument(value: str) -> None:
    command = run(["echo", value], what="x").removeprefix("# x\nRUN ")
    assert json.loads(command) == ["echo", value]


def test_cache_mount() -> None:
    assert cache("/var/cache/apt", "slipstage-apt") == (
        "--mount=type=cache,id=slipstage-apt,target=/var/cache/apt,sharing=locked"
    )
