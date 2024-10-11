# pylint: disable=no-member
"""callbacks used for the demo page of the TES app"""
import io
import logging
from typing import Any

import pandas as pd
from dash import ctx, dcc
from dash.dependencies import Input, Output, State
from dash.exceptions import PreventUpdate

from callbacks.callback_manager import CallbackManager
from utils.functions import (
    figure_from_df,
    get_locations_df,
    get_locations_df_with_date,
    get_species_df,
    update_a_locations_table,
    update_species_data,
)

cbmanager = CallbackManager()
logger = logging.getLogger(__name__)
# -------------------------------------------
# 2. Callbacks
# -------------------------------------------


# update demo locations table
@cbmanager.callback(
    Output("demo_locations_table", "columns"),
    Output("demo_locations_table", "data"),
    Input("demo_date_picker", "start_date"),
    Input("demo_date_picker", "end_date"),
    Input("demo_locations", "modified_timestamp"),
    Input("demo_location_selected", "modified_timestamp"),
    State("demo_locations", "data"),
    State("demo_location_selected", "data"),
)
def update_demo_locations_table(
    start_date,
    end_date,
    _Locations_timestamp,
    _locations_selected_timestamp,
    df_json,
    seqid,
):
    """define what happens when the demo locations data is changed"""
    return update_a_locations_table(df_json, seqid, start_date, end_date)


# update demo map
@cbmanager.callback(
    Output("demo_map_graph", "figure"),
    Input("demo_locations", "data"),
)
def update_demo_map_graph(df_json):
    """define what happens to the demo map when the demo locations data is changed"""
    df = pd.read_json(io.StringIO(df_json))
    return figure_from_df(df)


# update the demo species table
@cbmanager.callback(
    Output("demo_species_table", "columns"),
    Output("demo_species_table", "data"),
    Input("demo_species", "data"),
    Input("demo_location_selected", "data"),
)
def update_demo_species_data(df_json, seqid):
    """define what happens when the demo species data is changed"""
    return update_species_data(df_json, seqid)


# update demo filters
@cbmanager.callback(
    Output("demo_location_selected", "data"),
    Output("demo_date_picker", "start_date"),
    Output("demo_date_picker", "end_date"),
    Input("demo_map_graph", "clickData"),
    Input("demo_reset_clicks", "modified_timestamp"),
    State("demo_reset_clicks", "data"),
    State("demo_date_picker", "start_date"),
    State("demo_date_picker", "end_date"),
    prevent_initial_call=True,
)
def display_demo_click_data_location(
    clickData, _timestamp, _n_clicks, start_date, end_date
) -> Any:
    """define what happens when the map on the demo page is clicked"""
    if clickData is None:
        raise PreventUpdate
    if ctx.triggered_id == "demo_map_graph":
        return clickData["points"][0]["customdata"][0], start_date, end_date
    return (
        "",
        get_locations_df_with_date()["date"].min(),
        get_locations_df_with_date()["date"].max(),
    )


# update demo reset clicks
@cbmanager.callback(
    Output("demo_reset_clicks", "data"), Input("demo_reset_filters", "n_clicks")
)
def demo_reset_pressed(n_clicks):
    """deal with the reset button being pressed"""
    return n_clicks


# implement download button for location table
@cbmanager.callback(
    Output("download_locations", "data"),
    Input("btn_download_locations", "n_clicks"),
    prevent_initial_call=True,
)
def download_locations_pressed(n_clicks) -> Any:
    """download the demo data into an Excel workbook"""
    if n_clicks == 0:
        raise PreventUpdate
    df = get_locations_df().drop("date", axis=1)

    return dcc.send_data_frame(df.to_csv, "locations_demo.csv", index=False)


# implement download button for species table
@cbmanager.callback(
    Output("download_species", "data"),
    Input("btn_download_species", "n_clicks"),
    prevent_initial_call=True,
)
def download_species_pressed(n_clicks) -> Any:
    """download the demo data into an Excel workbook"""
    if n_clicks == 0:
        raise PreventUpdate
    df = get_species_df()

    return dcc.send_data_frame(df.to_csv, "species_demo.csv", index=False)
