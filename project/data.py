"""define functions to be used with user data stored on the server"""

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
    """get the user name.  This is here to allow the authentication scheme to be
    changed."""
    if not flavour.using_authentication:
        return "debug"
    return g.oidc_user.profile.get("email")


def get_user_db_path() -> Path:
    """get the name of the user database"""
    return user_data / f"{get_user()}.db"


def get_db_string(db_path) -> str:
    """create the database engine to use"""
    return f"sqlite:////{db_path}"


def db_cannot_be_read(db_path: Path) -> bool:
    """determine whether the database can be read"""
    return (
        not user_data.exists()
        or not user_data.is_dir()
        or not db_path.exists()
        or not db_path.is_file()
    )


def get_user_samples():
    """get user samples data from a database if it exists"""
    db_path = get_user_db_path()
    engine = create_engine(get_db_string(db_path))
    with engine.connect() as conn:
        if not engine.dialect.has_table(conn, "samples"):
            return no_update
    return pd.read_sql_table("samples", get_db_string(db_path)).to_json()


def get_user_species() -> Union[pd.DataFrame, Any]:
    """get user species data from a database if it exists"""
    db_path = get_user_db_path()
    engine = create_engine(get_db_string(db_path))
    with engine.connect() as conn:
        if not engine.dialect.has_table(conn, "species"):
            return no_update
    return pd.read_sql_table("species", get_db_string(db_path)).to_json()


def write_user_samples(df: pd.DataFrame):
    """write the user samples data from a database if it exists"""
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
    """write the user species data from a database if it exists"""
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
    """clear the database files"""
    db_path = get_user_db_path()
    if db_path.exists():
        db_path.unlink()


def read_with_comments(file_path_or_buffer):
    """read a csv file with comments. Comments are lines starting with #"""
    if isinstance(file_path_or_buffer, StringIO):
        lines = file_path_or_buffer.readlines()
    else:
        with open(file_path_or_buffer, "r", encoding="utf-8") as f:
            lines = f.readlines()
    # skip over lines starting with # and join the rest
    data = "\n".join([line for line in lines if not line.startswith("#")])
    return pd.read_csv(StringIO(data), dtype={"Sample ID": str})
