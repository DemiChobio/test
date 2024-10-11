# pylint: disable=no-member
"""callbacks used in the TES app"""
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


# update demo tables and maps when data changes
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


@cbmanager.callback(
    Output("species_locations_table", "columns"),
    Output("species_locations_table", "data"),
    Input("location_selected", "data"),
    Input("locations_date_picker", "start_date"),
    Input("locations_date_picker", "end_date"),
    Input("species_locations_filtered", "modified_timestamp"),
    State("species_locations_filtered", "data"),
)
def update_species_locations_table(seqid, start_date, end_date, _timestamp, df_json):
    """define what happens when the demo locations data is changed"""
    return update_a_locations_table(df_json, seqid, start_date, end_date)


@cbmanager.callback(
    Output("demo_map_graph", "figure"),
    Input("demo_locations", "data"),
)
def update_demo_map_graph(df_json):
    """define what happens to the demo map when the demo locations data is changed"""
    df = pd.read_json(io.StringIO(df_json))
    return figure_from_df(df)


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


@cbmanager.callback(
    Output("species_map_graph", "figure"),
    Input("species_locations_filtered", "modified_timestamp"),
    State("species_locations_filtered", "data"),
)
def update_species_map_graph(_timestamp, df_json):
    """define what happens to the locations map when the demo locations data is changed"""
    if df_json is None:
        raise PreventUpdate
    df = pd.read_json(io.StringIO(df_json))
    return figure_from_df(df)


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


@cbmanager.callback(
    Output("demo_species_table", "columns"),
    Output("demo_species_table", "data"),
    Input("demo_species", "data"),
    Input("demo_location_selected", "data"),
)
def update_demo_species_data(df_json, seqid):
    """define what happens when the demo species data is changed"""
    return update_species_data(df_json, seqid)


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


@cbmanager.callback(
    Output("species_date_picker", "start_date"),
    Output("species_date_picker", "end_date"),
    Output("species_map_graph", "selected_rows"),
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
    return (location_df["date"].min(), location_df["date"].max(), [])


@cbmanager.callback(
    Output("demo_reset_clicks", "data"), Input("demo_reset_filters", "n_clicks")
)
def demo_reset_pressed(n_clicks):
    """deal with the reset button being pressed"""
    return n_clicks


@cbmanager.callback(
    Output("locations_reset_clicks", "data"),
    Input("locations_reset_filters", "n_clicks"),
)
def locations_reset_pressed(n_clicks):
    """deal with the reset button being pressed"""
    return n_clicks


@cbmanager.callback(
    Output("locations_temp", "data"),
    Input("locations", "modified_timestamp"),
    State("locations", "data"),
)
def update_locations_temp(_timestamp, locations):
    """update temporary locations data"""
    return locations


# download button for location table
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


# download button for species table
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


# callback for species table
@cbmanager.callback(
    Output("species_selected", "data"),
    Input("species_species_table", "selected_rows"),
    prevent_initial_call=True,
)
def display_click_data_species(selected_rows):
    """define what happens to the species table when the map on the demo page is clicked"""
    if len(selected_rows) == 0:
        raise PreventUpdate
    return selected_rows


# # define the threshold to use for displaying clicked species on the map
# threshold = 0


# @cbmanager.callback(
#     Output("map-graph", "figure"),
#     # Output("location_table", "data"),
#     Input("species", "active_cell"),
#     prevent_initial_call=True,
# )
# def update_map_table_clicked(active_cell):
#     """Update the map when the species table is clicked. We want to show the data where
#     the species is present. That is the locations where the number of reads is greater than
#     a threshold."""
#     if active_cell is None:
#         raise PreventUpdate

#     # get the species clicked
#     species_df = get_species_df()
#     location_df = get_locations_df()
#     species_row = species_df.iloc[[active_cell["row"]]]

#     # get just the location columns
#     location_cols = [col for col in species_row.columns if col.startswith("SE")]

#     # get the locations above the threshold
#     new_df = pd.DataFrame(species_row, columns=location_cols)
#     matching_locations = list(new_df[(new_df.astype(int) > 0).all(1)].columns)
#     new_locations_df = location_df[location_df["SEQID"].isin(matching_locations)]
#     return figure_from_df(new_locations_df)
