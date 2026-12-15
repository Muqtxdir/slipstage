# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Auth files: a containers auth.json or a Docker config.json.
"""

import base64
import binascii
from typing import Annotated, Any

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, field_validator

from slipstage.logger import logger
from slipstage.registry.constants import DOCKER_HUB, DOCKER_HUB_LOGIN
from slipstage.registry.login.credential import Credential
from slipstage.registry.login.helper import ask_helper


def _stored(entry: Any) -> Any:
    """
    An `auths` entry, with `auth` decoded.
    """
    if not (isinstance(entry, dict) and (auth := entry.get("auth"))):
        return entry
    try:
        username, _, password = base64.b64decode(auth, validate=True).decode().partition(":")
    except (binascii.Error, UnicodeDecodeError) as exc:
        msg = "auth isn't base64 of username:password"
        raise ValueError(msg) from exc
    return {"username": username or None, "password": password or None}


def _host(server: str) -> str:
    """
    A stored server key as its registry.
    """
    if server == DOCKER_HUB_LOGIN:
        return DOCKER_HUB
    return server.removeprefix("https://").removeprefix("http://").split("/")[0].lower()


class AuthFile(BaseModel):
    """
    A containers auth.json or Docker config.json.
    """

    # The input holds passwords
    model_config = ConfigDict(hide_input_in_errors=True)

    auths: dict[str, Annotated[Credential, BeforeValidator(_stored)]] = {}
    cred_helpers: dict[str, str] = Field(default={}, alias="credHelpers")
    creds_store: str | None = Field(default=None, alias="credsStore")

    @field_validator("auths", mode="before")
    @classmethod
    def _by_host(cls, auths: Any) -> Any:
        """
        Key entries by registry.
        """
        return {_host(server): entry for server, entry in auths.items()} if isinstance(auths, dict) else auths

    @property
    def registries(self) -> list[str]:
        """
        The registries this file knows a login or a helper for.
        """
        return [*self.auths, *self.cred_helpers]

    async def lookup(self, registry: str) -> Credential | None:
        """
        This file's login for `registry`: helper, entry, then default helper.
        """
        if helper := self.cred_helpers.get(registry):
            return await ask_helper(helper, registry)
        if (credential := self.auths.get(registry)) and not credential.empty:
            logger.debug("using the stored login for {}", registry)
            return credential
        if self.creds_store:
            return await ask_helper(self.creds_store, registry)
        return None


__all__ = ["AuthFile"]
