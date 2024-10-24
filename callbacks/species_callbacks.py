# pylint: disable=no-member
"""callbacks used for the species page of the TES app"""
import io
import logging
import math
from typing import Any

import pandas as pd
from dash import ctx
from dash.dependencies import Input, Output, State
from dash.exceptions import PreventUpdate

from callbacks.callback_manager import CallbackManager
from utils.functions import (
    figure_from_df,
    get_sample_columns,
    update_a_samples_table,
    update_date_column,
    update_species_data,
)

cbmanager = CallbackManager()
logger = logging.getLogger(__name__)
# -------------------------------------------
# 2. Callbacks
# -------------------------------------------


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
    Input("species", "modified_timestamp"),
    State("species_samples_to_map", "data"),
    State("species", "data"),
)
def update_species_map_graph(
    _samples_timestamp,
    _species_timestamp,
    samples_df_json,
    species_df_json,
):
    """define what happens to the samples map when the demo samples data is changed"""
    return figure_from_df(samples_df_json, species_df_json, False)


# update the filtered version of the species page samples table
@cbmanager.callback(
    Output("species_samples_filtered", "data"),
    Output("species_samples_to_map", "data"),
    Input("samples", "modified_timestamp"),
    Input("species_selected", "modified_timestamp"),
    State("samples", "data"),
    State("species_selected", "data"),
    State("species", "data"),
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
    samples_df = pd.read_json(io.StringIO(samples_df_json))
    samples_df_with_reads = samples_df.copy().set_index("Sample ID")

    # by default the reads column is full of zeroes
    samples_df_with_reads["reads"] = 0.0
    samples_df_with_reads["log reads"] = 0.0

    if len(species_selected) > 0:
        # if there are selected species filter according to them
        species_df = pd.read_json(io.StringIO(species_df_json))

        # get just the sample columns
        sample_cols = get_sample_columns(species_df, samples_df)
        matching_samples = set()

        for row in species_selected:
            species_row = species_df.iloc[[row]]

            # get of a row of the species reads converted to numbers and filling
            # non-numeric data with zeroes
            species_reads = (
                pd.DataFrame(species_row, columns=sample_cols)
                .apply(pd.to_numeric, errors="coerce")
                .fillna(0)
            )

            # update the list of matching samples to be used on int the samples table
            # on the species page
            matching_samples.update(
                list(
                    species_reads.loc[
                        :,
                        species_reads.gt(0).any(),
                    ].columns
                )
            )

            # update the reads column
            species_reads_col = species_reads.T.iloc[:, 0]
            samples_df_with_reads = samples_df_with_reads.join(species_reads_col)
            species = species_reads.index[0]
            samples_df_with_reads["reads"] += samples_df_with_reads[species]
            samples_df_with_reads.drop(columns=[species], inplace=True)

        samples_df = samples_df[samples_df["Sample ID"].isin(matching_samples)]

        # cap the reads to 100000
        samples_df_with_reads.loc[samples_df_with_reads["reads"] > 100000, "reads"] = (
            100000
        )

        # apply a logarithm to the reads
        mask = samples_df_with_reads["reads"] > 0
        samples_df_with_reads.loc[mask, "log reads"] = samples_df_with_reads[mask][
            "reads"
        ].map(math.log10)

    return samples_df.to_json(), samples_df_with_reads.reset_index().to_json()


# update the species table on the species page
@cbmanager.callback(
    Output("species_species_table", "columns"),
    Output("species_species_table", "data"),
    Input("site_selected", "modified_timestamp"),
    Input("species", "modified_timestamp"),
    Input("samples", "modified_timestamp"),
    State("site_selected", "data"),
    State("species", "data"),
    State("samples", "data"),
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
    Input("species_samples_filtered", "modified_timestamp"),
    State("species_reset_clicks", "data"),
    State("species_samples_filtered", "data"),
    prevent_initial_call=True,
)
def display_species_samples(
    _species_reset_clicks_timestamp,
    _species_samples_filtered_timestamp,
    _n_clicks,
    samples_temp_df_json,
) -> Any:
    """define what happens when the map on the demo page is clicked"""
    if samples_temp_df_json is None:
        raise PreventUpdate
    sample_df = update_date_column(pd.read_json(io.StringIO(samples_temp_df_json)))
    return sample_df["date"].min(), sample_df["date"].max()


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
