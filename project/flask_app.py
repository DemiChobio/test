"""! @brief Define a flask app to handle authentication for the dash app
@file flask_app.py
@section flask_app_libs Libraries/Modules
- logging
- functools
- decouple
- flask
- flask_oidc
- @link authorise.py project.authorise @endlink
- @link data.py project.data @endlink
- @link flavour.py project.flavour @endlink
@section flask_app_authors Author(s)
- Created by Steve McMahon on 16/05/2025 .
"""

import logging
from functools import wraps

from decouple import config
from flask import Flask, redirect, send_from_directory
from flask_oidc import OpenIDConnect

from project.authorise import is_authorised
from project.data import get_user
from project.flavour import flavour

logger = logging.getLogger(__name__)

app = Flask(__name__)
oidc = None


class AuthorisedOIDC(OpenIDConnect):
    """!
    @brief a version of OpenIDConnect that allows the user to be authorised

    ## Inheritances :
        - Implements OpenIDConnect

    """

    def require_login(self, view_func):
        """!
        @brief a decorator function to require a login

        Parameters:
            @param view_func => the view function to be wrapped
        """

        @wraps(view_func)
        def decorated(*args, **kwargs):
            """!
            @brief the decorated version of the given view function

            Parameters :
                @param *args => positional arguments for the view function
                @param **kwargs => keyword arguments for the view function

            """
            # first check if the user is logged in
            if not self.user_loggedin:
                return self.redirect_to_auth_server()

            user = get_user()
            if not is_authorised(user):
                return redirect("/unauthorised")
            return view_func(*args, **kwargs)

        return decorated


# set up authentication if we are not debugging
if flavour.using_authentication:
    app.config.update(
        {
            "SECRET_KEY": config("SECRET_KEY"),
            "OIDC_CLIENT_SECRETS": "/etc/clientsecrets.json",
            "OIDC_OVERWRITE_REDIRECT_URI": config("REDIRECT_URI"),
        }
    )

    oidc = AuthorisedOIDC(app)


@app.route("/docs/<path:path>")
def send_docs(path):
    """!
    @brief serve the documentation

    Parameters :
        @param path => the path to the document file being served
    """
    return send_from_directory("../docs/html", path)


def require_login(dash_app):
    """!
    @brief require a login for all views

    Parameters:
        @param dash_app => the application to update the views for
    """
    if flavour.using_authentication:
        for view_func in dash_app.server.view_functions:
            if view_func.startswith(dash_app.config["url_base_pathname"]):
                dash_app.server.view_functions[view_func] = oidc.require_login(  # type: ignore
                    dash_app.server.view_functions[view_func]
                )
