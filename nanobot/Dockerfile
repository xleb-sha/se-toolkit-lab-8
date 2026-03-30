# Multi-stage build for nanobot gateway service
# Pattern: https://docs.astral.sh/uv/guides/integration/docker/

# ---
# Stage 1: Build the application
# ---

ARG REGISTRY_PREFIX_DOCKER_HUB
FROM ${REGISTRY_PREFIX_DOCKER_HUB}astral/uv:python3.14-bookworm-slim AS builder
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

# Omit development dependencies
ENV UV_NO_DEV=1

# Disable Python downloads, use system interpreter
ENV UV_PYTHON_DOWNLOADS=0

WORKDIR /app

# Copy mcp first (for lms-mcp source) - from workspace context
COPY --from=workspace mcp ./mcp

# Copy nanobot project files - from nanobot context
COPY . ./nanobot

# Copy nanobot-websocket-channel for the webchat plugin
COPY --from=workspace nanobot-websocket-channel ./nanobot-websocket-channel

# Fix pyproject.toml sources for Docker (workspace -> path)
RUN sed -i 's|nanobot-webchat = { workspace = true, editable = true }|nanobot-webchat = { path = "../nanobot-websocket-channel", editable = true }|' /app/nanobot/pyproject.toml

# Sync dependencies and install mcp and webchat from workspace
RUN --mount=type=cache,target=/root/.cache/uv \
    cd /app/nanobot && uv sync --no-install-workspace && \
    uv pip install -e /app/mcp

# ---
# Stage 2: Final runtime image
# ---

ARG REGISTRY_PREFIX_DOCKER_HUB
FROM ${REGISTRY_PREFIX_DOCKER_HUB}python:3.14.2-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV LANG=C.UTF-8

# Setup non-root user
RUN groupadd --system --gid 999 nonroot \
    && useradd --system --gid 999 --uid 999 --create-home nonroot

# Copy application from builder
COPY --from=builder --chown=nonroot:nonroot /app /app

# Place executables in the environment at the front of the path
ENV PATH="/app/nanobot/.venv/bin:$PATH"

# Use non-root user
USER nonroot

WORKDIR /app/nanobot

# Run the entrypoint which resolves config and launches gateway
CMD ["python", "/app/nanobot/entrypoint.py"]
