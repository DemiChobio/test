"""Define a flask app to handle authentication for the dash app"""

import logging

from decouple import config
from flask import Flask, g, session
from flask_oidc import OpenIDConnect

logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.config.update(
    {
        "SECRET_KEY": config("SECRET_KEY"),
        "OIDC_CLIENT_SECRETS": "/etc/clientsecrets.json",
    }
)

oidc = OpenIDConnect(app)
