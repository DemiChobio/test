# the base image to use.
FROM python:3.12-bookworm

WORKDIR /app

COPY requirements.txt /app
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app

CMD [ "python", "./app.py" ]
