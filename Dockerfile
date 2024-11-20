# the base image to use.
FROM python:3.12-bookworm

# setup python software
WORKDIR /app
COPY requirements.txt /app
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# set up chrome driver to be used with testing
RUN wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb && \
    apt update && \
    apt install -y ./google-chrome-stable_current_amd64.deb 
RUN wget https://storage.googleapis.com/chrome-for-testing-public/131.0.6778.69/linux64/chromedriver-linux64.zip && \
    unzip chromedriver-linux64.zip && \
    mv chromedriver-linux64/chromedriver /usr/local/bin/
COPY . /app
RUN groupadd -r appuser && useradd -m -r -g appuser appuser && chmod -R go+rX /app
RUN mkdir /workspaces && chown appuser /workspaces

USER appuser

# run the command in development mode
CMD [ "python", "./app.py" ]
