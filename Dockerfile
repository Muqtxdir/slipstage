# syntax=docker/dockerfile:1.29

FROM ghcr.io/muqtxdir/container-images/python:dev AS builder

WORKDIR /app

ENV UV_PROJECT_ENVIRONMENT=/opt/venv

RUN --mount=type=cache,target=/root/.cache/uv,sharing=locked \
    --mount=type=bind,source=pyproject.toml,target=/app/pyproject.toml \
    --mount=type=bind,source=uv.lock,target=/app/uv.lock \
    ["uv", "sync", "--locked", "--no-dev", "--no-install-project", "--extra", "cli"]

RUN --mount=type=cache,target=/root/.cache/uv,sharing=locked \
    --mount=type=bind,source=pyproject.toml,target=/app/pyproject.toml \
    --mount=type=bind,source=uv.lock,target=/app/uv.lock \
    --mount=type=bind,source=README.md,target=/app/README.md \
    --mount=type=bind,source=LICENSE,target=/app/LICENSE \
    --mount=type=bind,source=src,target=/app/src \
    ["uv", "sync", "--locked", "--no-dev", "--no-editable", "--extra", "cli"]

FROM builder AS dev

ENV VIRTUAL_ENV=/opt/venv
ENV PATH="/opt/venv/bin:${PATH}"
ENV SLIPSTAGE_ENGINE=docker

RUN --mount=type=cache,target=/root/.cache/uv,sharing=locked \
    --mount=type=bind,source=pyproject.toml,target=/app/pyproject.toml \
    --mount=type=bind,source=uv.lock,target=/app/uv.lock \
    --mount=type=bind,source=README.md,target=/app/README.md \
    --mount=type=bind,source=LICENSE,target=/app/LICENSE \
    --mount=type=bind,source=src,target=/app/src \
    ["uv", "sync", "--locked", "--all-groups", "--all-extras"]

USER root
CMD ["slipstage"]

FROM ghcr.io/muqtxdir/container-images/python:latest AS app

WORKDIR /app

COPY --link --from=builder --chown=0:0 /opt/venv /opt/venv

ENV VIRTUAL_ENV=/opt/venv
ENV PATH="/opt/venv/bin:${PATH}"
ENV SLIPSTAGE_ENGINE=docker

USER root

LABEL org.opencontainers.image.title="slipstage" \
      org.opencontainers.image.description="build a bootable disk image from a declarative slipstage.yaml manifest." \
      org.opencontainers.image.url="https://github.com/slipstage/slipstage" \
      org.opencontainers.image.documentation="https://slipstage.github.io/" \
      org.opencontainers.image.source="https://github.com/slipstage/slipstage" \
      org.opencontainers.image.vendor="slipstage" \
      org.opencontainers.image.authors="https://github.com/slipstage" \
      org.opencontainers.image.licenses="AGPL-3.0-or-later"

ENTRYPOINT ["tini", "--", "slipstage"]
CMD ["--help"]
