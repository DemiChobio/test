##
# @file layout_example_last_page.py
# @brief Creates the html layout for Example last page content.
# @section lay_example_last_page_dependencies Libraries/Modules
# @subsection lay_example_last_page_imports_plotly Plotly dash imports
# - dash
# - from dash import html
# - dash_bootstrap_components as dbc  
# @subsection lay_example_last_page_imports_local Local imports
# - \link utils.plotly_fig \endlink
# - \link scope.global_vars \endlink
#
# @section lay_example_last_page_content Example last page content
# Placeholders for the last example page. This page 
# @subsection lay_example_last_page_content_1 Example page declaration 
# Example page sidebar. The styling is defined by the page-sidebar class which is declared in the 2-csiro-styles.css asset file.
# @subsection lay_example_last_page_content_2 Example last page body
# Example last page body. 
# @subsection lay_example_last_page_content_3 Example last page sidebar
# Example last page sidebar. 
#
# @section lay_example_last_page_author Author(s)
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
from dash import html, dcc    

# 1.2. Local imports -------------------------
# from utils import plotly_figs as pf
from scope import global_vars as gv

# --------------------------------------------
# 2. Example page content
# --------------------------------------------

# 2.1. Register this page --------------------
dash.register_page(__name__, title = gv.APP_NAME, path=gv.APP_PATH + '/example_last_page', location="page", order=2)

# 2.2. Example last page body layout ---------

layout = html.Div(
    [
        html.H1('This is our Example last page'),
        html.Div(
            dcc.Markdown('''
                         This page appears last in the navbar, even though it comes before the example page alphabetically.
                         This is because the `register_page` function has been passed an order for each of the pages.
                         ''')
        ),
    ]
)

# 2.3. Example last page sidebar -------------
sidebar = html.Div(
    [
        html.P("example last page sidebar")
    ]
 
)

