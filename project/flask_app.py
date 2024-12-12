"""Define a flask app to handle authentication for the dash app"""

import logging

from flask import Flask
from flask_oidc import OpenIDConnect

logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.config.update({"OIDC_CLIENT_SECRETS": "/etc/clientsecrets.json"})

oidc = OpenIDConnect(app)
