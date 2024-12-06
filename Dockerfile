# the base image to use.
FROM python:3.12-bookworm

# labels
LABEL org.opencontainers.image.revision="0.14.0"
LABEL org.opencontainers.image.source="https://bitbucket.csiro.au/scm/appliedgenomicsinitiative/tes.git"
LABEL org.opencontainers.image.title="tes"

# add the user
RUN groupadd -r appuser && \
    useradd -m -r -g appuser appuser --home-dir /app && \
    chmod -R go+rX /app
WORKDIR /app
COPY requirements.txt /app

# # install python software
RUN pip install --upgrade pip
# RUN pip install --no-cache-dir -r requirements.txt
RUN pip install uv

# install sqlite3
RUN apt update && apt install -y sqlite3

# copy the app files
COPY . /app
RUN chown -R appuser:appuser /app
RUN [ ! -d /app/user_data ] && ( mkdir /app/user_data && \
    chown -R appuser:appuser /app/user_data ) || echo user data directory exists

# set the user
USER appuser

# set up the python environment
RUN uv sync --frozen

# run the command in development mode
CMD [ "uv", "run", "python", "./app.py" ]
