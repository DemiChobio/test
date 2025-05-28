"""! @brief define functions to operate on samples data
@file samples.py
@section project_samples_libs Libraries/Modules
- io
- logging
- math
- datetime
- typing
- xml.etree.ElementTree
- pandas
- @link data.py project.data @endlink
- @link functions.py project.functions @endlink
- @link global_vars.py scope.global_vars @endlink
@section project_samples_authors Author(s)
- Created by Steve McMahon on 26/05/2025 .
"""

import io
import logging
import math
from datetime import datetime as dt
from typing import Any, Dict, List, Tuple, Union
from xml.etree.ElementTree import ParseError

import pandas as pd

from project.data import read_with_comments
from project.functions import (
    columns_from_df,
    get_sample_columns,
    parse_contents,
    records_from_df,
)
from scope.global_vars import data_path, samples_columns, samples_csv, samples_df

logger = logging.getLogger(__name__)


def update_date_column(df: pd.DataFrame) -> pd.DataFrame:
    """!
    @brief While moving a dataframe around it is necessary to reset the type of the date
    column

    Parameters :
        @param df : pd.DataFrame => dataframe to update the date column in
    Returns :
        @return pd.DataFrame => dataframe with the date column updated

    """
    df["date"] = pd.to_datetime(df["Collection date"], dayfirst=True)
    return df


def get_samples_df() -> pd.DataFrame:
    """!
    @brief return the sample data frame generating if necessary

    Returns :
        @return pd.DataFrame => the samples data frame
    """
    global samples_df
    if samples_df is None:
        logger.debug("reading sample data")
        samples_df = read_with_comments(data_path / samples_csv)
        samples_df = longlat(samples_df)
    return samples_df


def get_samples_df_with_date() -> pd.DataFrame:
    """!
    @brief return a version of the samples data frame with a date column

    Returns :
        @return pd.DataFrame => the samples data frame with a date column added
    """
    df = get_samples_df()
    update_date_column(df)
    return df


def longlat(this_df: pd.DataFrame) -> pd.DataFrame:
    """!
    @brief create the latitude and longitude columns

    Parameters :
        @param this_df : pd.DataFrame => dataframe to process
    Returns :
        @return pd.DataFrame => dataframe with latitude and longitude columns added
    """
    this_df["Latitude"] = this_df["Latitude"].apply(process_coords)
    # Remove any rows with invalid lat/lon values
    this_df = this_df.dropna(subset=["Latitude", "Longitude"])
    this_df["Longitude"] = this_df["Longitude"].apply(
        lambda x: float(x.rstrip("E")) if isinstance(x, str) else x
    )
    this_df["Latitude"] = this_df["Latitude"].apply(
        lambda x: float(x.rstrip("E")) if isinstance(x, str) else x
    )
    return this_df


def check_samples_data(df_upload: pd.DataFrame) -> pd.DataFrame:
    """!
    @brief verify the samples data uploaded

    Parameters :
        @param df_upload : pd.DataFrame => dataframe to check
    Returns :
        @return pd.DataFrame => the checked dataframe
    """
    # try converting the Collection date column
    logger.debug("Checking samples data")
    try:
        update_date_column(df_upload)
    except (ParseError, ValueError) as e:
        raise ValueError("Problem with Collection date data") from e

    # try processing coordinates
    try:
        df_upload = longlat(df_upload)
    except (ValueError, TypeError) as e:
        raise ValueError("Problem processing coordinates") from e
    return df_upload


def process_coords(coord: Union[str, float, int]) -> float | None:
    """!
    @brief process the coordinates converting S coordinates to negative

    Parameters :
        @param coord : str | float | int => coordinate to process
    """
    try:
        if isinstance(coord, (float, int)):
            return float(coord)
        if isinstance(coord, str):
            if coord[-1] == "S":
                return -float(coord[:-1])
            # assuming all other coords are 'N'
            return float(coord[:-1])
        raise ValueError(f"Invalid coordinate type: {type(coord)}")
    except ValueError as e:
        raise ValueError(f"Couldn't convert coordinate'{coord}'") from e


def parse_samples_contents(contents: str, filename: str) -> pd.DataFrame:
    """!
    @brief parse an uploaded samples file

    Parameters :
        @param contents : str => the contents of the uploaded file
        @param filename : str => the name of the uploaded file
    Returns :
        @return pd.DataFrame => the parsed samples data frame

    """
    df_upload = parse_contents(contents, filename, samples_columns)
    df_upload = check_samples_data(df_upload)
    return df_upload


def update_a_samples_table(
    df_json: str, site_name: str, start_date: str, end_date: str
) -> Tuple[List[Dict[str, str]], List[Dict[Any, Any]]]:
    """!
    @brief define what happens when the samples data is changed

    Parameters :
        @param df_json : str => the samples data in json format
        @param site_name : str => the name of the site to filter by
        @param start_date : str => the start date to filter by
        @param end_date : str => the end date to filter by
    Returns :
        @return Tuple[List[Dict[str, str]], List[Dict[Any, Any]]] => a tuple containing
            the columns and records for the samples data table
    """
    if df_json is None:
        return [], []
    df: pd.DataFrame = samples_df_from_json(df_json)

    # add the date column
    df = update_date_column(df)

    # filter by date
    if start_date is not None and end_date is not None:
        start = dt.fromisoformat(start_date)
        end = dt.fromisoformat(end_date)
        df = df[(df["date"] >= start) & (df["date"] <= end)]
        df = df.drop("date", axis=1)

    # filter by site if given
    if site_name != "":
        df = df[df["Site name"] == site_name]

    return columns_from_df(df), records_from_df(df)


def samples_df_from_json(df_json: str) -> pd.DataFrame:
    """!
    @brief read a samples data frame from json data

    Parameters :
        @param df_json : str => the samples data in json format
    Returns :
        @return pd.DataFrame => the samples data frame

    """
    df = pd.read_json(io.StringIO(df_json), dtype={"Sample ID": str})  # type: ignore
    return df


def different_species_in_sample(sample: str, df: pd.DataFrame) -> int:
    """!
    @brief given a species data frame and a location return the number of different
    species there

    Parameters :
        @param sample : str => the name of the sample to check
        @param df : pd.DataFrame => the species data frame
    Returns :
        @return int => the number of different species in the sample
    """
    if sample not in df.columns:
        return 0
    return len(df[pd.to_numeric(df[sample], errors="coerce").fillna(0).gt(0)])


def add_reads_to_samples(
    samples_df_json: str,
    species_df_json: str,
    species_selected: Union[List[str], None] = None,
) -> str:
    """!
    @brief add a reads column to the samples table

    Parameters :
        @param samples_df_json : str => the samples data in json format
        @param species_df_json : str => the species data in json format
        @param species_selected : str | None => list of species to select or None

    Returns :
        @return str => the samples data with reads column added in json format

    """
    if samples_df_json is None:
        return None

    if species_selected is None:
        species_selected = []

    if species_df_json is None:
        return samples_df_json

    # get the samples DataFrame and make sure we set the index which we will use later
    this_samples_df = pd.read_json(
        io.StringIO(samples_df_json), dtype={"Sample ID": str}
    )

    # if we already have a reads column don't worry
    if "reads" in this_samples_df.columns:
        this_samples_df.drop(columns=["reads"], inplace=True)

    # get the species DataFrame
    this_species_df = pd.read_json(io.StringIO(species_df_json))

    # if there were species selected just get them
    if len(species_selected) > 0:
        this_species_df = this_species_df.take(species_selected)

    # find the list of columns we will use from the species table to match the samples
    # table
    sample_cols = get_sample_columns(this_species_df, this_samples_df)

    # produce a DataFrame which is the sum of the reads of the selected species
    # values are converted to numeric or set to zero if they can't be
    species_reads = pd.DataFrame(
        this_species_df[sample_cols]
        .apply(pd.to_numeric, errors="coerce")
        .fillna(0)
        .sum(),
        columns=["reads"],
    )

    # join this to the samples table
    this_samples_df.set_index("Sample ID", inplace=True)
    this_samples_df = this_samples_df.join(species_reads)
    this_samples_df.reset_index(inplace=True)

    return this_samples_df.to_json()


def cap_reads_and_add_log(this_samples_df: pd.DataFrame) -> pd.DataFrame:
    """!
    @brief cap the reads to 100000 and add a log column

    Parameters :
        @param this_samples_df : pd.DataFrame => the samples data frame to process

    Returns :
        @return pd.DataFrame => the samples data frame with capped reads and a log column
    """
    # we might have got here just after uploading data
    if "reads" not in this_samples_df.columns:
        return this_samples_df

    logger.debug("Capping reads and calculating log of reads")
    # cap the reads to 100000
    this_samples_df.loc[this_samples_df["reads"] > 100000, "reads"] = 100000

    # fill the log reads column with zeros
    this_samples_df["log reads"] = 0.0

    # apply a logarithm to the reads that are not zero
    mask = this_samples_df["reads"] > 0
    this_samples_df.loc[mask, "log reads"] = this_samples_df[mask]["reads"].map(
        math.log10
    )
    return this_samples_df
