##
# @file plotly_example_callback.py
# @brief Plotly example callback
# Example dash callback that responsively produce a plotly figure.
#
# @section plotly_callback_dependencies Libraries/Modules
# @subsection plotly_callback_py Python imports
# - pandas
# - numpy
# - datetime
# @subsection plotly_callback_plotly Plotly dash imports
# - dash
# - dash.dependencies
# - dash.exceptions
# @subsection plotly_callback_local Local imports
# - utils.plotly_figs (\link plotly_figs.py \endlink)
# - scope.global_vars (\link global_vars.py \endlink)
# - callbacks.callback_manager (\link callback_manager.py \endlink)
#
# @section Plotly figure callbacks
# @subsection plotly_callback_fig_1 Example plot callback
# Returns example plotly figure.
#
# @section navbar_callback_author Author(s)
# - Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Date: 18/06/2024
# - Last updated by: Louise Ord
# - Last update date: 18/06/2024
#
# Copyright (c) 2024 CSIRO

# -------------------------------------------
# 1. Libraries
# -------------------------------------------

from io import StringIO
from pathlib import Path

import pandas as pd
import plotly.express as px
from dash.dependencies import Input, Output
from plotly.graph_objs._figure import Figure

from callbacks.callback_manager import CallbackManager
from utils.functions import longlat

cbmanager = CallbackManager()

# -------------------------------------------
# 2. Callbacks
# -------------------------------------------

# define some paths to use
script_path = Path(__file__).parent.absolute()
data_path = script_path.parent / "data"


# load data at start
@cbmanager.callback(Output("df", "data"), Input("top-height", "data"))
def get_sample_data(_style):
    """get the sample data"""
    return pd.read_csv(data_path / "metadata.csv").to_json()


@cbmanager.callback(Output("meta_df", "data"), Input("main_div", "style"))
def get_second_data(_style) -> pd.DataFrame:
    """get the other data set"""
    return pd.read_csv(data_path / "sample.csv").to_json()


@cbmanager.callback(
    Output("map-graph", "figure"),
    Output("table1", "columns"),
    Output("table1", "data"),
    Input("df", "data"),
)
def update_data(df_json):
    """define what happens when the main input data is changed"""
    df = pd.read_json(StringIO(df_json))

    # Initialize your figure as before without 'customdata'
    fig = figure_from_df(df)
    # pylint: disable=no-member
    columns = [{"name": i, "id": i} for i in df.columns]
    # pylint: disable=no-member
    records = df.to_dict("records")
    return fig, columns, records


def figure_from_df(df) -> Figure:
    """generate a figure from a data frame"""
    fig = px.scatter_mapbox(
        longlat(df), lat="Latitude", lon="Longitude", hover_name="SEQID", zoom=3
    )
    # Update traces with 'customdata'
    fig.update_traces(customdata=df["SEQID"])

    fig.update_layout(mapbox_style="open-street-map")
    fig.update_layout(clickmode="event+select")
    return fig


@cbmanager.callback(
    Output("table2", "columns"), Output("table2", "data"), Input("meta_df", "data")
)
def update_table2(meta_df_json):
    """define how table2 is updated when its data changes"""
    meta_df = pd.read_json(StringIO(meta_df_json))
    # pylint: disable=no-member
    return [{"name": i, "id": i} for i in meta_df.columns], meta_df.to_dict("records")


@cbmanager.callback(
    Output("data_table", "columns"), Output("data_table", "data"), Input("df", "data")
)
def update_data_table(df_json):
    """update the table on the data page"""
    df = pd.read_json(StringIO(df_json))
    # pylint: disable=no-member
    columns = [{"name": i, "id": i} for i in df.columns]
    # pylint: disable=no-member
    records = df.to_dict("records")
    return columns, records


@cbmanager.callback(Output("map-page-graph", "figure"), Input("df", "data"))
def update_map_page(df_json) -> Figure:
    """update the map page map"""
    df = pd.read_json(StringIO(df_json))
    return figure_from_df(df)
