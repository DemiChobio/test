##
# @file plotly_example_callback.py
# @brief Plotly example callback
# Example dash callback that responsively produce a plotly figure.
#
# @section plotly_callback_dependences Libraries/Modules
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

# 1.1. Python imports -----------------------
import pandas as pd

# 1.2. Plotly dash imports -------------------
import dash
from dash.dependencies import Input, Output, State

# 1.3. Local imports ------------------------
from utils import plotly_example as pe

from callbacks.callback_manager import CallbackManager
cbmanager = CallbackManager()

# -------------------------------------------
# 2. Callbacks
# -------------------------------------------

# 2.1. Example plot callback ----------------
@cbmanager.callback(
    Output('graph-content', 'figure'),
    Input('dropdown-selection', 'value')
)
def update_graph(value):
    return pe.plotly_fig(value)