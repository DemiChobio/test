# pylint: disable=no-member
# @file plotly_example_callback.py
# @brief Plotly example callback
# Example dash callback that responsively produce a plotly figure.
#
# @section plotly_callback_dependencies Libraries/Modules
# @subsection plotly_callback_py Python imports
# - pandas
# - numpy
# - datetime
# @subsection plotly_callback_plotly Plotly dash imports
# - dash
# - dash.dependencies
# - dash.exceptions
# @subsection plotly_callback_local Local imports
# - utils.plotly_figs (\link plotly_figs.py \endlink)
# - scope.global_vars (\link global_vars.py \endlink)
# - callbacks.callback_manager (\link callback_manager.py \endlink)
#
# @section Plotly figure callbacks
# @subsection plotly_callback_fig_1 Example plot callback
# Returns example plotly figure.
#
# @section navbar_callback_author Author(s)
# - Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Date: 18/06/2024
# - Last updated by: Louise Ord
# - Last update date: 18/06/2024
#
# Copyright (c) 2024 CSIRO

# -------------------------------------------
# 1. Libraries
# -------------------------------------------

import logging
from typing import Any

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
def update_data_page(page_data):
    """update the data page"""
    return page_data


# callback for table1
@cbmanager.callback(Output("table1", "data"), Input("map-graph", "clickData"))
def display_click_data_table1(clickData):
    """define what happens when the map on the demo page is clicked"""
    if clickData is None:
        raise PreventUpdate
    clicked_seqid = clickData["points"][0]["customdata"]
    df = get_df()
    df_row = df[df["SEQID"] == clicked_seqid].to_dict("records")
    # Return df_row as list of records (list of dictionaries)
    return df_row


# # callback for table2
# @app.callback(Output("table2", "data"), Input("map-graph", "clickData"))
# def display_click_data_table2(clickData):
#     if clickData is None:
#         return meta_df.to_dict("records")
#     else:
#         clicked_seqid = clickData["points"][0]["customdata"]
#         col = [clicked_seqid, "Species", "Fish code", "GB Accession"]
#         df1 = pd.DataFrame(meta_df_tran, columns=col).to_dict("records")
#         # Return df1 as list of records (list of dictionaries)
#         return df1


# # download button for table2
# @app.callback(
#     Output("download_dataframe_csv", "data"),
#     Input("btn_csv", "n_clicks"),
#     prevent_initial_call=True,
# )
# def func(n_clicks):
#     return dcc.send_data_frame(df1.to_csv, "MetaData_df.csv")
