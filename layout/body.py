##
# @file body.py
# @brief Creates the html layout for the framework body.
#
# @section lay_bd_dependencies Libraries/Modules
# @subsection lay_bd_imports_py Python imports
# - os
#
# @subsection lay_bd_imports_plotly Plotly dash imports
# - dash
# - from dash import html
# - dash_bootstrap_components
#
# @subsection lay_bd_imports_local Local imports
# - \link scope.global_vars \endlink
#
# @section lay_bd_defs Body definitions
# Definitions for the body contents. 
#
# @subsection lay_bd_body Body content
# Framework body contents.
#
# @section lay_home_author Author(s)
# - Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Date: 16/08/2021
# - Last updated by: Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Last update date: 25/02/2024
# Copyright: CSIRO 2024

# ---------------------------------------------
# 1. Libraries/Modules
# ---------------------------------------------

# 1.0. Python imports -------------------------
import os

# 1.1. Plotly dash imports --------------------
import dash
from dash import html
import dash_bootstrap_components as dbc    

# 1.2. Local imports --------------------------
# from utils import plotly_figs as pf
from scope import global_vars as gv

# ---------------------------------------------
# 2. Definitions
# ---------------------------------------------

# 2.1. Define navlink and page list -----------
navlink_list = []
page_index = []

# 2.2. Define page container ------------------
page_container = []

# 2.3. Populate navlinks and page container ---
for page in dash.page_registry.values():

    page_path = page["relative_path"].rsplit(', ', 1)
    print("page path 1")
    print(page_path)
    if len(page_path) == 1:
        page_path = page_path[0]
    else:
        page_path = page_path[1]
    print("page path 2")
    print(page_path)


    page_index.append("bd_" + os.path.splitext(page['module'])[1][1:])
    # navlink_list.append(dbc.NavItem(dbc.NavLink(f"{page['name']}", href = page["relative_path"])))
    navlink_list.append(dbc.NavItem(dbc.NavLink(f"{page['name']}", href =  page_path)))
    page_container.append(
        html.Div(
            page["layout"], 
            id="bd_" + os.path.splitext(page['module'])[1][1:], 
            style = {"display": "none"}
        )
    )

# ---------------------------------------------
# 3. Body UI 
# ---------------------------------------------

body = html.Div(
    page_container
)

