"""! @brief define the API interface
@file api.py
@section api_libs Libraries/Modules
- json
- logging
- pandas
- authlib.integrations.flask_oauth2
- flask
- @link global_vars.py scope.global_vars @endlink
- @link data.py project.data @endlink
- @link functions.py project.functions @endlink
- @link samples.py project.samples @endlink
- @link species.py project.species @endlink
- @link flask_app.py project.flask_app @endlink
@section api_authors Author(s)
- Created by Steve McMahon on 16/05/2025 .
"""

import json
import logging

import pandas as pd
from authlib.integrations.flask_oauth2 import current_token
from flask import Response, jsonify, request

from project.data import (
    db_cannot_be_read,
    get_user_db_path,
    get_user_samples,
    read_with_comments,
    write_user_samples,
    write_user_species,
)
from project.flask_app import app
from project.functions import check_columns
from project.samples import check_samples_data
from project.species import check_species_data, get_species_df
from scope.global_vars import data_path, samples_columns, species_columns

logger = logging.getLogger(__name__)


@app.route("/api")
def my_api():
    """!
    @brief get the API token

    Returns:
        @return str => current_token
    """
    try:
        msg = current_token["sub"]
    except TypeError:
        return jsonify("No token.")
    return jsonify(f"Welcome {msg}")


@app.route("/api/demo_samples")
def get_demo_samples():
    """!
    @brief return the demo samples data

    Returns:
        @return str => json of the demo samples data
    """
    return Response(
        response=json.dumps("test"), status=200, mimetype="application/json"
    )


@app.route("/api/demo_species")
def get_demo_species():
    """!
    @brief return the demo species data

    Returns:
        @return str => json of the demo species data
    """
    return get_species_df().to_json()


@app.route("/api/samples_template")
def get_samples_template():
    """!
    @brief return the samples template

    Returns:
        @return str => json of the samples template data
    """
    df = read_with_comments(data_path / "samples_template.csv")
    return df.to_json()


@app.route("/api/species_template")
def get_species_template():
    """!
    @brief return the species template

    Returns:
        @return json of the species template data
    """
    df = read_with_comments(data_path / "species_template.csv")
    return df.to_json()


@app.route("/api/samples", methods=["POST"])
def post_samples():
    """!
    @brief define an endpoint to allow samples data to be uploaded

    Parameters:
        json => uploaded json of samples data
    """
    df = pd.DataFrame(request.get_json())
    check_columns(samples_columns, df)
    df = check_samples_data(df)
    write_user_samples(df)
    return "", 204


@app.route("/api/species", methods=["POST"])
def post_species():
    """!
    @brief define an endpoint to allow species data to be uploaded

    Parameters:
        json => uploaded json of species data
    """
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
