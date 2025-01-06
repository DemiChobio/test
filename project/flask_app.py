"""Define a flask app to handle authentication for the dash app"""

import logging
import os

from decouple import config
from flask import Flask
from flask_oidc import OpenIDConnect

logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
oidc = None

# set up authentication if we are not debugging
if os.getenv("DEBUG", "false") == "false":
    app.config.update(
        {
            "SECRET_KEY": config("SECRET_KEY"),
            "OIDC_CLIENT_SECRETS": "/etc/clientsecrets.json",
        }
    )

    oidc = OpenIDConnect(app)


def require_login(dash_app):
    """require a login for all views"""
    if os.getenv("DEBUG", "false") == "false":
        for view_func in dash_app.server.view_functions:
            if view_func.startswith(dash_app.config["url_base_pathname"]):
                dash_app.server.view_functions[view_func] = oidc.require_login(
                    dash_app.server.view_functions[view_func]
                )
