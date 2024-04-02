##
# @file layout_example_page.py
# @brief Creates the html layout for Example Page content.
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
# Placeholders for the example page. 
# @subsection lay_example_page_content_1 Example page sidebar 
# Example page sidebar. The styling is defined by the page-sidebar class which is declared in the 2-csiro-styles.css asset file.
# @subsection lay_example_page_content_2 Example page body
# Example page body. The styling is defined by the page-body class which is declared in the 2-csiro-styles.css asset file.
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
from dash import html
import dash_bootstrap_components as dbc     

# 1.2. Local imports -------------------------
# from utils import plotly_figs as pf
from scope import global_vars as gv

# -------------------------------------------
# 2. Example page content
# -------------------------------------------

# 2.1. Register this page -----------------
# dash.register_page(__name__, page='/example-page')

# 2.2. Example page sidebar -----------------
sidebar = html.Div(
    [
        html.P("example page sidebar")
    ]
 
)

# 2.3. Example page body ------------------
body = html.Div( 
    [
        dbc.Row(
            [
                html.Label('This is the body of the example page'),
            ]          
        ),
    ],
    id="example-body",
    className="page-body"
)

