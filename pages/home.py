##
# @file layout_home.py
# @brief Creates the html layout for Homepage content.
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
# @section lay_home_content Homepage content
# Placeholders for the homepage. 
#
# @subsection lay_home_content_1 Homepage sidebar 
# Homepage sidebar. The styling is defined by the page-sidebar class which is declared in the 2-csiro-styles.css asset file.
#
# @subsection lay_home_content_2 Homepage body
# Homepage body. The styling is defined by the page-body class which is declared in the 2-csiro-styles.css asset file.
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

# 1.0. Logging -------------------
# import logging
# log = logging.getLogger(__name__)

# 1.1. Plotly dash imports -------------------
from dash import html
import dash_bootstrap_components as dbc  

# 1.2. Local imports -------------------------
# from utils import plotly_figs as pf
from scope import global_vars as gv

# -------------------------------------------
# 2. Homepage content
# -------------------------------------------

# 2.1. Register this page -----------------
# dash.register_page(__name__, page='/')

# 2.2. Homepage sidebar -----------------
sidebar = html.Div(
    [
        html.P("home page sidebar")
    ]
 
)

# 2.3. Homepage body ------------------
body = html.Div(
    [
        dbc.Row(
            [
                html.Label('This is the body of the homepage'),
            ]          
        ),
    ],
   id="home-body",    
   className="page-body"
)