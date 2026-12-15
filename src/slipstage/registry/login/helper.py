# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Docker credential helpers, `docker-credential-<name>`.
"""

import asyncio

from pydantic import BaseModel, Field, SecretStr, ValidationError

from slipstage.errors import RegistryError
from slipstage.logger import logger
from slipstage.registry.constants import DOCKER_HUB, DOCKER_HUB_LOGIN
from slipstage.registry.login.credential import Credential


class _HelperOutput(BaseModel):
    """
    A credential helper's answer.
    """

    username: str = Field(alias="Username")
    secret: SecretStr = Field(alias="Secret")


async def ask_helper(name: str, registry: str) -> Credential:
    """
    The login `docker-credential-<name>` holds for `registry`.
    """
    program = f"docker-credential-{name}"
    server = DOCKER_HUB_LOGIN if registry == DOCKER_HUB else registry
    logger.debug("asking {} for the login for {}", program, server)
    try:
        process = await asyncio.create_subprocess_exec(
            program,
            "get",
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
    except FileNotFoundError as exc:
        msg = f"the login for {server} is kept by {program}, which isn't on PATH"
        raise RegistryError(msg) from exc
    out, err = await process.communicate(server.encode())
    if process.returncode:
        if b"credentials not found" in out + err:
            return Credential()
        msg = f"{program} failed: {(out + err).decode(errors='replace').strip()}"
        raise RegistryError(msg)
    try:
        output = _HelperOutput.model_validate_json(out)
    except ValidationError as exc:
        msg = f"{program} printed something other than a login"
        raise RegistryError(msg) from exc
    return Credential(username=output.username, password=output.secret)


__all__ = ["ask_helper"]
