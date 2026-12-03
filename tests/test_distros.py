# SPDX-License-Identifier: AGPL-3.0-or-later

import pytest
from pydantic import ValidationError

from slipstage.distros import ARCHLINUX, DEBIAN, DISTROS, FEDORA, UBUNTU, BaseDistro
from slipstage.enums import Arch, Distro, PackageManager, Registry, Release

ALL_RELEASES = {Release.LTS, Release.LATEST, Release.DEVEL}
ALL_ARCHES = {Arch.AMD64, Arch.ARM64}


@pytest.mark.parametrize(
    ("distro", "releases", "platforms", "package_manager", "snapd"),
    [
        (DEBIAN, ALL_RELEASES, ALL_ARCHES, PackageManager.APT, True),
        (UBUNTU, ALL_RELEASES, ALL_ARCHES, PackageManager.APT, True),
        (FEDORA, {Release.LATEST, Release.DEVEL}, ALL_ARCHES, PackageManager.DNF, True),
        (ARCHLINUX, ALL_RELEASES, {Arch.AMD64}, PackageManager.PACMAN, False),
    ],
    ids=lambda value: str(value.name) if isinstance(value, BaseDistro) else "",
)
def test_what_system_images_publishes(
    distro: BaseDistro,
    releases: set[Release],
    platforms: set[Arch],
    package_manager: PackageManager,
    snapd: bool,
) -> None:
    assert distro.releases == releases
    assert distro.platforms == platforms
    assert distro.package_manager is package_manager
    assert distro.snapd is snapd
    assert distro.flatpak


def test_every_distro_is_in_distros_by_its_name() -> None:
    assert set(DISTROS) == set(Distro)
    for name, distro in DISTROS.items():
        assert distro.name is name


def test_defaults_are_the_common_case() -> None:
    distro = BaseDistro(name=Distro.DEBIAN, package_manager=PackageManager.APT)
    assert distro.releases == ALL_RELEASES
    assert distro.platforms == ALL_ARCHES
    assert distro.primary_registry is Registry.GHCR
    assert distro.secondary_registry is Registry.QUAY
    assert not distro.snapd
    assert not distro.flatpak


def test_image_comes_from_the_primary_registry_unless_told() -> None:
    assert FEDORA.image(Release.LATEST) == "ghcr.io/slipspace-infra/system-images/fedora:latest"
    assert FEDORA.image(Release.LATEST, Registry.QUAY) == "quay.io/slipspace-infra/system-images/fedora:latest"


def test_a_distro_publishes_at_least_one_release() -> None:
    with pytest.raises(ValidationError, match="at least 1 item"):
        BaseDistro(name=Distro.DEBIAN, package_manager=PackageManager.APT, releases=frozenset())


def test_a_distro_needs_its_package_manager() -> None:
    with pytest.raises(ValidationError, match="package_manager"):
        BaseDistro.model_validate({"name": "debian"})


def test_distros_are_frozen() -> None:
    with pytest.raises(ValidationError, match="frozen"):
        DEBIAN.snapd = False  # type: ignore[misc]
