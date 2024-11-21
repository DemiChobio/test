# the base image to use.
FROM python:3.12-bookworm

# labels
LABEL org.opencontainers.image.revision="0.11.0"
LABEL org.opencontainers.image.source="https://bitbucket.csiro.au/scm/appliedgenomicsinitiative/tes.git"
LABEL org.opencontainers.image.title="tes"

# add the user
RUN groupadd -r appuser && \
    useradd -m -r -g appuser appuser --home-dir /app && \
    chmod -R go+rX /app
WORKDIR /app
COPY requirements.txt /app

# install python software
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# set up chrome driver to be used with testing
RUN wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb && \
    apt update && \
    apt install -y ./google-chrome-stable_current_amd64.deb 
RUN wget https://storage.googleapis.com/chrome-for-testing-public/131.0.6778.69/linux64/chromedriver-linux64.zip && \
    unzip chromedriver-linux64.zip && \
    mv chromedriver-linux64/chromedriver /usr/local/bin/

# copy the app files
COPY . /app
RUN chown -R appuser:appuser /app

# set the user
USER appuser

# run the command in development mode
CMD [ "python", "./app.py" ]
