"""! @brief define some functions to be used in other parts of the app
@file functions.py
@section functions_libs Libraries/Modules
- base64
- io
- logging
- typing
- pandas
- @link data.py project.data @endlink
@section functions_authors Author(s)
- Created by Steve McMahon on 16/05/2025 .
"""

import base64
import io
import logging
from typing import Any, List

import pandas as pd

from project.data import read_with_comments  # type: ignore

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


def columns_from_df(this_df: pd.DataFrame) -> List[dict[str, str]]:
    """!
    @brief generate a list of given data frame

    Parameters : 
        @param this_df : pd.DataFrame => dataframe to produce the columns from
    Returns : 
        @return List[dict[str, str]] => a list of dictionaries of columns and ids in the
        form used by a dash data table.
    """
    return [{"name": i, "id": i} for i in this_df.columns]


def records_from_df(this_df: pd.DataFrame) -> List[dict[Any, Any]]:
    """!
    @brief generate a list of records to show from a data frame

    Parameters : 
        @param this_df : pd.DataFrame => dataframe to produce the records from
    Returns : 
        @return List[dict[str, str]] => a list of dictionaries of records in the form used
            by a dash data table.
    """
    return this_df.to_dict("records")


def get_sample_columns(
    this_species_df: pd.DataFrame, this_samples_df: pd.DataFrame
) -> List[str]:
    """!
    @brief get the columns from a species table which are the samples

    Parameters : 
        @param this_species_df : pd.DataFrame => the species dataframe
        @param this_samples_df : pd.DataFrame => the samples dataframe
    Returns : 
        @return List[str] => a list of columns from the species table which are samples

    """
    return list(set(this_species_df.columns) & set(this_samples_df["Sample ID"]))


# def for upload file
def parse_contents(contents: str, filename: str, min_columns: list[str]) -> pd.DataFrame:
    """!
    @brief parse the contents of an uploaded file

    Parameters :
        @param contents : str => the contents of the file being uploaded
        @param filename : str => the name of the file being uploaded
        @param min_columns : list[str] => a list of the minimum columns allowed for the
            upload

    Returns :
        @return pd.DataFrame : the uploaded data read into a data frame
    """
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


def check_columns(min_columns: list[str], df_upload: pd.DataFrame):
    """!
    @brief check the columns in the data frame

    Parameters : 
        @param min_columns : list[str] => [description]
        @param df_upload : pd.DataFrame => [description]

    @exception ValueError raised if the dataframe being checked does not have the minimum
        columns.
    """
    uploaded_columns = df_upload.columns
    if len(min_columns) > 0 and not set(min_columns).issubset(set(uploaded_columns)):
        raise ValueError(
            (
                f"Uploaded columns {list(uploaded_columns)} does not include minimum "
                f"columns {min_columns}"
            ),
        )
