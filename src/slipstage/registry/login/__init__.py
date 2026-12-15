# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The user's podman or docker login. slipstage never stores one.
"""

from pathlib import Path

from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

from slipstage.errors import RegistryError
from slipstage.logger import logger
from slipstage.registry.login.credential import Credential
from slipstage.registry.login.file import AuthFile
from slipstage.registry.reference import Repository


class AuthFilePaths(BaseSettings):
    """
    Where podman and docker keep auth files.
    """

    model_config = SettingsConfigDict(frozen=True)

    registry_auth_file: Path | None = None
    xdg_runtime_dir: Path | None = None
    docker_config: Path = Field(default_factory=lambda: Path.home() / ".docker")

    @property
    def files(self) -> list[Path]:
        """
        The files, in podman's order, then Docker's.
        """
        files = [self.registry_auth_file] if self.registry_auth_file else []
        if self.xdg_runtime_dir:
            files.append(self.xdg_runtime_dir / "containers" / "auth.json")
        return [*files, Path.home() / ".config" / "containers" / "auth.json", self.docker_config / "config.json"]


async def find_login(repository: Repository) -> Credential:
    """
    The login for `repository` from the first file that has one.
    """
    for path in AuthFilePaths().files:
        if not path.is_file():
            continue
        try:
            auth_file = AuthFile.model_validate_json(path.read_bytes())
        except (OSError, ValidationError) as exc:
            msg = f"can't read the logins in {path}: {exc}"
            raise RegistryError(msg) from exc
        if credential := await auth_file.lookup(repository.registry):
            logger.debug("found the login for {} through {}", repository.registry, path)
            return credential
    logger.debug("no login for {}, going anonymously", repository.registry)
    return Credential()


__all__ = ["AuthFile", "AuthFilePaths", "Credential", "find_login"]
