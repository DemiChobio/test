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

# 1.1. Plotly dash imports ------------------
import dash
from dash import html
from dash.dependencies import Input, Output, State

# 1.2. Python imports -----------------------
import os, numpy as np 

# 1.3. Local imports ------------------------
from scope import global_vars as gv
from pages import sidebar as sb

from callbacks.callback_manager import CallbackManager
print("SIDEBAR INDEX:")
print(sb.sidebar_index)
cbmanager = CallbackManager()

# -------------------------------------------
# 2. Navbar callbacks 
# -------------------------------------------

# 2.1. Change sidebar -----------------------

@cbmanager.callback(
    # Output('sidebar-drawer', 'style'),
    [Output(sb, "style") for sb in list(np.unique(sb.sidebar_index[sb.sidebar_index != "Missing"]))],
    Output("toggle-div", 'style'),
    [Input('_pages_location', 'pathname')]
    
)
def display_sidebar(curr_path):
    """Hide/show sidebar
    When a navbar button is clicked on, it changes the application path url. This callback defines what content subsequently 
    displayed in the application sidebar.
    """
    print("*** Activate sidebar callback ***")

    print(np.unique(sb.sidebar_index[sb.sidebar_index != "Missing"]))

    sb_style = np.repeat({"display": "none"}, len(np.unique(sb.sidebar_index[sb.sidebar_index != "Missing"]))).tolist()
    print(sb_style)
    # curr_module = dash.page_registry.values()[:]["module"][dash.page_registry.values()[:]["relative_path"] ==  curr_path]
    # print(curr_module)

    i = 0
    for page in dash.page_registry.values():
        print("VALUES")
        print(page["relative_path"])
        if page["relative_path"] ==  curr_path:
            curr_module = os.path.splitext(page['module'])[1][1:]
            print(curr_module)
            if (sb.sidebar_index[i] == "Missing"):
                toggle_style = {"display": "none"}
            else:
                toggle_style = {"display": "inherit"}
                sb_style[sb_style == curr_module] = {"display": "inherit"}
        i=i+1
    sb_style.append(toggle_style)

    print(tuple(sb_style))
        
    return tuple(sb_style)


# 2.2. Sidebar Toggle -------------------
@cbmanager.callback(
    Output("sidebar", "style"),
    Output("sidebar", "opened"),
    Output("page-content", "style"),
    Output("toggle-button", "style"),
    Output("toggle-button", "children"),
    [Input('_pages_location', 'pathname')],
    Input("toggle-button", "n_clicks"),
    [State("sidebar", "opened")],
    prevent_initial_call=True,
)
def toggle_draw(curr_path, n_clicks, opened):
    """Sidebar Toggle
    When the Open Menu button is pressed, the sidebar toggled between opened/closed. This callback defines what content subsequently 
    displayed in the application user interface. 
    Input:  open-sidebar: Number of toggle button clicks (int)
    Output: sidebar: toggled sidebar state (bool)
    Output: page-content: left-margin css style to accommodate sidebar state (style list)
    """

    # Check which input triggered callback
    changed_id = [p['prop_id'] for p in dash.callback_context.triggered][0]

    # If toggle button triggered the callback
    if 'toggle-button' in changed_id:

        if opened:
            left_margin = 0
            transition = "margin-left 0.35s ease, border-color 0.38s"
            toggle_icon = html.I(className='fas fa-angle-right')
            toggle_style = {"marginLeft": "-3px", "borderColor": "#E8EAEC", "borderLeftColor": "transparent", 
                            "transition": transition}
        else:
            left_margin = gv.SIDEBAR_WIDTH
            transition = "margin-left 0.28s ease"
            toggle_icon = html.I(className='fas fa-angle-left')
            toggle_style = {"marginLeft": left_margin - 40, "borderColor": "transparent", "transition": transition}
        return {"display": "inherit"}, not opened, {"marginLeft": left_margin, "transition": transition}, toggle_style, toggle_icon
    
    else:

        i = 0
        for page in dash.page_registry.values():
            print("VALUES")
            print(page["relative_path"])
            if page["relative_path"] ==  curr_path:
                curr_module = os.path.splitext(page['module'])[1][1:]
                print(curr_module)
                if (sb.sidebar_index[i] == "Missing"):
                    sidebar_open = False
                    sidebar_style = {"display": "none"}
                    left_margin = 0
                    transition = "margin-left 0.35s ease, border-color 0.38s"
                    toggle_icon = html.I(className='fas fa-angle-right')
                    toggle_style = {"marginLeft": "-3px", "borderColor": "#E8EAEC", "borderLeftColor": "transparent", 
                                    "transition": transition}
                else:
                    sidebar_open = True
                    sidebar_style = {"display": "inherit"}
                    left_margin = gv.SIDEBAR_WIDTH
                    left_margin = gv.SIDEBAR_WIDTH
                    transition = "margin-left 0.28s ease"
                    toggle_icon = html.I(className='fas fa-angle-left')
                    toggle_style = {"marginLeft": left_margin - 40, "borderColor": "transparent", "transition": transition}
            i = i+1

        return sidebar_style, sidebar_open, {"marginLeft": left_margin, "transition": transition}, toggle_style, toggle_icon

