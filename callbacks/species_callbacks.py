# pylint: disable=no-member
"""callbacks used for the species page of the TES app"""
import io
import logging
from typing import Any

import pandas as pd
from dash import ctx, no_update
from dash.dependencies import Input, Output, State
from dash.exceptions import PreventUpdate

from callbacks.callback_manager import CallbackManager
from utils.functions import (
    figure_from_df,
    update_a_locations_table,
    update_date_column,
    update_species_data,
)

cbmanager = CallbackManager()
logger = logging.getLogger(__name__)
# -------------------------------------------
# 2. Callbacks
# -------------------------------------------


# update the species page locations table
@cbmanager.callback(
    Output("species_locations_table", "columns"),
    Output("species_locations_table", "data"),
    Input("species_date_picker", "start_date"),
    Input("species_date_picker", "end_date"),
    Input("species_locations_filtered", "modified_timestamp"),
    State("species_locations_filtered", "data"),
)
def update_species_locations_table(start_date, end_date, _timestamp, df_json):
    """define what happens when the demo locations data is changed"""
    return update_a_locations_table(df_json, "", start_date, end_date)


# update the species page map
@cbmanager.callback(
    Output("species_map_graph", "figure"),
    Input("species_locations_filtered", "modified_timestamp"),
    State("species_locations_filtered", "data"),
)
def update_species_map_graph(_timestamp, df_json):
    """define what happens to the locations map when the demo locations data is changed"""
    return figure_from_df(df_json)


# update the filtered version of the species page locations table
@cbmanager.callback(
    Output("species_locations_filtered", "data"),
    Input("locations", "modified_timestamp"),
    Input("species_selected", "modified_timestamp"),
    State("locations", "data"),
    State("species_selected", "data"),
    State("species", "data"),
)
def update_species_locations_filtered(
    _locations_timestamp,
    _species_selected_timestamp,
    locations_df_json,
    species_selected,
    species_df_json,
):
    """define what happens to the species map when the demo locations data is changed"""
    if locations_df_json is None:
        raise PreventUpdate
    locations_df = pd.read_json(io.StringIO(locations_df_json))

    if len(species_selected) > 0:
        # if there are selected species filter according to them
        species_df = pd.read_json(io.StringIO(species_df_json))

        # get just the location columns
        location_cols = [col for col in species_df.columns if col.startswith("SE")]
        matching_locations = set()

        for row in species_selected:
            species_row = species_df.iloc[[row]]

            # get the locations above the threshold
            new_df = pd.DataFrame(species_row, columns=location_cols)
            matching_locations.update(
                list(new_df.loc[:, new_df.astype(int).gt(0).any()].columns)
            )
        locations_df = locations_df[locations_df["SEQID"].isin(matching_locations)]

    return locations_df.to_json()


# update the species table on the species page
@cbmanager.callback(
    Output("species_species_table", "columns"),
    Output("species_species_table", "data"),
    Input("location_selected", "data"),
    Input("species", "modified_timestamp"),
    State("species", "data"),
    prevent_initial_call=True,
)
def update_species_species_data(seqid, _timestamp, df_json):
    """define what happens when the demo species data is changed"""
    if df_json is None:
        raise PreventUpdate
    return update_species_data(df_json, seqid)


@cbmanager.callback(
    Output("species_species_table_parent", "style"),
    Input("species", "modified_timestamp"),
    State("species", "data"),
)
def hide_species_data(_timestamp, df_json):
    """hide the species data table if the data is empty"""
    if df_json is None:
        return {"display": "none"}
    return {"display": "flex"}


# update the species page filters
@cbmanager.callback(
    Output("species_date_picker", "start_date"),
    Output("species_date_picker", "end_date"),
    Input("species_reset_clicks", "modified_timestamp"),
    Input("species_locations_filtered", "modified_timestamp"),
    State("species_reset_clicks", "data"),
    State("species_locations_filtered", "data"),
    prevent_initial_call=True,
)
def display_species_locations(
    _species_reset_clicks_timestamp,
    _species_locations_filtered_timestamp,
    _n_clicks,
    locations_temp_df_json,
) -> Any:
    """define what happens when the map on the demo page is clicked"""
    if locations_temp_df_json is None:
        raise PreventUpdate
    location_df = update_date_column(pd.read_json(io.StringIO(locations_temp_df_json)))
    return location_df["date"].min(), location_df["date"].max()


# update what species is selected on the species page species table
@cbmanager.callback(
    Output("species_selected", "data"),
    Input("species_species_table", "selected_rows"),
    Input("species_reset_clicks_temp", "modified_timestamp"),
    State("species_reset_clicks_temp", "data"),
    prevent_initial_call=True,
)
def display_click_data_species(selected_rows, _timestamp, _n_clicks):
    """define what happens to the species table when the map on the demo page is clicked"""
    if ctx.triggered_id == "species_species_table":
        return selected_rows
    return []


@cbmanager.callback(
    Output("species_reset_clicks", "data"),
    Input("species_reset_filters", "n_clicks"),
)
def update_species_reset_clicks(n_clicks):
    """use a temporary variable to support the callback chain"""
    return n_clicks


@cbmanager.callback(
    Output("species_reset_clicks_temp", "data"),
    Input("species_reset_clicks", "modified_timestamp"),
    State("species_reset_clicks", "data"),
)
def update_species_reset_clicks_temp(_time_stamp, n_clicks):
    """use a temporary variable to support the callback chain"""
    return n_clicks
