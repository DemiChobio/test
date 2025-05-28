"""! @brief define functions that operate on species data
@file species.py
@section species_libs Libraries/Modules
- io
- logging
- typing
- pandas
- @link data.py @endlink
- @link functions.py project.functions @endlink
- @link global_vars.py scope.global_vars @endlink
@section species_authors Author(s)
- Created by Steve McMahon on 16/05/2025 .
"""

import io
import logging
from typing import Any, Dict, List, Tuple

import pandas as pd

from project.data import read_with_comments
from project.functions import (
    columns_from_df,
    get_sample_columns,
    parse_contents,
    records_from_df,
)
from scope.global_vars import data_path, species_columns, species_csv, species_df

logger = logging.getLogger(__name__)


def get_species_df() -> pd.DataFrame:
    """!
    @brief return the species data frame reading it if necessary

    Returns : 
        @return pd.DataFrame => the species data frame
    """
    global species_df
    if species_df is None:
        logger.debug("reading second sample data")
        species_df = read_with_comments(data_path / species_csv)
        # drop columns which are completely empty
        species_df.dropna(how="all", axis=1, inplace=True)
        # drop the first row as its a label
        species_df.drop(0, inplace=True)
    return species_df


def check_species_data(df_upload: pd.DataFrame, samples_df_json: str) -> None:
    """!
    @brief verify the species data uploaded

    Parameters :
        @param df_upload : pd.DataFrame => the dataframe to check
        @param samples_df_json : str => the samples data in json format

    @exception ValueError raised if no sample columns are found in the dataframe
    """
    this_samples_df = pd.read_json(
        io.StringIO(samples_df_json), dtype={"Sample ID": str}
    )
    if len(get_sample_columns(df_upload, this_samples_df)) == 0:
        raise ValueError(
            (
                "No sample columns found. There must be at least one column with a title"
                " of a sample id from the samples table."
            )
        )


def parse_species_contents(
    contents: str, filename: str, samples_df_json: str
) -> pd.DataFrame:
    """!
    @brief parse an uploaded species file

    Parameters : 
        @param contents : str => the contents of the uploaded file
        @param filename : str => the name of the uploaded file
        @param samples_df_json : str => [description] the samples data in json format
    Returns : 
        @return pd.DataFrame => the parsed species data
    """
    df_upload = parse_contents(contents, filename, species_columns)
    check_species_data(df_upload, samples_df_json)
    return df_upload


def update_species_data(
    species_df_json: str, site_name: str, samples_df_json: str
) -> Tuple[List[Dict[str, str]], List[Dict[Any, Any]]]:
    """!
    @brief define what happens when the demo species data is changed

    Parameters :
        @param species_df_json : str => the species data in json format
        @param site_name : str => the name of the site to filter by
        @param samples_df_json : str => the samples data in json format
    Returns :
        @return Tuple[List[Dict[str, str]], List[Dict[Any, Any]]] => a tuple containing
            the columns and records for the species data table
    """
    if species_df_json is None:
        return [], []
    df = pd.read_json(io.StringIO(species_df_json))

    if site_name != "":
        # we want to create a table whose columns are made up of columns which are
        # not sample columns as well as sample columns that are associated with the
        # given site
        this_samples_df = pd.read_json(
            io.StringIO(samples_df_json), dtype={"Sample ID": str}
        )
        all_samples = list(this_samples_df["Sample ID"])
        matching_samples = list(
            this_samples_df[this_samples_df["Site name"] == site_name]["Sample ID"]
        )
        cols = list(df.columns)
        for col in df.columns:
            if col in all_samples and col not in matching_samples:
                cols.remove(col)
        df = pd.DataFrame(df, columns=cols)

    return columns_from_df(df), records_from_df(df)
