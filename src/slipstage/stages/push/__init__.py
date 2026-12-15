# SPDX-License-Identifier: AGPL-3.0-or-later
"""
The push stage: uploads the exported disk to a registry as an OCI artifact and tags it. Needs no engine.
"""

from collections.abc import Sequence

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from slipstage.errors import PushError
from slipstage.logger import logger
from slipstage.manifest import Manifest
from slipstage.registry import EMPTY_CONFIG, EMPTY_CONFIG_DATA, Client, Descriptor, Digest, Repository, Tag
from slipstage.registry import Manifest as ArtifactManifest
from slipstage.stages.export import Exported
from slipstage.stages.export.constants import MEDIA_TYPE
from slipstage.stages.push.constants import ARTIFACT_TYPE, OCI


class Target(BaseModel):
    """
    Where to push, and the tags to push under.
    """

    model_config = ConfigDict(frozen=True)

    repository: Repository
    tags: list[Tag] = Field(min_length=1)
    plain_http: bool = Field(default=False, description="for local registries without TLS")


class Pushed(BaseModel):
    """
    The pushed artifact.
    """

    model_config = ConfigDict(frozen=True)

    repository: Repository
    tags: list[Tag]
    digest: Digest = Field(description="of the artifact's manifest, to pull exactly this disk")


def target(repository: str, tags: Sequence[str], *, plain_http: bool = False) -> Target:
    """
    Check where to push, before anything slow. Raises PushError if the repository or a tag is invalid.
    """
    try:
        return Target.model_validate({"repository": repository, "tags": tags, "plain_http": plain_http})
    except ValidationError as exc:
        msg = "; ".join(f"{error['input']!r}: {error['msg']}" for error in exc.errors())
        raise PushError(msg) from exc


async def run(manifest: Manifest, exported: Exported, target: Target) -> Pushed:
    """
    Push `exported` to `target`. Raises RegistryError if the registry refuses, or PushError if the file can't be read.
    """
    layer = Descriptor(
        media_type=MEDIA_TYPE,
        digest=exported.digest,
        size=exported.size,
        annotations={f"{OCI}.title": exported.path.name},
    )
    artifact = ArtifactManifest(artifact_type=ARTIFACT_TYPE, layers=[layer], annotations=_annotations(manifest))
    logger.info("pushing {} ({}) to {}", exported.path, exported.size.human_readable(), target.repository)
    try:
        async with Client.open(target.repository, plain_http=target.plain_http) as client:
            await client.push_blob(EMPTY_CONFIG, EMPTY_CONFIG_DATA)
            await client.push_blob(layer, exported.path)
            # Tags come last, so none ever names a disk that isn't there
            for tag in target.tags:
                pushed = await client.push_manifest(artifact, tag)
                logger.info("pushed {}:{}", target.repository, tag)
    except OSError as exc:
        raise PushError(str(exc)) from exc
    logger.debug("digest: {}", pushed.digest)
    return Pushed(repository=target.repository, tags=target.tags, digest=pushed.digest)


def _annotations(manifest: Manifest) -> dict[str, str]:
    """
    The system's description. Has no time of push, so the same disk always has the same digest.
    """
    links = manifest.links
    annotations = {
        "title": manifest.name,
        "description": manifest.description,
        "version": manifest.version,
        "licenses": manifest.license,
        "url": str(links.website[0]) if links.website else None,
        "source": str(links.source_code[0]) if links.source_code else None,
        "authors": ", ".join(map(str, links.contact)),
    }
    return {f"{OCI}.{name}": value for name, value in annotations.items() if value}


__all__ = ["Pushed", "Target", "run", "target"]
