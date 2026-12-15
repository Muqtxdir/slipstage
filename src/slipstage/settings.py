# SPDX-License-Identifier: AGPL-3.0-or-later
"""
slipstage settings, read from `SLIPSTAGE_*` environment variables. Front-end flags override them.
"""

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from slipstage.enums import Engine, Registry


class Settings(BaseSettings):
    """
    User settings.
    """

    model_config = SettingsConfigDict(env_prefix="SLIPSTAGE_", frozen=True)

    debug: bool = Field(default=False, description="DEBUG logs on the console")
    engine: Engine = Field(default=Engine.PODMAN, description="the container engine to build with")
    # A pattern, not AnyUrl: AnyUrl rewrites npipe:////./pipe/<name> and loses the pipe
    engine_url: str | None = Field(
        default=None,
        pattern=r"^(unix|npipe|tcp|http|https|ssh)://",
        description="the engine's endpoint, if not the default one",
    )
    registry: Registry = Field(default=Registry.GHCR, description="where bases and tools come from")
    no_cache: bool = Field(default=False, description="run every step again, ignoring what earlier builds kept")
    output: Path = Field(
        default=Path(), description="where the disk image is written, the current directory by default"
    )


__all__ = ["Settings"]
