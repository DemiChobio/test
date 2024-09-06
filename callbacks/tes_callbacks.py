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
from dash.dependencies import Input, Output
from dash.exceptions import PreventUpdate

from callbacks.callback_manager import CallbackManager
from utils.functions import get_df, get_meta_df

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
def button_2_pressed(n_clicks):
    """download the first table when the button is pressed"""
    if n_clicks == 0:
        raise PreventUpdate
    logger.debug("button CSV table 2 pressed")
    return dcc.send_data_frame(get_meta_df().to_csv, "MetaData_df.csv")
