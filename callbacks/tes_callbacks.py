# pylint: disable=no-member
"""callbacks used in the TES app"""
import io
import logging
import tempfile
from collections.abc import Hashable
from datetime import datetime as dt
from typing import Any

import pandas as pd
from dash import ctx, dcc
from dash.dependencies import Input, Output, State
from dash.exceptions import PreventUpdate
from dash.html.Div import Div

from callbacks.callback_manager import CallbackManager
from utils.functions import (
    columns_from_df,
    figure_from_df,
    get_locations_df,
    get_locations_df_with_date,
    get_species_df,
    parse_contents,
    records_from_df,
    update_date_column,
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
    Input("demo_locations", "data"),
    Input("demo_location_selected", "data"),
    Input("date_picker", "start_date"),
    Input("date_picker", "end_date"),
)
def update_demo_locations_table(df_json, seqid, start_date, end_date):
    """define what happens when the demo locations data is changed"""
    df = pd.read_json(io.StringIO(df_json))

    # add the date column
    df = update_date_column(df)

    # filter by date
    start = dt.fromisoformat(start_date)
    end = dt.fromisoformat(end_date)
    df = df[(df["date"] >= start) & (df["date"] <= end)]
    df = df.drop("date", axis=1)

    # filter by location if given
    if seqid != "":
        df = df[df["SEQID"] == seqid]

    return columns_from_df(df), records_from_df(df)


@cbmanager.callback(
    Output("demo_map_graph", "figure"),
    Input("demo_locations", "data"),
)
def update_demo_map_graph(df_json):
    """define what happens to the demo map when the demo locations data is changed"""
    df = pd.read_json(io.StringIO(df_json))
    return figure_from_df(df)


@cbmanager.callback(
    Output("demo_species_table", "columns"),
    Output("demo_species_table", "data"),
    Input("demo_species", "data"),
    Input("demo_location_selected", "data"),
)
def update_demo_species_data(df_json, seqid):
    """define what happens when the demo species data is changed"""
    df = pd.read_json(io.StringIO(df_json))

    if seqid != "":
        col = ["Species", "Fish code", "GB Accession", seqid]
        df = pd.DataFrame(df, columns=col)

    return columns_from_df(df), records_from_df(df)


@cbmanager.callback(
    Output("demo_location_selected", "data"),
    Output("date_picker", "start_date"),
    Output("date_picker", "end_date"),
    Input("demo_map_graph", "clickData"),
    Input("reset_clicks", "data"),
    State("date_picker", "start_date"),
    State("date_picker", "end_date"),
    prevent_initial_call=True,
)
def display_click_data_location(clickData, _n_clicks, start_date, end_date) -> Any:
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


@cbmanager.callback(Output("reset_clicks", "data"), Input("reset_filters", "n_clicks"))
def reset_pressed(n_clicks):
    """deal with the reset button being pressed"""
    return n_clicks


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

    return dcc.send_data_frame(df.to_csv, "locations_demo.csv")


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

    return dcc.send_data_frame(df.to_csv, "species_demo.csv")


### working up to here


@cbmanager.callback(
    Output("data-page", "data"),
    Input("upload-data", "contents"),
    State("upload-data", "filename"),
    State("upload-data", "last_modified"),
    prevent_initial_call=True,
)
def update_output(list_of_contents, list_of_names, list_of_dates) -> list[Div]:
    """update the output page"""
    logger.debug("File upload triggered")
    if list_of_contents is None:
        raise PreventUpdate
    logger.debug("File uploaded")
    return [
        parse_contents(c, n, d)
        for c, n, d in zip(list_of_contents, list_of_names, list_of_dates)
    ]


# callback for species table
@cbmanager.callback(
    Output("species", "data"),
    Output("species", "columns"),
    Input("map-graph", "clickData"),
    prevent_initial_call=True,
)
def display_click_data_species(clickData) -> list[dict[Hashable, Any]]:
    """define what happens to the species table when the map on the demo page is clicked"""
    if clickData is None:
        raise PreventUpdate
    clicked_seqid = clickData["points"][0]["customdata"][0]
    col = [clicked_seqid, "Species", "Fish code", "GB Accession"]
    df1 = pd.DataFrame(get_species_df(), columns=col)
    return records_from_df(df1), columns_from_df(df1)


# define the threshold to use for displaying clicked species on the map
threshold = 0


@cbmanager.callback(
    Output("map-graph", "figure"),
    # Output("location_table", "data"),
    Input("species", "active_cell"),
    prevent_initial_call=True,
)
def update_map_table_clicked(active_cell):
    """Update the map when the species table is clicked. We want to show the data where
    the species is present. That is the locations where the number of reads is greater than
    a threshold."""
    if active_cell is None:
        raise PreventUpdate

    # get the species clicked
    species_df = get_species_df()
    location_df = get_locations_df()
    species_row = species_df.iloc[[active_cell["row"]]]

    # get just the location columns
    location_cols = [col for col in species_row.columns if col.startswith("SE")]

    # get the locations above the threshold
    new_df = pd.DataFrame(species_row, columns=location_cols)
    matching_locations = list(new_df[(new_df.astype(int) > 0).all(1)].columns)
    new_locations_df = location_df[location_df["SEQID"].isin(matching_locations)]
    return figure_from_df(new_locations_df)
