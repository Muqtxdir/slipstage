# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Answering a registry's Basic or Bearer challenge.
"""

from http import HTTPStatus

from aiohttp import BasicAuth, ClientSession
from pydantic import BaseModel, SecretStr, ValidationError
from yarl import URL

from slipstage.errors import RegistryError
from slipstage.logger import logger
from slipstage.registry.constants import CHALLENGE_PARAM
from slipstage.registry.login import Credential


class _TokenResponse(BaseModel):
    """
    A token service's answer.
    """

    token: SecretStr | None = None
    access_token: SecretStr | None = None


def parse_challenge(header: str) -> tuple[str, dict[str, str]]:
    """
    A `WWW-Authenticate` header's scheme and parameters.
    """
    scheme, _, rest = header.strip().partition(" ")
    return scheme.lower(), {name.lower(): value for name, value in CHALLENGE_PARAM.findall(rest)}


def check_realm(realm: URL, origin: URL) -> None:
    """
    Refuse a token realm that isn't https, unless the registry is plain http.
    """
    match realm.scheme, origin.scheme:
        case ("https", _) | ("http", "http") if realm.host:
            pass
        case ("http", _) if realm.host:
            msg = f"the token realm {realm} isn't https"
            raise RegistryError(msg)
        case _:
            msg = f"the token realm {realm} isn't a URL"
            raise RegistryError(msg)


async def fetch_token(
    session: ClientSession, realm: URL, service: str | None, scopes: list[str], credential: Credential
) -> SecretStr:
    """
    A token for `scopes`, fetched with the login as Basic auth.
    """
    logger.debug("fetching a token from {} for {}", realm, " ".join(scopes))
    query: dict[str, str | list[str]] = {"scope": scopes} | ({"service": service} if service else {})
    # Keep the login on the checked realm
    async with session.get(realm, params=query, auth=credential.basic(), allow_redirects=False) as response:
        body = await response.read()
    if response.status != HTTPStatus.OK:
        service_at = f"the token service at {realm}"
        raise RegistryError.refused(service_at, response.status, body)
    try:
        answer = _TokenResponse.model_validate_json(body)
    except ValidationError as exc:
        msg = f"the token service at {realm} answered something other than a token"
        raise RegistryError(msg) from exc
    match answer:
        case _TokenResponse(access_token=SecretStr() as token) | _TokenResponse(token=SecretStr() as token):
            return token
        case _:
            msg = f"the token service at {realm} answered without a token"
            raise RegistryError(msg)


async def authorize(session: ClientSession, credential: Credential, origin: URL, header: str, scope: str) -> str:
    """
    The `Authorization` answering `header`'s challenge.
    """
    match parse_challenge(header), credential:
        case ("basic", _), Credential(username=str() as username, password=SecretStr() as password):
            return BasicAuth(username, password.get_secret_value()).encode()
        case ("basic", _), _:
            msg = f"{origin} wants a username and password, and no login was found: log in with podman or docker"
            raise RegistryError(msg)
        case ("bearer", {"realm": realm, **params}), _:
            check_realm(URL(realm), origin)
            scopes = sorted({scope, *params.get("scope", "").split()})
            token = await fetch_token(session, URL(realm), params.get("service"), scopes, credential)
            return f"Bearer {token.get_secret_value()}"
        case _:
            msg = f"{origin} asks for {header!r}, which isn't Basic or a Bearer with a realm"
            raise RegistryError(msg)


__all__ = ["authorize", "check_realm", "fetch_token", "parse_challenge"]
