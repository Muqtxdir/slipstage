# SPDX-License-Identifier: AGPL-3.0-or-later
"""
Registry errors.
"""

from http import HTTPStatus

from pydantic import BaseModel, ValidationError

from slipstage.errors.base import SlipstageError


class _Error(BaseModel):
    """
    One error in the distribution spec's error body.
    """

    code: str = "UNKNOWN"
    message: str = ""


class _ErrorBody(BaseModel):
    """
    The distribution spec's error body.
    """

    errors: list[_Error] = []


class RegistryError(SlipstageError):
    """
    A registry refused a request, or its login couldn't be found or used.
    """

    @classmethod
    def refused(cls, what: str, status: int, body: bytes) -> "RegistryError":
        """
        `what` was answered with `status`: the body's errors if it has the spec's shape, its start otherwise.
        """
        try:
            detail = "; ".join(f"{e.code}: {e.message}" for e in _ErrorBody.model_validate_json(body).errors)
        except ValidationError:
            detail = ""
        detail = detail or body[:300].decode(errors="replace") or HTTPStatus(status).phrase
        busy = (
            status in {HTTPStatus.REQUEST_TIMEOUT, HTTPStatus.TOO_MANY_REQUESTS}
            or status >= HTTPStatus.INTERNAL_SERVER_ERROR
        )
        return (RegistryUnavailableError if busy else cls)(f"{what}: {status} {detail}")


class RegistryUnavailableError(RegistryError):
    """
    A registry is busy or failing for now, so trying again may work.
    """
