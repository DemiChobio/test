##
# @file sidebar.py
# @brief Creates the html layout for Homepage sidebar.
#
# @section lay_home_dependencies Libraries/Modules
# @subsection lay_home_imports_logging Logging imports
# - import logging
#
# @subsection lay_home_imports_plotly Plotly dash imports
# - dash
# - from dash import html
# - dash_bootstrap_components as dbc
#
# @subsection lay_home_imports_local Local imports
# - \link utils.plotly_fig \endlink
# - \link scope.global_vars \endlink
#
# @section lay_home_sidebar Homepage sidebar content
# Placeholders for the homepage.
#
# @subsection lay_home_sidebar_1 Homepage sidebar
# Homepage sidebar.
#
# @section lay_home_author Author(s)
# - Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Date: 16/08/2021
# - Last updated by: Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Last update date: 25/02/2024
# Copyright: CSIRO 2024

# -------------------------------------------
# 1. Libraries/Modules
# -------------------------------------------


# 1.1. Plotly dash imports -------------------
from dash import dcc, html

# 1.2. Local imports -------------------------
# from utils import plotly_figs as pf
from utils.functions import get_locations_df_with_date

# 1.0. Logging -------------------
# import logging
# log = logging.getLogger(__name__)


# -------------------------------------------
# 2. Homepage sidebar
# -------------------------------------------

# 2.1. Homepage sidebar -----------------
sidebar = [
    html.H3("Filters"),
    dcc.DatePickerRange(
        id="date_picker",
        className="my-3 mx-0 px-0",
        min_date_allowed=get_locations_df_with_date()["date"].min(),
        max_date_allowed=get_locations_df_with_date()["date"].max(),
        start_date=get_locations_df_with_date()["date"].min(),
        end_date=get_locations_df_with_date()["date"].max(),
        display_format="D/M/YYYY",
    ),
    html.Button(
        "Reset filters",
        id="reset_filters",
        className="my-3",
        n_clicks=0,
    ),
]
