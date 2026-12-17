# Base image for session sandboxes. The runner is not installed in it yet.
FROM node:26-bookworm-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates git ripgrep \
    && rm -rf /var/lib/apt/lists/*

RUN npm install -g opencode-ai@1.19.6

RUN useradd --create-home --uid 10001 agent \
    && mkdir /workspace \
    && chown agent /workspace

USER agent
WORKDIR /workspace
