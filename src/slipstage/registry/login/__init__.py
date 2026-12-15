# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The user's podman or docker login. slipstage never stores one.
"""

from collections.abc import Iterator
from pathlib import Path

from pydantic import ValidationError

from slipstage.errors import RegistryError
from slipstage.logger import logger
from slipstage.registry.login.credential import Credential
from slipstage.registry.login.file import AuthFile
from slipstage.settings import Paths


async def find_login(registry: str) -> Credential:
    """
    The login for `registry` from the first file that has one.
    """
    for path, auth_file in _auth_files():
        if credential := await auth_file.lookup(registry):
            logger.debug("found the login for {} through {}", registry, path)
            return credential
    logger.debug("no login for {}, going anonymously", registry)
    return Credential()


def registries() -> list[str]:
    """
    Every registry the files know, sorted.
    """
    return sorted({registry for _, auth_file in _auth_files() for registry in auth_file.registries})


def _auth_files() -> Iterator[tuple[Path, AuthFile]]:
    """
    The auth files that exist, in order.
    """
    for path in Paths().auth_files:
        if not path.is_file():
            continue
        try:
            yield path, AuthFile.model_validate_json(path.read_bytes())
        except (OSError, ValidationError) as exc:
            msg = f"can't read the logins in {path}: {exc}"
            raise RegistryError(msg) from exc


__all__ = ["AuthFile", "Credential", "find_login", "registries"]
