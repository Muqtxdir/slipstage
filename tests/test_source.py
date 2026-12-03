# SPDX-License-Identifier: AGPL-3.0-or-later

import pytest
from pydantic import ValidationError

from slipstage.distros import DISTROS
from slipstage.enums import Distro, Registry, Release
from slipstage.manifest.source import Source

IMAGES = [(distro.name, release) for distro in DISTROS.values() for release in sorted(distro.releases)]


@pytest.mark.parametrize(("distro", "release"), IMAGES, ids=str)
def test_every_base_with_an_image_is_a_valid_source(distro: Distro, release: Release) -> None:
    source = Source.model_validate({"distro": str(distro), "release": str(release)})
    assert source.base is DISTROS[distro]
    assert str(source) == f"{distro}:{release}"


def test_a_release_without_an_image_is_not_found() -> None:
    with pytest.raises(ValidationError) as info:
        Source.model_validate({"distro": "fedora", "release": "lts"})
    [error] = info.value.errors()
    assert error["type"] == "Not-Found"
    assert error["msg"] == "fedora:lts not found; fedora has latest, devel"


@pytest.mark.parametrize(
    ("source", "field"),
    [
        pytest.param({"distro": "arch", "release": "lts"}, "distro", id="unknown distro"),
        pytest.param({"distro": "debian", "release": "sid"}, "release", id="codename"),
        pytest.param({"distro": "debian"}, "release", id="no release"),
    ],
)
def test_rejects(source: dict[str, str], field: str) -> None:
    with pytest.raises(ValidationError) as info:
        Source.model_validate(source)
    assert [error["loc"] for error in info.value.errors()] == [(field,)]


def test_reference_is_the_image_to_pull() -> None:
    source = Source(distro=Distro.DEBIAN, release=Release.LTS)
    assert source.reference() == "ghcr.io/slipspace-infra/system-images/debian:lts"
    assert source.reference(Registry.QUAY) == "quay.io/slipspace-infra/system-images/debian:lts"
