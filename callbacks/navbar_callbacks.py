##
# @file navbar_callbacks.py
# @brief Navbar callbacks:
# Dash callbacks that respond to interactions with the application
# navbar.
#
# @section navbar_callback_dependences Libraries/Modules
# @subsection navbar_callback_plotly Plotly dash imports
# - dash_html_components
# - dash.dependencies
# @subsection navbar_callback_local Local imports
# - callbacks.callback_manager (\link callback_manager.py \endlink)
# 
# @section navbar_callback_clb Navbar callbacks 
# @subsection navbar_callback_clb_1 Change page
# The links in the navbar are url paths. On click, this callback
# hides all content if no data is loaded or shows/hides home page
# content or example page content, download-content appropriate to 
# current path. It also changes the styling of the link in the 
# navbar menu to indicate it is active/inactive.
# @subsection navbar_callback_clb_2 Toggle sidebar
# When the Menu button is pressed, the sidebar toggles between 
# opened/closed. This callback defines what content subsequently 
# displayed in the application user interface. 
#
# @section navbar_callback_author Author(s)
# - Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Date: 16/08/2021
# - Last updated by: Louise Ord
# - Last update date: 07/02/2022
#
# Copyright (c) 2021 CSIRO

# -------------------------------------------
# 1. Libraries/Modules
# -------------------------------------------
# import logging

# 1.1. Plotly dash imports -------------------
from dash.dependencies import Input, Output, State

# 1.2. Local imports -------------------------
from scope import global_vars as gv
from callbacks.callback_manager import CallbackManager

# log = logging.getLogger(__name__)

cbmanager = CallbackManager()

# -------------------------------------------
# 2. Navbar callbacks 
# -------------------------------------------

# 2.1. Change page ---------------------------

@cbmanager.callback(
    Output("home-content", "style"),
    Output("home-sidebar", "style"),
    Output("example-content", "style"),
    Output("example-sidebar", "style"),
    Output("btn-home", "style"),
    Output("btn-example", "style"),
    [Input('url', 'pathname')])
def display_page(pathname):
    """Change tab
    When a navbar button is clicked on, it changes the application path url. This callback defines what content subsequently 
    displayed in the application user interface. The link for each page is defined as a dbc.NavLink in layout.layout_frame (\link layout_frame.py \endlink).
    Input:  url (pathname): URL of active navbar link (str)
            dat-metadata.data (metadata): Stored metadata from Senaps (list)
    Output: home-content.style: CSS for home page content; if the home page is the active navbar link then "display:block;" otherwise "display:none;" (dict)
            home-sidebar.style: CSS for home sidebar content; if the home page is the active navbar link then "display:block;" otherwise "display:none;" (dict)
            example-content.style: CSS for example page content; if the example page is the active navbar link then "display:block;" otherwise "display:none;" (dict)
            example-sidebar.style: CSS for example sidebar content; if the example page is the active navbar link then "display:block;" otherwise "display:none;" (dict)
            btn-home.style: CSS for home page navbar button, dependent on whether the button is active (dict)
            btn-example.style: CSS for example page navbar button, dependent on whether the button is active (dict)
    """

    # Hide all page content if no data is loaded
    # if (data is None):
        
    #     return {"display": "none"}, {"display": "none"}, \
    #         {"color": "rgba(255,255,255,.75)"}, {"color": "rgba(255,255,255,.75)"}

    if pathname in ['/dash-app', '/', '/dash-app/home']:
        return {"display": "block"}, {"display": "block"}, \
            {"display": "none"}, {"display": "none"}, \
            {"color": "rgba(255,255,255,1)"}, {"color": "rgba(255,255,255,.75)"}
    elif pathname == '/dash-app/example':
        return {"display": "none"}, {"display": "none"}, \
            {"display": "block"}, {"display": "block"},\
            {"color": "rgba(255,255,255,.75)"}, {"color": "rgba(255,255,255,1)"}
    else:
        return {"display": "block"}, {"display": "block"}, \
            {"display": "none"}, {"display": "none"},\
            {"color": "rgba(255,255,255,1)"}, {"color": "rgba(255,255,255,.75)"}


# 2.2. Toggle Sidebar -------------------
@cbmanager.callback(
    Output("sidebar", "opened"),
    Output("page-content", "style"),
    Input("open-sidebar", "n_clicks"),
    [State("sidebar", "opened")],
    prevent_initial_call=True,
)
def toggle_draw(n_clicks, opened):
    """Toggle Sidebar
    When the Open Menu button is pressed, the sidebar toggled between opened/closed. This callback defines what content subsequently 
    displayed in the application user interface. 
    Input:  open-sidebar: Number of button clicks (int)
    Output: sidebar: toggled sidebar state (bool)
    Output: page-content: left-margin css style to accommodate sidebar state (style list)
    """
    if opened:
        left_margin = 0
    else:
        left_margin = gv.SIDEBAR_WIDTH
    return not opened, {"margin-left": left_margin}
