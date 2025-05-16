"""! @brief callbacks used for the species page of the TES app
@file species_callbacks.py
@section species_callbacks_libs Libraries/Modules
- io
- logging
- pandas
- dash
- dash.dependencies
- dash.exceptions
- @link callback_manager.py callbacks.callback_manager @endlink
- @link flavour.py project.flavour @endlink
- @link map.py project.map @endlink
- @link project/samples.py project.samples @endlink
- @link project/species.py project.species @endlink
@section species_callbacks_authors Author(s)
- Created by Steve McMahon on 13/05/2025 .
"""

import datetime

# pylint: disable=no-member
import io
import logging
from typing import Any, Dict, List, Tuple

import pandas as pd
from dash import ctx, no_update
from dash.dependencies import Input, Output, State
from dash.exceptions import PreventUpdate
from plotly.graph_objs._figure import Figure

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
def initialise_demo_dates(
    _n_clicks: int, _samples_timestamp: datetime.datetime, samples_df_json: str
) -> Tuple[str, str, str, str]:
    """!
    @brief Initialise the data picker based on the samples data

    Parameters:
        @param _n_clicks => (not used) the number of clicks on the reset filters button
        @param _samples_timestamp => (not used) the timestamp of the samples table on the
                                    species page
        @param samples_df_json => the samples table on the species page

    Returns:
        @return date => stored start date
        @return date => stored end date
        @return date => date picker minimum date allowed
        @return date => date picker maximum date allowed
    """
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
def update_dates(start_date: str, end_date: str) -> Tuple[str, str]:
    """!
    @brief update the date picker from the stored data

    Parameters:
        @param start_date => stored start date
        @param end_date => stored end date

    Returns:
        @return date => date picker start date
        @return date => date picker end date
    """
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
def update_species_samples_table(
    start_date: str, end_date: str, _timestamp: datetime.datetime, df_json: str
) -> Tuple[List[Dict[str, str]], List[Dict[Any, Any]]]:
    """!
    @brief define what happens when the demo samples data is changed

    Parameters :
        @param start_date => date picker start date
        @param end_date => date picker end date
        @param _timestamp => (not used) timestamp of the filtered species table
        @param df_json => the filtered species table

    Returns:
        @return columns => the columns of the onscreen samples table
        @return data => the data of the onscreen samples table
    """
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
    _samples_timestamp: datetime.datetime,
    _species_timestamp: datetime.datetime,
    _species_selected_timestamp: datetime.datetime,
    samples_df_json: str,
    species_df_json: str,
    species_selected: List[str],
) -> Figure:
    """!
    @brief define what happens to the samples map when the demo samples data is changed

    Parameters:
        @param _samples_timestamp => (not used) the timestamp of the samples to map
        @param _species_timestamp => (not used) the timestamp of the species table
        @param _species_selected_timestamp => (not used) the timestamp of the species selected
        @param samples_df_json => samples to map
        @param species_df_json => species table
        @param species_selected => the stored species selected

    Returns:
        @return figure => the species screen map
    """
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
    _samples_timestamp: datetime.datetime,
    _species_selected_timestamp: datetime.datetime,
    samples_df_json: str,
    species_selected: List[str],
    species_df_json: str,
) -> Tuple[str, str]:
    """!
    @brief define what happens to the species map when the demo samples data is changed"

    Parameters :
        @param _samples_timestamp => (not used) timestamp of the samples table
        @param _species_selected_timestamp => (not used) timestamp of the samples to map
        @param samples_df_json => the samples table
        @param species_selected => list of species selected
        @param species_df_json => the species table

    Returns:
        @return str => filtered samples table
        @return str => samples table to map
    """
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
    _site_timestamp: datetime.datetime,
    _species_timestamp: datetime.datetime,
    _samples_timestamp: datetime.datetime,
    site_name: str,
    species_df_json: str,
    samples_df_json: str,
) -> Tuple[List[Dict[str, str]], List[Dict[Any, Any]]]:
    """!
    @brief define what happens when the demo species data is changed

    Parameters:
        @param _site_timestamp => (not used) the timestamp of the site selected
        @param _species_timestamp => (not used) the timestamp of the species table
        @param _samples_timestamp => (not used) the timestamp of the samples table
        @param site_name => the stored site selected
        @param species_df_json => the species table
        @param samples_df_json => the samples table


    Returns:
        @return columns => the columns of the onscreen species table
        @return data => the data of the onscreen species table
    """
    if species_df_json is None:
        raise PreventUpdate
    return update_species_data(species_df_json, site_name, samples_df_json)


@cbmanager.callback(
    Output("species_species_table_parent", "style"),
    Input(flavour.species_data, "modified_timestamp"),
    State(flavour.species_data, "data"),
)
def hide_species_data(_timestamp: datetime.datetime, df_json: str) -> dict[str, str]:
    """!
    @brief hide the species data table if the data is empty

    Parameters :
        @param _timestamp => the timestamp of the species table
        @param df_json => the species table

    Returns:
        @return dict[str, str] => the style of the parent of the species table so that it
                                    can be hidden
    """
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
def display_click_data_species(
    selected_rows: list[int], _timestamp: datetime.datetime, _n_clicks: int
) -> list[int]:
    """!
    @brief define what happens to the species table when the map on the demo page is
            clicked

    Parameters:
        @param selected_rows => a list of row number of the selected rows in the onscreen
                                species table
        @param _timestamp => (not used) the timestamp of the reset button
        @param _n_clicks => (not used) the number of clicks on the reset button

    Returns:
        @return list[int] => if the species table was clicked this returns the updated
                            list of selected rows. Otherwise an empty list is returned.
    """
    if ctx.triggered_id == "species_species_table":
        return selected_rows
    return []


@cbmanager.callback(
    Output("species_species_table", "selected_rows"),
    Input("species_reset_species", "n_clicks"),
    Input("species_show_all", "n_clicks"),
    State("species_species_table", "derived_virtual_data"),
)
def update_species_selection(
    _n_clicks_reset: int, _n_clicks_show: int, selected_rows: list[int]
) -> list[int]:
    """!
    @brief update the species selection

    Parameters:
        @param _n_clicks_reset => (not used) the number of clicks on the rest button
        @param _n_clicks_show => (not used) the number of clicks on the show all button
        @param selected_rows => the selected rows of the species table

    Returns:
        @return list[int] => if the show all button was pressed return a list of all the
                            rows of the species table. Otherwise the reset button must
                            have been pressed so return an empty list.
    """
    if ctx.triggered_id == "species_show_all":
        if selected_rows is None:
            return [[]]
        return list(range(len(selected_rows)))
    return []


@cbmanager.callback(
    Output("species_reset_clicks", "data"),
    Input("species_reset_filters", "n_clicks"),
)
def update_species_reset_clicks(n_clicks: int) -> int:
    """!
    @brief use a temporary variable to support the callback chain

    Parameters:
        @param n_clicks => the number of clicks on the reset filters button

    Returns:
        @return int => storage of the number of clicks on the reset filters button.
    """
    return n_clicks


@cbmanager.callback(
    Output("species_reset_clicks_temp", "data"),
    Input("species_reset_clicks", "modified_timestamp"),
    State("species_reset_clicks", "data"),
)
def update_species_reset_clicks_temp(
    _time_stamp: datetime.datetime, n_clicks: int
) -> int:
    """!
    @brief use a temporary variable to support the callback chain

    Parameters:
        @param _time_stamp => (not used) the timestamp of the reset button
        @param n_clicks => the number of clicks on the reset button

    Returns:
        @return int => storage of the number of clicks on the reset button
    """
    return n_clicks
