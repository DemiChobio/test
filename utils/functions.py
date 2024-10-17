"""define some functions to be used in other parts of the app"""

import base64
import io
import logging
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
from scope.global_vars import locations_csv, locations_df, species_csv, species_df

logger = logging.getLogger(__name__)

# define some paths to use
script_path = Path(__file__).parent.absolute()
data_path = script_path.parent / "data"


def update_date_column(df: pd.DataFrame) -> pd.DataFrame:
    """While moving a dataframe around it is necessary to reset the type of the date
    column"""
    df["date"] = pd.to_datetime(df["Collection date"], dayfirst=True)
    return df


def get_locations_df() -> pd.DataFrame:
    """return the location data frame generating if necessary"""
    global locations_df
    if locations_df is None:
        logger.debug("reading location data")
        locations_df = pd.read_csv(data_path / locations_csv)
        locations_df = longlat(locations_df)
    return locations_df


def get_locations_df_with_date() -> pd.DataFrame:
    """return a version of the locations data frame with a date column"""
    df = get_locations_df()
    update_date_column(df)
    return df


def get_species_df() -> pd.DataFrame:
    """return the data frame generating if necessary"""
    global species_df
    if species_df is None:
        logger.debug("reading second location data")
        species_df = pd.read_csv(data_path / species_csv)
        # drop columns which are completely empty
        species_df.dropna(how="all", axis=1, inplace=True)
        # drop the first row as its a label
        species_df.drop(0, inplace=True)
    return species_df


def figure_from_df(this_df_json, this_species_df_json=None) -> Figure:
    """generate a figure from a data frame"""
    if this_df_json is None:
        fig = px.scatter_mapbox(
            pd.DataFrame(columns=["Latitude", "Longitude"]),
            lat="Latitude",
            lon="Longitude",
            # show Australia by default
            center={"lat": -25.2744, "lon": 133.7751},
            zoom=2,
        )
    else:
        this_df = pd.read_json(io.StringIO(this_df_json))
        fig = px.scatter_mapbox(
            this_df,
            lat="Latitude",
            lon="Longitude",
            hover_name="SEQID",
            hover_data="Site name",
            custom_data="SEQID",
        )
        if this_species_df_json is not None:
            this_species_df = pd.read_json(io.StringIO(this_species_df_json))
            this_df["species_count"] = this_df["SEQID"].apply(
                count_species_at_location, args=(this_species_df)
            )
            fig.update_layout(size="species_count")
        fig.update_layout(clickmode="event+select")
    fig.update_layout(mapbox_style="open-street-map")
    return fig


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


def get_location_columns(df):
    """get the columns from a species table which are the locations"""
    location_cols = [col for col in df.columns if col.startswith("SE")]
    return location_cols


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

    # tests for locations data
    if "Collection date" in uploaded_columns:
        # try converting the Collection date column
        try:
            update_date_column(df_upload)
        except (ParseError, ValueError) as e:
            raise ValueError("Problem with Collection date data") from e

        # try processing coordinates
        try:
            df_upload = longlat(df_upload)
        except (ValueError, TypeError) as e:
            raise ValueError("Problem processing coordinates") from e
    else:
        # make sure there is at least one location
        location_cols = get_location_columns(df_upload)
        if len(location_cols) == 0:
            raise ValueError("No location columns found. Must start with 'SE'.")
    return df_upload


def footer() -> dbc.Row:
    """define a footer to appear in the app which shows the version"""
    return dbc.Row(
        dbc.Col(
            html.Div(
                children=html.Div(
                    className="position-absolute bottom-0 end-0 fs-5",
                    children="Version 0.5.0",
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


def update_a_locations_table(df_json, seqid, start_date, end_date):
    """define what happens when the locations data is changed"""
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

    # filter by location if given
    if seqid != "":
        df = df[df["SEQID"] == seqid]

    return columns_from_df(df), records_from_df(df)


def update_species_data(df_json, seqid):
    """define what happens when the demo species data is changed"""
    if df_json is None:
        return [], []
    df = pd.read_json(io.StringIO(df_json))

    if seqid != "":
        col = ["Species", "Fish code", "GB Accession", seqid]
        df = pd.DataFrame(df, columns=col)

    return columns_from_df(df), records_from_df(df)


def count_species_at_location(location, df):
    """given a species data frame and a location return the number of different
    species there"""
    return len(
        df[location][pd.to_numeric(df[location], errors="coerce").notnull().gt(0)]
    )
