# SPDX-License-Identifier: AGPL-3.0-or-later

from enum import StrEnum

import pytest

from slipstage.enums import Arch, Distro, Engine, PackageManager, Registry, Release


@pytest.mark.parametrize(
    ("enum", "values"),
    [
        (Arch, ["amd64", "arm64"]),
        (Distro, ["debian", "ubuntu", "fedora", "archlinux"]),
        (Engine, ["docker", "podman"]),
        (PackageManager, ["apt", "dnf", "pacman"]),
        (Registry, ["ghcr.io", "quay.io"]),
        (Release, ["lts", "latest", "devel"]),
    ],
    ids=lambda value: value.__name__ if isinstance(value, type) else "",
)
def test_values(enum: type[StrEnum], values: list[str]) -> None:
    assert list(enum) == values


def test_a_value_reads_back_as_its_member() -> None:
    assert Distro("fedora") is Distro.FEDORA
    with pytest.raises(ValueError, match="'arch' is not a valid Distro"):
        Distro("arch")


@pytest.mark.parametrize(
    ("arch", "systemd", "platform"),
    [(Arch.AMD64, "x86-64", "linux/amd64"), (Arch.ARM64, "arm64", "linux/arm64")],
)
def test_arch_names(arch: Arch, systemd: str, platform: str) -> None:
    assert arch.systemd == systemd
    assert arch.platform == platform


@pytest.mark.parametrize(
    ("registry", "image"),
    [
        (Registry.GHCR, "ghcr.io/slipspace-infra/system-images/debian:lts"),
        (Registry.QUAY, "quay.io/slipspace-infra/system-images/debian:lts"),
    ],
)
def test_registry_image(registry: Registry, image: str) -> None:
    assert registry.image("debian:lts") == image


@pytest.mark.parametrize(("engine", "option"), [(Engine.DOCKER, "size"), (Engine.PODMAN, "tmpfs-size")])
def test_engine_tmpfs_size(engine: Engine, option: str) -> None:
    assert engine.tmpfs_size == option
