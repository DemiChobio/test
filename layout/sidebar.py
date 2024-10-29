##
# @file sidebar.py
# @brief Creates the html layout for fthe ramework sidebar.
#
# @section lay_sb_dependencies Libraries/Modules
# @subsection lay_sb_imports_py Python imports
# - os
# - importlib
#
# @subsection lay_sb_imports_plotly Plotly dash imports
# - dash
# - from dash import html
#
# @section lay_sb_build Build content
# Relate sidebar to pages. 
#
# @subsection lay_sb_sidebar Sidebar UI
# Framework sidebar contents.
#
# @section lay_sb_author Author(s)
# - Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Date: 16/08/2021
# - Last updated by: Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Last update date: 25/05/2024
# Copyright: CSIRO 2024

# -------------------------------------------
# 1. Libraries/Modules
# -------------------------------------------

# 1.0. Python imports -------------------
import os, importlib

# 1.1. Plotly dash imports -------------------
import dash
from dash import html, dcc

# 1.2. Local imports
from scope import global_vars as gv

# -------------------------------------------
# 2. Sidebar
# -------------------------------------------

# 2.1. Build content ------------------------
# Relate content to pages
sidebar_content = []
sidebar_index = []
pages = dash.page_registry.values()
sb_width = 0

for page in pages:
    sidebar_module = os.path.splitext(page['module'])[1][1:]

    try:
        sb = importlib.import_module("pages.sidebar_" + sidebar_module)
        if page["relative_path"] == "/":
            sb_width = gv.SIDEBAR_WIDTH
        found = True
    except ImportError:
        found = False

    if found:
        if hasattr(sb, 'sidebar'):
            sidebar_content.append(
                html.Div(
                    sb.sidebar, 
                    id="sb_" + sidebar_module,
                    style = {"display": "none"}
                )
            )
            sidebar_index.append("sb_" + sidebar_module)
        elif hasattr(sb, 'sidebar_rep'):
            sidebar_index.append("sb_" + sb.sidebar_rep)
    else:
        try:
            sb = importlib.import_module("pages.sidebar_" + sidebar_module.lower())
            if page["relative_path"] == "/":
                sb_width = gv.SIDEBAR_WIDTH
            found = True
        except ImportError:
            found = False

        if found:
            if hasattr(sb, 'sidebar'):
                sidebar_content.append(
                    html.Div(
                        sb.sidebar, 
                        id="sb_" + sidebar_module,
                        style = {"display": "none"}
                    )
                )
                sidebar_index.append("sb_" + sidebar_module)
            elif hasattr(sb, 'sidebar_rep'):
                sidebar_index.append("sb_" + sb.sidebar_rep)
        else:
            sidebar_index.append("Missing")

# 2.2. Sidebar UI ---------------------------
sidebar = html.Div(
    sidebar_content
)


