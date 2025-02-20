# pylint: disable=no-member
"""callbacks used for the demo page of the TES app"""
import logging
from typing import Any

from dash import ctx, dcc
from dash.dependencies import Input, Output, State
from dash.exceptions import PreventUpdate

from callbacks.callback_manager import CallbackManager
from project.map import samples_map
from project.samples import (
    add_reads_to_samples,
    get_samples_df,
    samples_df_from_json,
    update_a_samples_table,
    update_date_column,
)
from project.species import get_species_df, update_species_data

cbmanager = CallbackManager()
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
# -------------------------------------------
# 2. Callbacks
# -------------------------------------------


# update dates
@cbmanager.callback(
    Output("demo_start_date", "data"),
    Output("demo_end_date", "data"),
    Output("demo_date_picker", "min_date_allowed"),
    Output("demo_date_picker", "max_date_allowed"),
    # use demo reset filters here because it is in the same part as the date picker
    Input("demo_reset_filters", "n_clicks"),
    Input("demo_samples", "modified_timestamp"),
    State("demo_samples", "data"),
)
def initialise_demo_dates(_n_clicks, _samples_timestamp, samples_df_json):
    """Initialise the data picker based on the demo samples data"""
    df = samples_df_from_json(samples_df_json)
    update_date_column(df)
    start_date = df["date"].min()
    end_date = df["date"].max()
    return start_date, end_date, start_date, end_date


@cbmanager.callback(
    Output("demo_date_picker", "start_date"),
    Output("demo_date_picker", "end_date"),
    Input("demo_start_date", "data"),
    Input("demo_end_date", "data"),
)
def update_dates(start_date, end_date):
    """update the date picker from the stored data"""
    return start_date, end_date


# update demo samples table
@cbmanager.callback(
    Output("demo_samples_table", "columns"),
    Output("demo_samples_table", "data"),
    Input("demo_date_picker", "start_date"),
    Input("demo_date_picker", "end_date"),
    Input("demo_samples", "modified_timestamp"),
    Input("demo_site_selected", "modified_timestamp"),
    State("demo_samples", "data"),
    State("demo_site_selected", "data"),
)
def update_demo_samples_table(
    start_date,
    end_date,
    _Locations_timestamp,
    _samples_selected_timestamp,
    df_json,
    site_name,
):
    """define what happens when the demo samples data is changed"""
    return update_a_samples_table(df_json, site_name, start_date, end_date)


# update demo map
@cbmanager.callback(
    Output("demo_map_graph", "figure"),
    Input("demo_samples", "modified_timestamp"),
    Input("demo_species", "modified_timestamp"),
    # use demo reset clicks here because it in the same part as the demo map graph
    Input("demo_reset_clicks", "modified_timestamp"),
    State("demo_samples", "data"),
    State("demo_species", "data"),
    State("demo_reset_clicks", "data"),
)
def update_demo_map_graph(
    _samples_timestamp,
    _species_timestamp,
    _reset_clicks_timestamp,
    df_samples_json,
    df_species_json,
    _reset_clicks,
):
    """define what happens to the demo map when the demo samples data is changed"""
    df_samples_with_reads = add_reads_to_samples(df_samples_json, df_species_json)
    return samples_map(df_samples_with_reads, df_species_json)


# update the demo species table
@cbmanager.callback(
    Output("demo_species_table", "columns"),
    Output("demo_species_table", "data"),
    Input("demo_species", "modified_timestamp"),
    Input("demo_site_selected", "modified_timestamp"),
    Input("demo_samples", "modified_timestamp"),
    State("demo_species", "data"),
    State("demo_site_selected", "data"),
    State("demo_samples", "data"),
)
def update_demo_species_data(
    _species_timestamp,
    _site_selected_timestamp,
    _samples_timestamp,
    species_df_json,
    site_name,
    samples_df_json,
):
    """define what happens when the demo species data is changed"""
    return update_species_data(species_df_json, site_name, samples_df_json)


# update demo filters
@cbmanager.callback(
    Output("demo_site_selected", "data"),
    Input("demo_map_graph", "clickData"),
    Input("demo_reset_clicks", "modified_timestamp"),
    State("demo_reset_clicks", "data"),
    prevent_initial_call=True,
)
def display_demo_click_data_sample(clickData, _timestamp, n_clicks) -> Any:
    """define what happens when the map on the demo page is clicked"""
    logger.debug("demo reset clicks %s", n_clicks)
    logger.debug("click data %s", clickData)
    if ctx.triggered_id == "demo_map_graph":
        return clickData["points"][0]["customdata"][0]
    return ""


# update demo reset clicks
@cbmanager.callback(
    Output("demo_reset_clicks", "data"), Input("demo_reset_filters", "n_clicks")
)
def demo_reset_pressed(n_clicks):
    """deal with the reset button being pressed"""
    return n_clicks


# implement download button for sample table
@cbmanager.callback(
    Output("download_samples", "data"),
    Input("btn_download_samples", "n_clicks"),
    prevent_initial_call=True,
)
def download_samples_pressed(n_clicks) -> Any:
    """download the demo data into an Excel workbook"""
    if n_clicks == 0:
        raise PreventUpdate
    df = get_samples_df().drop("date", axis=1)

    return dcc.send_data_frame(df.to_csv, "samples_demo.csv", index=False)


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
