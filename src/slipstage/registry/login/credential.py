# SPDX-License-Identifier: AGPL-3.0-or-later
"""
A registry login.
"""

from aiohttp import encode_basic_auth
from pydantic import BaseModel, ConfigDict, SecretStr


class Credential(BaseModel):
    """
    A registry login, empty when anonymous.
    """

    model_config = ConfigDict(frozen=True)

    username: str | None = None
    password: SecretStr | None = None

    @property
    def empty(self) -> bool:
        """
        Whether there's no login.
        """
        return not (self.username or self.password)

    def basic(self) -> str | None:
        """
        The login as a Basic `Authorization`, if complete.
        """
        if self.username and self.password:
            return encode_basic_auth(self.username, self.password.get_secret_value())
        return None


__all__ = ["Credential"]
