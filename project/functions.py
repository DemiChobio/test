"""define some functions to be used in other parts of the app"""

import os
import base64
import io
import logging
from typing import Any, List

import pandas as pd

from project.data import read_with_comments

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


def columns_from_df(this_df: pd.DataFrame) -> List[str]:
    """generate a list of given data frame"""
    return [{"name": i, "id": i} for i in this_df.columns]


def records_from_df(this_df: pd.DataFrame) -> List[dict[Any, Any]]:
    """generate a list of records to show from a data frame"""
    return this_df.to_dict("records")


def get_sample_columns(this_species_df, this_samples_df):
    """get the columns from a species table which are the samples"""
    return list(set(this_species_df.columns) & set(this_samples_df["Sample ID"]))


# def for upload file
def parse_contents(contents, filename, min_columns):
    """parse the contents of an uploaded file"""
    logger.debug("Parsing input contents")

    content_string = contents.split(",")[1]

    decoded = base64.b64decode(content_string)
    df_upload = None
    try:
        if "csv" in filename:
            # Assume that the user uploaded a CSV file
            df_upload = read_with_comments(io.StringIO(decoded.decode("utf-8")))
        elif "xls" in filename:
            # Assume that the user uploaded an excel file
            df_upload = pd.read_excel(io.BytesIO(decoded), dtype={"Sample ID": str})
        else:
            logger.error("Invalid file type %s", filename)
            raise ValueError("Must be a csv or xls(x) file.")
    except OSError as e:
        logger.error("OS error %s", e)
        raise e

    # check the columns
    check_columns(min_columns, df_upload)
    return df_upload


def check_columns(min_columns, df_upload):
    """check the columns in the data frame"""
    uploaded_columns = df_upload.columns
    if len(min_columns) > 0 and not set(min_columns).issubset(set(uploaded_columns)):
        raise ValueError(
            (
                f"Uploaded columns {list(uploaded_columns)} does not include minimum "
                f"columns {min_columns}"
            ),
        )

def demo_peel() -> bool:
    """return whether this is the Peel River demonstration version of this app"""
    return os.getenv("DEMO_PEEL", "false") != "false"
