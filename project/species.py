"""! @brief define functions that operate on species data
@file species.py
@section species_libs Libraries/Modules
- io
- logging
- typing
- pandas
- @link data.py @endlink
- project.functions (link)
- scope.global_vars (link)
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
    """return the data frame generating if necessary"""
    global species_df
    if species_df is None:
        logger.debug("reading second sample data")
        species_df = read_with_comments(data_path / species_csv)
        # drop columns which are completely empty
        species_df.dropna(how="all", axis=1, inplace=True)
        # drop the first row as its a label
        species_df.drop(0, inplace=True)
    return species_df


def check_species_data(df_upload, samples_df_json):
    """verify the species data uploaded"""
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


def parse_species_contents(contents, filename, samples_df_json):
    """parse an uploaded species file"""
    df_upload = parse_contents(contents, filename, species_columns)
    check_species_data(df_upload, samples_df_json)
    return df_upload


def update_species_data(
    species_df_json: str, site_name: str, samples_df_json: str
) -> Tuple[List[Dict[str, str]], List[Dict[Any, Any]]]:
    """define what happens when the demo species data is changed"""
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
