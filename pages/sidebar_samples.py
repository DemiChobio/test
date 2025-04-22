##
# @file sidebar.py
# @brief Creates the html layout for Homepage sidebar.
#
# @section lay_samples_dependencies Libraries/Modules
# @subsection lay_samples_imports_logging Logging imports
# - import logging
#
# @subsection lay_samples_imports_plotly Plotly dash imports
# - dash
# - from dash import html
# - dash_bootstrap_components as dbc
#
# @subsection lay_samples_imports_local Local imports
# - \link global_vars.py \endlink
#
# @section lay_samples_sidebar Homepage sidebar content
# Placeholders for the homepage.
#
# @subsection lay_samples_sidebar_1 Homepage sidebar
# Homepage sidebar.
#
# @section lay_samples_author Author(s)
# - Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Date: 16/08/2021
# - Last updated by: Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Last update date: 25/02/2024
# Copyright: CSIRO 2024

# -------------------------------------------
# 1. Libraries/Modules
# -------------------------------------------


# 1.0. Logging -------------------
# import logging
# log = logging.getLogger(__name__)


# 1.1. Plotly dash imports -------------------
from dash import html

# 1.2. Local imports -------------------------
# from utils import plotly_figs as pf
from layout.tes_layout import get_sidebar

# 1.0. Logging -------------------
# import logging
# log = logging.getLogger(__name__)


# -------------------------------------------
# 2. Homepage sidebar
# -------------------------------------------


# 2.1. Homepage sidebar -----------------
sidebar = get_sidebar("samples")
sidebar += [
    html.Button(
        "Clear uploaded data", id="samples_clear_data", className="my-3", n_clicks=0
    ),
    html.H4("Files"),
    html.Button(
        "Download samples template",
        id="btn_samples_samples_download_template",
        className="my-3",
        n_clicks=0,
    ),
    html.Button(
        "Download species template",
        id="btn_samples_species_download_template",
        className="my-3",
        n_clicks=0,
    ),
]
