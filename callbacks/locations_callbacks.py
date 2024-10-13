# pylint: disable=no-member
"""callbacks used for the locations page of the TES app"""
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
    parse_contents,
    update_a_locations_table,
    update_date_column,
    update_species_data,
)

cbmanager = CallbackManager()
logger = logging.getLogger(__name__)
# -------------------------------------------
# 2. Callbacks
# -------------------------------------------


# update locations page locations table
@cbmanager.callback(
    Output("locations_locations_table", "columns"),
    Output("locations_locations_table", "data"),
    Input("location_selected", "data"),
    Input("locations_date_picker", "start_date"),
    Input("locations_date_picker", "end_date"),
    Input("locations", "modified_timestamp"),
    State("locations", "data"),
)
def update_locations_locations_table(seqid, start_date, end_date, _timestamp, df_json):
    """define what happens when the demo locations data is changed"""
    return update_a_locations_table(df_json, seqid, start_date, end_date)


# update locations page map
@cbmanager.callback(
    Output("locations_map_graph", "figure"),
    Input("locations", "modified_timestamp"),
    State("locations", "data"),
)
def update_locations_map_graph(_timestamp, df_json):
    """define what happens to the locations map when the demo locations data is changed"""
    if df_json is None:
        raise PreventUpdate
    df = pd.read_json(io.StringIO(df_json))
    return figure_from_df(df)


# update the species table on the locations page
@cbmanager.callback(
    Output("locations_species_table", "columns"),
    Output("locations_species_table", "data"),
    Input("location_selected", "data"),
    Input("species", "modified_timestamp"),
    State("species", "data"),
    prevent_initial_call=True,
)
def update_locations_species_data(seqid, _timestamp, df_json):
    """define what happens when the demo species data is changed"""
    if df_json is None:
        raise PreventUpdate
    return update_species_data(df_json, seqid)


# update locations page filters
@cbmanager.callback(
    Output("location_selected", "data"),
    Output("locations_date_picker", "start_date"),
    Output("locations_date_picker", "end_date"),
    Input("locations_map_graph", "clickData"),
    Input("locations_reset_clicks", "modified_timestamp"),
    Input("locations_temp", "modified_timestamp"),
    State("locations_reset_clicks", "data"),
    State("locations_date_picker", "start_date"),
    State("locations_date_picker", "end_date"),
    State("locations_temp", "data"),
    prevent_initial_call=True,
)
def display_locations_click_data_location(
    clickData,
    _locations_reset_clicks_timestamp,
    _locations_temp_timestamp,
    _n_clicks,
    start_date,
    end_date,
    locations_temp_df_json,
) -> Any:
    """define what happens when the map on the demo page is clicked"""
    if clickData is None and locations_temp_df_json is None:
        raise PreventUpdate
    if ctx.triggered_id == "locations_map_graph":
        return clickData["points"][0]["customdata"][0], start_date, end_date
    location_df = update_date_column(pd.read_json(io.StringIO(locations_temp_df_json)))
    return (
        "",
        location_df["date"].min(),
        location_df["date"].max(),
    )


# update locations page reset clicks
@cbmanager.callback(
    Output("locations_reset_clicks", "data"),
    Input("locations_reset_filters", "n_clicks"),
)
def locations_reset_pressed(n_clicks):
    """deal with the reset button being pressed"""
    return n_clicks


# update temporary locations data
@cbmanager.callback(
    Output("locations_temp", "data"),
    Input("locations", "modified_timestamp"),
    State("locations", "data"),
)
def update_locations_temp(_timestamp, locations):
    """update temporary locations data"""
    return locations


# implement locations data upload
@cbmanager.callback(
    Output("locations", "data"),
    Input("upload-locations-data", "contents"),
    State("upload-locations-data", "filename"),
    prevent_initial_call=True,
)
def upload_locations_data(contents, name):
    """update the output page"""
    logger.debug("File upload triggered")
    if contents is None:
        raise PreventUpdate
    logger.debug("File uploaded")
    return parse_contents(contents, name).to_json()


# implement species data upload
@cbmanager.callback(
    Output("species", "data"),
    Input("upload-species-data", "contents"),
    State("upload-species-data", "filename"),
    prevent_initial_call=True,
)
def upload_species_data(contents, name):
    """update the output page"""
    logger.debug("File upload triggered")
    if contents is None:
        raise PreventUpdate
    logger.debug("File uploaded")
    return parse_contents(contents, name).to_json()
