##
# @file layout_example_page.py
# @brief Creates the html layout for Example page content.
# @section lay_example_page_dependencies Libraries/Modules
# @subsection lay_example_page_imports_plotly Plotly dash imports
# - dash
# - from dash import html
# - dash_bootstrap_components as dbc  
# @subsection lay_example_page_imports_local Local imports
# - \link utils.plotly_fig \endlink
# - \link scope.global_vars \endlink
#
# @section lay_example_page_content Example page content
# Placeholders for the example page. This page 
# @subsection lay_example_page_content_1 Example page declaration 
# Example page sidebar. The styling is defined by the page-sidebar class which is declared in the 2-csiro-styles.css asset file.
# @subsection lay_example_page_content_2 Example page body
# Example page body.
#
# @section lay_example_page_author Author(s)
# - Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Date: 16/08/2021
# - Last updated by: Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Last update date: 25/02/2024
# Copyright: CSIRO 2024


# -------------------------------------------
# 1. Libraries
# -------------------------------------------

# # 1.0. Logging -------------------
# import logging
# log = logging.getLogger(__name__)

# 1.1. Plotly dash imports -------------------
import dash
from dash import dcc, html

# 1.2. Local imports -------------------------
# from utils import plotly_figs as pf
from scope import global_vars as gv

# -------------------------------------------
# 2. Example page content
# -------------------------------------------

# 2.1. Register this page -----------------
dash.register_page(__name__, title = gv.APP_NAME, path='/example_page', order=1)

# 2.2. Example page body ------------------
layout = html.Div(
    [
        html.H1('Interactive example page'),
        html.P("The chart below will dynamically update when a selection is made using the dropdown menu in the sidebar."),
        dcc.Graph(id='graph-content', responsive=True)
    ],
)