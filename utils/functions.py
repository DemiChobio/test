"""define some functions to be used in other parts of the app"""

import base64
import datetime
import io
import logging
from pathlib import Path
from typing import Any, List
from venv import logger

import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import dash_table, dcc, html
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
    return species_df


def figure_from_df(this_df) -> Figure:
    """generate a figure from a data frame"""
    fig = px.scatter_mapbox(
        this_df,
        lat="Latitude",
        lon="Longitude",
        hover_name="SEQID",
        hover_data="Site name",
        custom_data="SEQID",
    )
    fig.update_layout(mapbox_style="open-street-map")
    fig.update_layout(clickmode="event+select")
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
        print(f"Couldn't convert '{coord}': {e}")
        return None


# def function for long/lat data
def longlat(this_df) -> pd.DataFrame:
    """create the latitude and longitude columns"""
    this_df["Latitude"] = this_df["Latitude"].apply(process_coords)
    # Remove any rows with invalid lat/lon values
    this_df = this_df.dropna(subset=["Latitude", "Longitude"])
    # Assuming your data frame name is df and column name is "lon"
    this_df["Longitude"] = this_df["Longitude"].apply(
        lambda x: float(x.rstrip("E")) if isinstance(x, str) else x
    )
    this_df["Latitude"] = this_df["Latitude"].apply(
        lambda x: float(x.rstrip("E")) if isinstance(x, str) else x
    )
    return this_df


# def for upload file
def parse_contents(contents, filename, date) -> html.Div:
    """parse the contents of an uploaded file"""
    logger.debug("Parsing input contents")

    content_string = contents.split(",")[1]

    decoded = base64.b64decode(content_string)
    try:
        if "csv" in filename:
            # Assume that the user uploaded a CSV file
            df_upload = pd.read_csv(io.StringIO(decoded.decode("utf-8")))
        elif "xls" in filename:
            # Assume that the user uploaded an excel file
            df_upload = pd.read_excel(io.BytesIO(decoded))
    except OSError as e:
        print(e)
        return html.Div(["There was an error processing this file."])

    return_value = html.Div(
        children=[
            html.H5(filename),
            html.H6(datetime.datetime.fromtimestamp(date)),
            dash_table.DataTable(
                df_upload.to_dict("records"),
                # [{"name": i, "id": i} for i in df.columns],
                page_size=5,
            ),
        ]
    )

    # only include a map if there is a SEQID column
    if "SEQID" in df_upload.columns:
        return_value.children.append(
            dcc.Graph(
                id="map-graph_upload",
                figure=px.scatter_mapbox(
                    df_upload,
                    lat="Latitude",
                    lon="Longitude",
                    hover_name="SEQID",
                    zoom=3,
                    height=600,
                    mapbox_style="open-street-map",
                ),
            ),
        )
    return return_value


def footer() -> dbc.Row:
    """define a footer to appear in the app which shows the version"""
    return dbc.Row(
        dbc.Col(
            html.Footer(
                className="footer",
                children=html.Div(
                    className="float-right",
                    children="Version 0.2.6",
                ),
            ),
        )
    )
