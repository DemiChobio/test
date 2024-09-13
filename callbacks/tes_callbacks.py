# pylint: disable=no-member
"""callbacks used in the TES app"""
import logging
from typing import Any, Hashable

import pandas as pd
from dash import dcc
from dash.dependencies import Input, Output, State
from dash.exceptions import PreventUpdate
from dash.html.Div import Div

from callbacks.callback_manager import CallbackManager
from utils.functions import get_df, get_meta_df, parse_contents

cbmanager = CallbackManager()
logger = logging.getLogger(__name__)
# -------------------------------------------
# 2. Callbacks
# -------------------------------------------


# download button for table1
@cbmanager.callback(
    Output("download_dataframe_csv_table1", "data"),
    Input("btn_csv_table1", "n_clicks"),
    prevent_initial_call=True,
)
def button_1_pressed(n_clicks) -> Any:
    """download the first table when the button is pressed"""
    if n_clicks == 0:
        raise PreventUpdate
    logger.debug("button CSV table 1 pressed")
    return dcc.send_data_frame(get_df().to_csv, "sample_df.csv")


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
    return dcc.send_data_frame(get_meta_df().to_csv, "MetaData_df.csv")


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


# callback for table1
@cbmanager.callback(Output("table1", "data"), Input("map-graph", "clickData"))
def display_click_data_table1(clickData) -> Any:
    """define what happens when the map on the demo page is clicked"""
    if clickData is None:
        raise PreventUpdate
    clicked_seqid = clickData["points"][0]["customdata"]
    df = get_df()
    df_row = df[df["SEQID"] == clicked_seqid].to_dict("records")
    # Return df_row as list of records (list of dictionaries)
    return df_row


# callback for table2
@cbmanager.callback(Output("table2", "data"), Input("map-graph", "clickData"))
def display_click_data_table2(clickData) -> list[dict[Hashable, Any]]:
    """define what happens to table2 when the map on the demo page is clicked"""
    if clickData is None:
        raise PreventUpdate
    clicked_seqid = clickData["points"][0]["customdata"]
    col = [clicked_seqid, "Species", "Fish code", "GB Accession"]
    df1 = pd.DataFrame(get_meta_df(), columns=col).to_dict("records")
    # Return df1 as list of records (list of dictionaries)
    return df1
