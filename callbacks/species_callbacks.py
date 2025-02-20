# pylint: disable=no-member
"""callbacks used for the species page of the TES app"""
import io
import logging

import pandas as pd
from dash import ctx, no_update
from dash.dependencies import Input, Output, State
from dash.exceptions import PreventUpdate

from callbacks.callback_manager import CallbackManager
from project.flavour import flavour
from project.map import species_map
from project.samples import (
    add_reads_to_samples,
    cap_reads_and_add_log,
    samples_df_from_json,
    update_a_samples_table,
    update_date_column,
)
from project.species import update_species_data

cbmanager = CallbackManager()
logger = logging.getLogger(__name__)
# -------------------------------------------
# 2. Callbacks
# -------------------------------------------


# update dates
@cbmanager.callback(
    Output("species_start_date", "data"),
    Output("species_end_date", "data"),
    Output("species_date_picker", "min_date_allowed"),
    Output("species_date_picker", "max_date_allowed"),
    # use demo reset filters here because it is in the same part as the date picker
    Input("species_reset_filters", "n_clicks"),
    Input("species_samples_filtered", "modified_timestamp"),
    State("species_samples_filtered", "data"),
)
def initialise_demo_dates(_n_clicks, _samples_timestamp, samples_df_json):
    """Initialise the data picker based on the samples data"""
    if samples_df_json is None:
        return no_update, no_update, no_update, no_update
    df = samples_df_from_json(samples_df_json)
    update_date_column(df)
    start_date = df["date"].min()
    end_date = df["date"].max()
    return start_date, end_date, start_date, end_date


@cbmanager.callback(
    Output("species_date_picker", "start_date"),
    Output("species_date_picker", "end_date"),
    Input("species_start_date", "data"),
    Input("species_end_date", "data"),
)
def update_dates(start_date, end_date):
    """update the date picker from the stored data"""
    return start_date, end_date


# update the species page samples table
@cbmanager.callback(
    Output("species_samples_table", "columns"),
    Output("species_samples_table", "data"),
    Input("species_date_picker", "start_date"),
    Input("species_date_picker", "end_date"),
    Input("species_samples_filtered", "modified_timestamp"),
    State("species_samples_filtered", "data"),
)
def update_species_samples_table(start_date, end_date, _timestamp, df_json):
    """define what happens when the demo samples data is changed"""
    return update_a_samples_table(df_json, "", start_date, end_date)


# update the species page map
@cbmanager.callback(
    Output("species_map_graph", "figure"),
    Input("species_samples_to_map", "modified_timestamp"),
    Input(flavour.species_data, "modified_timestamp"),
    Input("species_selected", "modified_timestamp"),
    State("species_samples_to_map", "data"),
    State(flavour.species_data, "data"),
    State("species_selected", "data"),
)
def update_species_map_graph(
    _samples_timestamp,
    _species_timestamp,
    _species_selected_timestamp,
    samples_df_json,
    species_df_json,
    species_selected,
):
    """define what happens to the samples map when the demo samples data is changed"""
    return species_map(samples_df_json, species_df_json, species_selected)


# update the filtered version of the species page samples table
@cbmanager.callback(
    Output("species_samples_filtered", "data"),
    Output("species_samples_to_map", "data"),
    Input(flavour.samples_data, "modified_timestamp"),
    Input("species_selected", "modified_timestamp"),
    State(flavour.samples_data, "data"),
    State("species_selected", "data"),
    State(flavour.species_data, "data"),
)
def update_species_samples_filtered(
    _samples_timestamp,
    _species_selected_timestamp,
    samples_df_json,
    species_selected,
    species_df_json,
):
    """define what happens to the species map when the demo samples data is changed"""
    if samples_df_json is None:
        return None, None

    samples_df_json = add_reads_to_samples(
        samples_df_json, species_df_json, species_selected
    )
    samples_df = pd.read_json(io.StringIO(samples_df_json), dtype={"Sample ID": str})
    if "reads" in samples_df.columns:
        samples_df_filtered = samples_df[samples_df["reads"] > 0]
    else:
        samples_df_filtered = samples_df
    samples_df = cap_reads_and_add_log(samples_df)

    return samples_df_filtered.to_json(), samples_df.to_json()


# update the species table on the species page
@cbmanager.callback(
    Output("species_species_table", "columns"),
    Output("species_species_table", "data"),
    Input("site_selected", "modified_timestamp"),
    Input(flavour.species_data, "modified_timestamp"),
    Input(flavour.samples_data, "modified_timestamp"),
    State("site_selected", "data"),
    State(flavour.species_data, "data"),
    State(flavour.samples_data, "data"),
    prevent_initial_call=True,
)
def update_species_species_data(
    _site_timestamp,
    _species_timestamp,
    _samples_timestamp,
    site_name,
    species_df_json,
    samples_df_json,
):
    """define what happens when the demo species data is changed"""
    if species_df_json is None:
        raise PreventUpdate
    return update_species_data(species_df_json, site_name, samples_df_json)


@cbmanager.callback(
    Output("species_species_table_parent", "style"),
    Input(flavour.species_data, "modified_timestamp"),
    State(flavour.species_data, "data"),
)
def hide_species_data(_timestamp, df_json):
    """hide the species data table if the data is empty"""
    if df_json is None:
        return {"display": "none"}
    return {"display": "flex"}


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
    Output("species_species_table", "selected_rows"),
    Input("species_reset_species", "n_clicks"),
    Input("species_show_all", "n_clicks"),
    State("species_species_table", "derived_virtual_data"),
)
def update_species_selection(_n_clicks_reset, _n_clicks_show, selected_rows):
    """update the species selection"""
    if ctx.triggered_id == "species_show_all":
        if selected_rows is None:
            return [[]]
        return list(range(len(selected_rows)))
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
