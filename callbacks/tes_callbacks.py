# pylint: disable=no-member
"""callbacks used in the TES app"""
import logging
from collections.abc import Hashable
from typing import Any

import pandas as pd
from dash import dcc
from dash.dependencies import Input, Output, State
from dash.exceptions import PreventUpdate
from dash.html.Div import Div

from callbacks.callback_manager import CallbackManager
from utils.functions import (
    columns_from_df,
    get_sample_df,
    get_species_df,
    parse_contents,
    records_from_df,
)

cbmanager = CallbackManager()
logger = logging.getLogger(__name__)
# -------------------------------------------
# 2. Callbacks
# -------------------------------------------


# download button for sample table
@cbmanager.callback(
    Output("download_dataframe_csv_sample", "data"),
    Input("btn_csv_sample", "n_clicks"),
    prevent_initial_call=True,
)
def button_1_pressed(n_clicks) -> Any:
    """download the first table when the button is pressed"""
    if n_clicks == 0:
        raise PreventUpdate
    logger.debug("button CSV table 1 pressed")
    return dcc.send_data_frame(get_sample_df().to_csv, "sample_df.csv")


@cbmanager.callback(
    Output("download_dataframe_csv", "data"),
    Input("btn_csv", "n_clicks"),
    prevent_initial_call=True,
)
def button_2_pressed(n_clicks) -> dict[str, Any | None]:
    """download the first table when the button is pressed"""
    if n_clicks == 0:
        raise PreventUpdate
    logger.debug("button CSV table 2 pressed")
    return dcc.send_data_frame(get_species_df().to_csv, "MetaData_df.csv")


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


@cbmanager.callback(
    Output("output-data-upload", "children"),
    Input("data-page", "data"),
)
def update_data_page(page_data) -> Any:
    """update the data page"""
    return page_data


# callback for sample table
@cbmanager.callback(Output("sample_table", "data"), Input("map-graph", "clickData"))
def display_click_data_sample(clickData) -> Any:
    """define what happens when the map on the demo page is clicked"""
    if clickData is None:
        raise PreventUpdate
    clicked_seqid = clickData["points"][0]["customdata"][0]
    df = get_sample_df()
    df_row = df[df["SEQID"] == clicked_seqid].to_dict("records")
    # Return df_row as list of records (list of dictionaries)
    return df_row


# callback for species table
@cbmanager.callback(
    Output("species", "data"),
    Output("species", "columns"),
    Input("map-graph", "clickData"),
)
def display_click_data_species(clickData) -> list[dict[Hashable, Any]]:
    """define what happens to the species table when the map on the demo page is clicked"""
    if clickData is None:
        raise PreventUpdate
    clicked_seqid = clickData["points"][0]["customdata"][0]
    col = [clicked_seqid, "Species", "Fish code", "GB Accession"]
    df1 = pd.DataFrame(get_species_df(), columns=col)
    # Return df1 as list of records (list of dictionaries)
    return records_from_df(df1), columns_from_df(df1)
