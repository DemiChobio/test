# the base image to use.
FROM python:3.12-bookworm

# labels
LABEL org.opencontainers.image.revision="0.17.10"
LABEL org.opencontainers.image.source="https://bitbucket.csiro.au/scm/appliedgenomicsinitiative/tes.git"
LABEL org.opencontainers.image.title="tes"

# add the user
RUN groupadd -r appuser && \
    useradd -m -r -g appuser appuser --home-dir /app && \
    chmod -R go+rX /app
WORKDIR /app

# install python software
RUN pip install --upgrade pip && pip install uv

# install sqlite3 and clean up afterword
RUN apt update && apt install -y sqlite3 && apt-get clean && \
    rm -rf /var/lib/apt/lists/\* /tmp/\* /var/tmp/*

# copy the app files
COPY . /app
RUN chown -R appuser:appuser /app

# make the user data directory if necessary
RUN [ ! -d /app/user_data ] && ( mkdir /app/user_data && \
    chown -R appuser:appuser /app/user_data ) || echo user data directory exists

# set the user
USER appuser

# set up the python environment
RUN uv sync --frozen

# run the command in development mode
CMD [ "uv", "run", "python", "./app.py" ]
