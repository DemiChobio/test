# the base image to use.
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

# labels
LABEL org.opencontainers.image.revision="0.21.6"
LABEL org.opencontainers.image.source="https://bitbucket.csiro.au/scm/appliedgenomicsinitiative/tes.git"
LABEL org.opencontainers.image.title="tes"

# add the user
RUN groupadd -r appuser && \
    useradd -m -r -g appuser appuser --home-dir /app && \
    chmod -R go+rX /app
WORKDIR /app

# install packages and clean up afterword
RUN apt update && apt install -y git sqlite3 && apt-get clean && \
    rm -rf /var/lib/apt/lists/\* /tmp/\* /var/tmp/*

# Enable bytecode compilation
ENV UV_COMPILE_BYTECODE=1

# Copy from the cache instead of linking since it's a mounted volume
ENV UV_LINK_MODE=copy

# Install the project's dependencies using the lockfile and settings
RUN --mount=type=cache,target=/app/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-install-project --no-dev

# Then, add the rest of the project source code and install it
# Installing separately from its dependencies allows optimal layer caching
ADD . /app
RUN --mount=type=cache,target=/app/.cache/uv \
    uv sync --frozen --no-dev && \
    chown appuser uv.lock
    
RUN mkdir -p /app/user_data && chown appuser /app/user_data

# set the user
USER appuser

# run the command in development mode
CMD [ "uv", "run", "python", "./app.py" ]
