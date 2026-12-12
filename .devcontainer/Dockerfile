FROM mcr.microsoft.com/devcontainers/python:3.12-bookworm

# Install Node.js and npm using the Dev Container feature.
# The feature is configured in devcontainer.json.

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*
