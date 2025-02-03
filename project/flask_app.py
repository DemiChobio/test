"""Define a flask app to handle authentication for the dash app"""

import json
import logging
import os
from functools import wraps

import pandas as pd
from authlib.integrations.flask_oauth2 import current_token
from decouple import config
from flask import Flask, jsonify, render_template, request
from flask_oidc import OpenIDConnect

from project.authorise import is_authorised
from scope.global_vars import data_path, samples_columns, species_columns
from utils.data import (
    db_cannot_be_read,
    get_user,
    get_user_db_path,
    get_user_samples,
    read_with_comments,
    write_user_samples,
    write_user_species,
)
from utils.functions import check_columns
from utils.samples import check_samples_data, get_samples_df
from utils.species import check_species_data, get_species_df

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
                return render_template("unauthorised.html", user=user)
            return view_func(*args, **kwargs)

        return decorated


# set up authentication if we are not debugging
if os.getenv("DEBUG", "false") == "false":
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
    if os.getenv("DEBUG", "false") == "false":
        for view_func in dash_app.server.view_functions:
            if view_func.startswith(dash_app.config["url_base_pathname"]):
                dash_app.server.view_functions[view_func] = oidc.require_login(
                    dash_app.server.view_functions[view_func]
                )


@app.route("/api")
def my_api():
    """get the API token"""
    return json.dumps(f'Welcome {current_token["sub"]}')


@app.route("/api/demo_samples")
def get_demo_samples():
    """return the demo samples data"""
    return get_samples_df().to_json()


@app.route("/api/demo_species")
def get_demo_species():
    """return the demo species data"""
    return get_species_df().to_json()


@app.route("/api/samples_template")
def get_samples_template():
    """return the samples template"""
    df = read_with_comments(data_path / "samples_template.csv")
    return df.to_json()


@app.route("/api/species_template")
def get_species_template():
    """return the species template"""
    df = read_with_comments(data_path / "species_template.csv")
    return df.to_json()


@app.route("/api/samples", methods=["POST"])
def post_samples():
    """define an endpoint to allow samples data to be uploaded"""
    df = pd.DataFrame(request.get_json())
    check_columns(samples_columns, df)
    df = check_samples_data(df)
    write_user_samples(df)
    return "", 204


@app.route("/api/species", methods=["POST"])
def post_species():
    """define an endpoint to allow species data to be uploaded"""
    df = pd.DataFrame(request.get_json())
    check_columns(species_columns, df)
    # read in any samples data if any
    db_path = get_user_db_path()
    if db_cannot_be_read(db_path):
        logger.debug("database %s not found", db_path)
        return (
            jsonify(
                {
                    "error": "can't read database for samples data. This must be uploaded first"
                }
            ),
            400,
        )
    try:
        samples_df_json = get_user_samples()
    except ImportError as e:
        return (
            jsonify(
                {
                    "error": (
                        "problem getting samples data from database. "
                        f"This must be uploaded first. {str(e)}"
                    )
                }
            ),
            400,
        )
    check_species_data(df, samples_df_json)
    write_user_species(df)
    return "", 204
