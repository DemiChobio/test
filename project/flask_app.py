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


@app.route("/")
def index():
    if oidc.user_loggedin:
        return "Welcome %s" % session["oidc_auth_profile"].get("email")
    else:
        return "Not logged in"


@app.route("/login")
@oidc.require_login
def login():
    return "Welcome %s" % session["oidc_auth_profile"].get("email")


@app.route("/alt")
def alternative():
    # This uses the user instance at g.oidc_user instead
    if g.oidc_user.logged_in:
        return "Welcome %s" % g.oidc_user.profile.get("email")
    else:
        return "Not logged in"
