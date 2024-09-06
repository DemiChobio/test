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
from io import StringIO
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
from dash.dependencies import Input, Output
from plotly.graph_objs._figure import Figure

from callbacks.callback_manager import CallbackManager
from utils.functions import longlat

cbmanager = CallbackManager()
logger = logging.getLogger(__name__)
# -------------------------------------------
# 2. Callbacks
# -------------------------------------------


# # download button for table1
# @cbmanager.callback(
#     Output("download_dataframe_csv_table1", "data"),
#     Input("btn_csv_table1", "n_clicks"),
#     State("df", "data"),
#     prevent_initial_call=True,
# )
# def func(_n_clicks, df_json) -> Any:
#     """download the first table when the button is pressed"""
#     if df_json is None:
#         return None
#     df = pd.read_json(StringIO(df_json))
#     return dcc.send_data_frame(df.to_csv, "sample_df.csv")
