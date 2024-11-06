"""define some functions to be used in other parts of the app"""

import base64
import io
import logging
import math
from datetime import datetime as dt
from pathlib import Path
from typing import Any, List
from xml.etree.ElementTree import ParseError

import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import dcc, html
from plotly.graph_objs._figure import Figure

# pylint: disable=unused-import
from scope.global_vars import (
    samples_columns,
    samples_csv,
    samples_df,
    species_columns,
    species_csv,
    species_df,
)

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# define some paths to use
script_path = Path(__file__).parent.absolute()
data_path = script_path.parent / "data"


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
        samples_df = pd.read_csv(data_path / samples_csv)
        samples_df = longlat(samples_df)
    return samples_df


def get_samples_df_with_date() -> pd.DataFrame:
    """return a version of the samples data frame with a date column"""
    df = get_samples_df()
    update_date_column(df)
    return df


def get_species_df() -> pd.DataFrame:
    """return the data frame generating if necessary"""
    global species_df
    if species_df is None:
        logger.debug("reading second sample data")
        species_df = pd.read_csv(data_path / species_csv)
        # drop columns which are completely empty
        species_df.dropna(how="all", axis=1, inplace=True)
        # drop the first row as its a label
        species_df.drop(0, inplace=True)
    return species_df


# circle sizes
circle_min = 1
circle_max = 50
circle_diff = circle_max - circle_min


def figure_from_df(
    this_df_json, this_species_df_json, species_selected=None, selectable=True
) -> Figure:
    """generate a figure from a data frame"""
    if species_selected is None:
        species_selected = []
    if this_df_json is None or this_species_df_json is None:
        fig = px.scatter_mapbox(
            pd.DataFrame(columns=["Latitude", "Longitude"]),
            lat="Latitude",
            lon="Longitude",
            # show Australia by default
            center={"lat": -25.2744, "lon": 133.7751},
            zoom=2,
        )
    else:
        this_df_json = add_reads_to_samples(
            this_df_json, this_species_df_json, species_selected
        )
        this_df = pd.read_json(io.StringIO(this_df_json))
        this_species_df = pd.read_json(io.StringIO(this_species_df_json))
        if (
            len(species_selected) > 0
            and "reads" in this_df.columns
            and this_df["reads"].max() > 0
        ):
            # first filter out rows with no reads
            this_df = this_df[this_df["reads"] > 0]
            this_df = cap_reads_and_add_log(this_df)
            circle_col = "log reads"
            circle_col_name = "reads"
            mean_cols = [circle_col, circle_col_name]
        else:
            circle_col = "Species count"
            circle_col_name = circle_col
            add_species_count(this_df, this_species_df)
            mean_cols = [circle_col]
        this_df = aggregate_replicas(this_df, mean_cols)
        add_size(this_df, circle_col)
        fig = px.scatter_mapbox(
            this_df,
            lat="Latitude",
            lon="Longitude",
            hover_name="Site name",
            hover_data={
                "size": False,
                "Site name": False,
                circle_col_name: True,
                "replicas": True,
            },
            custom_data="Site name",
            size="size",
            size_max=circle_max,
            color="replicas",
        )
    fig.update_layout(mapbox_style="open-street-map")
    if selectable:
        fig.update_layout(clickmode="event+select")
    return fig


def add_species_count(this_df, this_species_df):
    """determine the species count"""
    this_df["Species count"] = this_df["Sample ID"].map(
        lambda x: different_species_in_sample(x, this_species_df)
    )


def add_size(this_df, col):
    """get the size column based on the given column"""
    min_count = this_df[col].min()
    max_count = this_df[col].max()
    diff = max_count - min_count
    if diff == 0:
        this_df["size"] = circle_min
    else:
        this_df["size"] = this_df[col].map(
            lambda x: (x - min_count) / diff * circle_diff + circle_min
        )


def aggregate_replicas(this_df, cols):
    """aggregate the samples at a location and on a date and produce number of replicas
    and averages for the columns given"""
    grouped_df = this_df.groupby(
        ["Site name", "Latitude", "Longitude", "Collection date"], as_index=False
    )
    # aggregate by count
    df1 = grouped_df.count().reset_index()
    # aggregate by mean
    df2 = grouped_df.mean(numeric_only=True).reset_index()
    df1.drop(columns=cols, inplace=True)
    df1[cols] = df2[cols]
    df1.rename(columns={"Replicate": "replicas"}, inplace=True)
    return df1


def columns_from_df(this_df: pd.DataFrame) -> List[str]:
    """generate a list of given data frame"""
    return [{"name": i, "id": i} for i in this_df.columns]


def records_from_df(this_df: pd.DataFrame) -> List[dict[Any, Any]]:
    """generate a list of records to show from a data frame"""
    return this_df.to_dict("records")


# Convert 'S' coordinates to negative and remove trailing letter
def process_coords(coord) -> float | None:
    """process the coordinates converting S coordinates to negative"""
    try:
        if coord[-1] == "S":
            return -float(coord[:-1])
        # assuming all other coords are 'N'
        return float(coord[:-1])
    except ValueError as e:
        raise ValueError(f"Couldn't convert coordinate'{coord}'") from e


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
            df_upload = pd.read_csv(io.StringIO(decoded.decode("utf-8")))
        elif "xls" in filename:
            # Assume that the user uploaded an excel file
            df_upload = pd.read_excel(io.BytesIO(decoded))
        else:
            logger.error("Invalid file type %s", filename)
            raise ValueError("Must be a csv or xls(x) file.")
    except OSError as e:
        logger.error("OS error %s", e)
        raise e

    # check the columns
    uploaded_columns = df_upload.columns
    if len(min_columns) > 0 and not set(min_columns).issubset(set(uploaded_columns)):
        raise ValueError(
            (
                f"Uploaded columns {list(uploaded_columns)} does not include minimum "
                f"columns {min_columns}"
            ),
        )
    return df_upload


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


def parse_samples_contents(contents, filename):
    """parse an uploaded samples file"""
    df_upload = parse_contents(contents, filename, samples_columns)
    df_upload = check_samples_data(df_upload)
    return df_upload


def check_species_data(df_upload, samples_df_json):
    """verify the species data uploaded"""
    this_samples_df = pd.read_json(io.StringIO(samples_df_json))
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


def footer() -> dbc.Row:
    """define a footer to appear in the app which shows the version"""
    return dbc.Row(
        dbc.Col(
            html.Div(
                children=html.Div(
                    className="position-absolute bottom-0 end-0 fs-5",
                    children="Version 0.7.2",
                ),
            ),
        )
    )


def get_sidebar(prefix, df):
    """create a sidebar with the prefix used for id"""
    if df is None:
        min_date_allowed = None
        max_date_allowed = None
        start_date = None
        end_date = None
    else:
        min_date_allowed = df["date"].min()
        max_date_allowed = df["date"].max()
        start_date = df["date"].min()
        end_date = df["date"].max()
    return [
        html.H3("Filters"),
        dcc.DatePickerRange(
            id=f"{prefix}_date_picker",
            className="my-3 mx-0 px-0",
            min_date_allowed=min_date_allowed,
            max_date_allowed=max_date_allowed,
            start_date=start_date,
            end_date=end_date,
            display_format="D/M/YYYY",
        ),
        html.Button(
            "Reset filters",
            id=f"{prefix}_reset_filters",
            className="my-3",
            n_clicks=0,
        ),
    ]


def update_a_samples_table(df_json, site_name, start_date, end_date):
    """define what happens when the samples data is changed"""
    if df_json is None:
        return [], []
    df = pd.read_json(io.StringIO(df_json))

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


def update_species_data(species_df_json, site_name, samples_df_json):
    """define what happens when the demo species data is changed"""
    if species_df_json is None:
        return [], []
    df = pd.read_json(io.StringIO(species_df_json))

    if site_name != "":
        # we want to create a table whose columns are made up of columns which are
        # not sample columns as well as sample columns that are associated with the
        # given site
        this_samples_df = pd.read_json(io.StringIO(samples_df_json))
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


def different_species_in_sample(sample, df):
    """given a species data frame and a location return the number of different
    species there"""
    return len(df[pd.to_numeric(df[sample], errors="coerce").fillna(0).gt(0)])


def add_reads_to_samples(samples_df_json, species_df_json, species_selected=None):
    """add a reads column to the samples table"""
    if samples_df_json is None:
        return None

    if species_selected is None:
        species_selected = []

    if species_df_json is None:
        return samples_df_json

    # get the samples DataFrame and make sure we set the index which we will use later
    this_samples_df = pd.read_json(io.StringIO(samples_df_json))

    # if we already have a reads column don't worry
    if "reads" in this_samples_df.columns:
        this_samples_df.drop(columns=["reads"], inplace=True)

    # get the species DataFrame
    this_species_df = pd.read_json(io.StringIO(species_df_json))

    # if there were species selected just get them
    if len(species_selected) > 0:
        this_species_df = this_species_df.take(species_selected)

    # fine the list of columns we will use from the species table to match the samples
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
    # cap the reads to 100000
    this_samples_df.loc[this_samples_df["reads"] > 100000, "reads"] = 100000

    # apply a logarithm to the reads
    mask = this_samples_df["reads"] > 0
    this_samples_df.loc[mask, "log reads"] = this_samples_df[mask]["reads"].map(
        math.log10
    )
    return this_samples_df
