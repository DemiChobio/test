"""define functions to operate on samples data"""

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
    """While moving a dataframe around it is necessary to reset the type of the date
    column"""
    df["date"] = pd.to_datetime(df["Collection date"], dayfirst=True)
    return df


def get_samples_df() -> pd.DataFrame:
    """return the sample data frame generating if necessary"""
    global samples_df
    if samples_df is None:
        logger.debug("reading sample data")
        samples_df = read_with_comments(data_path / samples_csv)
        samples_df = longlat(samples_df)
    return samples_df


def get_samples_df_with_date() -> pd.DataFrame:
    """return a version of the samples data frame with a date column"""
    df = get_samples_df()
    update_date_column(df)
    return df


# def function for long/lat data
def longlat(this_df) -> pd.DataFrame:
    """create the latitude and longitude columns"""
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


def check_samples_data(df_upload):
    """verify the samples data uploaded"""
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


# Convert 'S' coordinates to negative and remove trailing letter
def process_coords(coord) -> float | None:
    """process the coordinates converting S coordinates to negative"""
    try:
        if isinstance(coord, float):
            return coord
        if coord[-1] == "S":
            return -float(coord[:-1])
        # assuming all other coords are 'N'
        return float(coord[:-1])
    except ValueError as e:
        raise ValueError(f"Couldn't convert coordinate'{coord}'") from e


def parse_samples_contents(contents, filename):
    """parse an uploaded samples file"""
    df_upload = parse_contents(contents, filename, samples_columns)
    df_upload = check_samples_data(df_upload)
    return df_upload


def update_a_samples_table(
    df_json: str, site_name: str, start_date: str, end_date: str
) -> Tuple[List[Dict[str, str]], List[Dict[Any, Any]]]:
    """define what happens when the samples data is changed"""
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


def samples_df_from_json(df_json):
    """read a samples data frame from json data"""
    df = pd.read_json(io.StringIO(df_json), dtype={"Sample ID": str}) # type: ignore
    return df


def different_species_in_sample(sample, df):
    """given a species data frame and a location return the number of different
    species there"""
    if sample not in df.columns:
        return 0
    return len(df[pd.to_numeric(df[sample], errors="coerce").fillna(0).gt(0)])


def add_reads_to_samples(
    samples_df_json: str,
    species_df_json: str,
    species_selected: Union[List[str], None] = None,
) -> str:
    """add a reads column to the samples table"""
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


def cap_reads_and_add_log(this_samples_df):
    """cap the reads to 100000 and add a log column"""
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
