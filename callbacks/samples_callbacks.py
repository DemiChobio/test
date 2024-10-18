# pylint: disable=no-member
"""callbacks used for the samples page of the TES app"""
import io
import logging
from typing import Any

import pandas as pd
from dash import ctx, no_update
from dash.dependencies import Input, Output, State
from dash.exceptions import PreventUpdate

from callbacks.callback_manager import CallbackManager
from scope.global_vars import samples_columns, species_columns
from utils.functions import (
    figure_from_df,
    parse_contents,
    update_a_samples_table,
    update_date_column,
    update_species_data,
)

cbmanager = CallbackManager()
logger = logging.getLogger(__name__)
# -------------------------------------------
# 2. Callbacks
# -------------------------------------------


# update samples page samples table
@cbmanager.callback(
    Output("samples_samples_table", "columns"),
    Output("samples_samples_table", "data"),
    Input("sample_selected", "data"),
    Input("samples_date_picker", "start_date"),
    Input("samples_date_picker", "end_date"),
    Input("samples", "modified_timestamp"),
    State("samples", "data"),
)
def update_samples_samples_table(sample_id, start_date, end_date, _timestamp, df_json):
    """define what happens when the demo samples data is changed"""
    return update_a_samples_table(df_json, sample_id, start_date, end_date)


# update samples page map
@cbmanager.callback(
    Output("samples_map_graph", "figure"),
    Input("samples", "modified_timestamp"),
    State("samples", "data"),
)
def update_samples_map_graph(_timestamp, df_json):
    """define what happens to the samples map when the demo samples data is changed"""
    return figure_from_df(df_json)


# update the species table on the samples page
@cbmanager.callback(
    Output("samples_species_table", "columns"),
    Output("samples_species_table", "data"),
    Input("sample_selected", "data"),
    Input("species", "modified_timestamp"),
    State("species", "data"),
    prevent_initial_call=True,
)
def update_samples_species_data(sample_id, _timestamp, df_json):
    """define what happens when the demo species data is changed"""
    return update_species_data(df_json, sample_id)


# update samples page filters
@cbmanager.callback(
    Output("sample_selected", "data"),
    Output("samples_date_picker", "start_date"),
    Output("samples_date_picker", "end_date"),
    Input("samples_map_graph", "clickData"),
    Input("samples_reset_clicks", "modified_timestamp"),
    Input("samples_temp", "modified_timestamp"),
    State("samples_reset_clicks", "data"),
    State("samples_date_picker", "start_date"),
    State("samples_date_picker", "end_date"),
    State("samples_temp", "data"),
    prevent_initial_call=True,
)
def display_samples_click_data_sample(
    clickData,
    _samples_reset_clicks_timestamp,
    _samples_temp_timestamp,
    _n_clicks,
    start_date,
    end_date,
    samples_temp_df_json,
) -> Any:
    """define what happens when the map on the demo page is clicked"""
    if clickData is None and samples_temp_df_json is None:
        raise PreventUpdate
    if ctx.triggered_id == "samples_map_graph":
        return (
            clickData["points"][0]["customdata"][0],
            start_date,
            end_date,
        )
    sample_df = update_date_column(pd.read_json(io.StringIO(samples_temp_df_json)))
    return (
        "",
        sample_df["date"].min(),
        sample_df["date"].max(),
    )


# update samples page reset clicks
@cbmanager.callback(
    Output("samples_reset_clicks", "data"),
    Input("samples_reset_filters", "n_clicks"),
)
def samples_reset_pressed(n_clicks):
    """deal with the reset button being pressed"""
    return n_clicks


# update temporary samples data
@cbmanager.callback(
    Output("samples_temp", "data"),
    Input("samples", "modified_timestamp"),
    State("samples", "data"),
)
def update_samples_temp(_timestamp, samples):
    """update temporary samples data"""
    return samples


# implement samples data upload
@cbmanager.callback(
    Output("samples", "data"),
    Output("species", "data"),
    Output("samples", "clear_data"),
    Output("species", "clear_data"),
    Output("samples_clear_data", "n_clicks"),
    Output("samples_alert", "is_open"),
    Output("samples_alert", "children"),
    Input("upload-samples-data", "contents"),
    Input("upload-species-data", "contents"),
    Input("samples_clear_data_clicks", "modified_timestamp"),
    State("upload-samples-data", "filename"),
    State("upload-species-data", "filename"),
    State("samples_clear_data_clicks", "data"),
    prevent_initial_call=True,
)
def upload_samples_n_species_data(
    samples_contents,
    species_contents,
    _timestamp,
    samples_name,
    species_name,
    n_clicks,
):
    """update the output page"""
    try:
        if (
            ctx.triggered_id == "upload-samples-data"
            and samples_contents is not None
        ):
            logger.debug("upload samples")
            return (
                parse_contents(
                    samples_contents, samples_name, samples_columns
                ).to_json(),
                no_update,
                False,
                False,
                no_update,
                no_update,
                no_update,
            )
        if ctx.triggered_id == "upload-species-data" and species_contents is not None:
            logger.debug("upload species")
            return (
                no_update,
                parse_contents(
                    species_contents, species_name, species_columns
                ).to_json(),
                False,
                False,
                no_update,
                no_update,
                no_update,
            )
    except (ValueError, IOError) as e:
        return no_update, no_update, no_update, no_update, no_update, True, str(e)
    if (
        ctx.triggered_id == "samples_clear_data_clicks"
        and n_clicks is not None
        and n_clicks > 0
    ):
        logger.debug("clear data n_clicks: %s", n_clicks)
        return no_update, no_update, True, True, 0, no_update, no_update
    raise PreventUpdate


@cbmanager.callback(
    Output("samples_clear_data_clicks", "data"),
    Input("samples_clear_data", "n_clicks"),
    prevent_initial_call=True,
)
def update_samples_clear_data_clicks(n_clicks):
    """update the temporary samples clear data clicks variable"""
    logger.debug("update samples clear data clicks %s", n_clicks)
    return n_clicks
