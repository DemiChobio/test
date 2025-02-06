# the base image to use.
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

# labels
LABEL org.opencontainers.image.source="https://bitbucket.csiro.au/scm/appliedgenomicsinitiative/tes.git"
LABEL org.opencontainers.image.title="tes"

# add the user
RUN groupadd -g 1000 appuser && \
    useradd -m -g appuser -u 1000 appuser --home-dir /app && \
    chmod -R go+rX /app
WORKDIR /app

# install packages and clean up afterword
RUN apt update && apt install -y git sqlite3 && apt-get clean && \
    rm -rf /var/lib/apt/lists/\* /tmp/\* /var/tmp/*

# Enable bytecode compilation
ENV UV_COMPILE_BYTECODE=1

# Copy from the cache instead of linking since it's a mounted volume
ENV UV_LINK_MODE=copy

# Install dependencies
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-install-project

# Copy the project into the image
ADD . /app

# Sync the project
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen

RUN mkdir -p /app/user_data
RUN chown appuser /tmp/uv*.lock

# set the user
USER appuser

# run the command in development mode
CMD [ "uv", "run", "python", "./app.py" ]

# label that will change a lot
LABEL org.opencontainers.image.revision="0.25.2"
