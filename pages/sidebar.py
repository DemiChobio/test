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

# 1.0. Python imports -------------------
import os, importlib

# 1.1. Plotly dash imports -------------------
import dash
from dash import html

# 1.2. Local imports -------------------------
# from utils import plotly_figs as pf
from scope import global_vars as gv

# -------------------------------------------
# 2. Sidebar
# -------------------------------------------

# 2.1. Relate sidebars to pages -------------

sidebar_content = []
sidebar_index = []
pages = dash.page_registry.values()

for page in pages:
    sidebar_module = os.path.splitext(page['module'])[1][1:]

    try:
        sb = importlib.import_module("pages.sidebar_" + sidebar_module)
        found = True
    except ImportError:
        found = False

    if found:
        if hasattr(sb, 'sidebar'):
            sidebar_content.append(html.Div(sb.sidebar, id="sb_" + sidebar_module))
            sidebar_index.append("sb_" + sidebar_module)
        elif hasattr(sb, 'sidebar_rep'):
            sidebar_index.append("sb_" + sb.sidebar_rep)
    else:
        sidebar_index.append("Missing")

# 2.2. Sidebar UI ---------------------------
sidebar = html.Div(
        sidebar_content
)


