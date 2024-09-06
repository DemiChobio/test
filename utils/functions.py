"""define some functions to be used in other parts of the app"""

import logging
from pathlib import Path
from typing import Any, List
from venv import logger

import pandas as pd
import plotly.express as px
from plotly.graph_objs._figure import Figure

# pylint: disable=unused-import
from scope.global_vars import df, meta_df

logger = logging.getLogger(__name__)
# define some paths to use
script_path = Path(__file__).parent.absolute()
data_path = script_path.parent / "data"


def get_df() -> pd.DataFrame:
    """return the data frame generating if necessary"""
    global df
    if df is None:
        logger.debug("reading sample data")
        df = pd.read_csv(data_path / "metadata.csv")
        df = longlat(df)
    return df


def get_meta_df() -> pd.DataFrame:
    """return the data frame generating if necessary"""
    global meta_df
    if meta_df is None:
        logger.debug("reading second sample data")
        meta_df = pd.read_csv(data_path / "sample.csv")
    return meta_df


def figure_from_df(this_df) -> Figure:
    """generate a figure from a data frame"""
    fig = px.scatter_mapbox(
        this_df, lat="Latitude", lon="Longitude", hover_name="SEQID", zoom=3
    )
    # Update traces with 'customdata'
    fig.update_traces(customdata=this_df["SEQID"])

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
