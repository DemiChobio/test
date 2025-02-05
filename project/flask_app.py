"""Define a flask app to handle authentication for the dash app"""

import logging
import os
from functools import wraps

from decouple import config
from flask import Flask, redirect
from flask_oidc import OpenIDConnect

from project.authorise import is_authorised
from project.data import get_user

logger = logging.getLogger(__name__)

app = Flask(__name__)
oidc = None


class AuthorisedOIDC(OpenIDConnect):
    """a version of OpenIDConnect that allows the user to be authorised"""

    def require_login(self, view_func):
        """Require a login"""

        @wraps(view_func)
        def decorated(*args, **kwargs):
            # first check if the user is logged in
            if not self.user_loggedin:
                return self.redirect_to_auth_server()

            # initially the user must just be in CSIRO
            user = get_user()
            if not is_authorised(user):
                return redirect("/unauthorised")
            return view_func(*args, **kwargs)

        return decorated


def using_authentication():
    """return whether we are going to use authentication based on environment variables"""
    return (
        os.getenv("DEBUG", "false") == "false"
        and os.getenv("DEMO_PEEL", "false") == "false"
    )


# set up authentication if we are not debugging
if using_authentication():
    app.config.update(
        {
            "SECRET_KEY": config("SECRET_KEY"),
            "OIDC_CLIENT_SECRETS": "/etc/clientsecrets.json",
            "OIDC_OVERWRITE_REDIRECT_URI": config("REDIRECT_URI"),
        }
    )

    oidc = AuthorisedOIDC(app)


def require_login(dash_app):
    """require a login for all views"""
    if using_authentication():
        for view_func in dash_app.server.view_functions:
            if view_func.startswith(dash_app.config["url_base_pathname"]):
                dash_app.server.view_functions[view_func] = oidc.require_login(
                    dash_app.server.view_functions[view_func]
                )
