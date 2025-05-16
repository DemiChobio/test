"""! @brief define functions to be used with user data stored on the server
@file data.py
@section data_libs Libraries/Modules
- logging
- io
- pathlib
- typing
- pandas
- dash
- flask
- sqlalchemy
- @link flavour.py project.flavour @endlink
- @link global_vars.py scope.global_vars @endlink
@section data_authors Author(s)
- Created by Steve McMahon on 16/05/2025 .
"""

import logging
from io import StringIO
from pathlib import Path
from typing import Any, Union

import pandas as pd
from dash import no_update
from flask import g
from sqlalchemy import create_engine, text

from project.flavour import flavour
from scope.global_vars import user_data

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


def get_user() -> str:
    """!
    @brief get the user name.  This is here to allow the authentication scheme to be
    changed.

    Returns:
        @return str => the user name from the flavour or current session
    """
    if not flavour.using_authentication:
        return "debug"
    return g.oidc_user.profile.get("email")


def get_user_db_path() -> Path:
    """!
    @brief get the name of the user database

    Returns:
        Path => the file path to the user database
    """
    return user_data / f"{get_user()}.db"


def get_db_string(db_path) -> str:
    """!
    @brief get the connection string to the database being used

    Parameters :
        @param db_path => the path to the database file
    Returns :
        @return str => the database connection string

    """
    return f"sqlite:////{db_path}"


def db_cannot_be_read(db_path: Path) -> bool:
    """!
    @brief determine whether the database can be read

    Parameters:
        @param db_path => path to user database file

    Returns:
        @return bool => true if the database file cannot be read
    """
    return (
        not user_data.exists()
        or not user_data.is_dir()
        or not db_path.exists()
        or not db_path.is_file()
    )


def get_user_samples() -> Union[str, Any]:
    """!
    @brief get user samples data from a database if it exists

    Returns
        @return str => a json version of the samples table read from the database
    """
    db_path = get_user_db_path()
    engine = create_engine(get_db_string(db_path))
    with engine.connect() as conn:
        if not engine.dialect.has_table(conn, "samples"):
            return no_update
    return pd.read_sql_table("samples", get_db_string(db_path)).to_json()


def get_user_species() -> Union[str, Any]:
    """!
    @brief get user species data from a database if it exists

    Returns:
        @return str => a json version of the species table read from the database
    """
    db_path = get_user_db_path()
    engine = create_engine(get_db_string(db_path))
    with engine.connect() as conn:
        if not engine.dialect.has_table(conn, "species"):
            return no_update
    return pd.read_sql_table("species", get_db_string(db_path)).to_json()


def write_user_samples(df: pd.DataFrame):
    """!
    @brief write the user samples data from a database if it exists

    Parameters :
        @param df => the samples table to write in DataFrame format
    """
    # do some checks
    if not user_data.exists() and not user_data.is_dir():
        raise ValueError(f"User data directory {user_data} does not exist!")

    db_path = get_user_db_path()
    engine = create_engine(get_db_string(db_path))
    logger.debug("checking database with path %s", db_path)
    with engine.connect() as conn:
        conn.execute(text("DROP table IF EXISTS samples"))
    logger.debug("writing samples table to database")
    df.to_sql(name="samples", con=engine)


def write_user_species(df: pd.DataFrame):
    """!
    @brief write the user species data from a database if it exists

    Parameters:
        @param df => the species table to write in DataFrame format
    """
    # do some checks
    if not user_data.exists() and not user_data.is_dir():
        raise ValueError(f"User data directory {user_data} does not exist!")

    db_path = get_user_db_path()
    engine = create_engine(get_db_string(db_path))
    logger.debug("checking database with path %s", db_path)
    with engine.connect() as conn:
        conn.execute(text("DROP table IF EXISTS species"))
    logger.debug("writing species table to database")
    df.to_sql(name="species", con=engine)


def clear_databases():
    """!
    @brief clear the database files
    """
    db_path = get_user_db_path()
    if db_path.exists():
        db_path.unlink()


def read_with_comments(file_path_or_buffer: Union[StringIO, Path]) -> pd.DataFrame:
    """!
    @brief read a csv file with comments. Comments are lines starting with #

    Parameters:
        @param file_path_or_buffer => the file path to read or a string IO buffer

    Returns:
        @return DataFrame
    """
    if isinstance(file_path_or_buffer, StringIO):
        lines = file_path_or_buffer.readlines()
    else:
        with open(file_path_or_buffer, "r", encoding="utf-8") as f:
            lines = f.readlines()
    # skip over lines starting with # and join the rest
    data = "\n".join([line for line in lines if not line.startswith("#")])
    return pd.read_csv(StringIO(data), dtype={"Sample ID": str})
