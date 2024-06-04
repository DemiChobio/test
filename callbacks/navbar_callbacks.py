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
# @subsection navbar_callback_python Python imports
# - numpy
# @subsection navbar_callback_local Local imports
# - callbacks.callback_manager (\link callback_manager.py \endlink)
# - global_vars
# - pages sidebar
# - pages body
# 
# @section navbar_callback_clb Navbar callbacks 
# @subsection navbar_callback_clb_1 Change page content
# Changes content shown and hidden in the UI sidebar and body of the page
# @subsection navbar_callback_clb_2 Sidebar toggle
# When the Menu button is pressed, the sidebar toggles between 
# opened/closed. This callback defines what content subsequently 
# displayed in the application user interface. The style of the toggle
# button depends on whether the menu is open or closed as well as what 
# page is currently selected in the navbar menu.
#
# @section navbar_callback_clb Body callbacks 
# @subsection navbar_callback_clb_1 Change body
# Changes page shown and hidden in the body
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
import numpy as np 

# 1.3. Local imports ------------------------
from scope import global_vars as gv
from layout import sidebar as sb
from layout import body as bd

from callbacks.callback_manager import CallbackManager
cbmanager = CallbackManager()

# -------------------------------------------
# 2. Navbar callbacks 
# -------------------------------------------

# 2.1. Change page content ------------------

@cbmanager.callback(
    [Output(pg, "style") for pg in bd.page_index],
    [Output(sb, "style") for sb in np.unique(list(filter(("Missing").__ne__, sb.sidebar_index)))],
    Output("toggle-div", 'style'),
    Output("page-error", 'style'),
    [Input('url', 'pathname')]
    
)
def display_body(curr_path):
    """Hide/show pages in body content
    When a navbar button is clicked on, it changes the application path url. This callback defines what content subsequently 
    displayed in the body of the application.
    """

    print("Whyyyyyyy")

    print("current path")
    print(curr_path)

    sb_unique = list(np.unique(list(filter(("Missing").__ne__, sb.sidebar_index))))

    bd_style = np.repeat({"display": "none"}, len(bd.page_index)).tolist()
    sb_style = np.repeat({"display": "none"}, len(sb_unique)).tolist()

    i = 0
    page_exists = False
    toggle_style = {"display": "none"}

    for page in dash.page_registry.values():

        page_path = page["relative_path"].rsplit(', ', 1)       
        if len(page_path) == 1:
            page_path = page_path[0]
        else:
            page_path = page_path[1]


        # if page["relative_path"] ==  curr_path:
        if page_path ==  curr_path:

            print("page path 3")
            print(page_path)

            page_exists = True

            if (sb.sidebar_index[i] == "Missing"):
                toggle_style = {"display": "none"}
            else:
                j = sb_unique.index(sb.sidebar_index[i])
                toggle_style = {"display": "inherit"}
                sb_style[j] = {"display": "inherit"}
            bd_style[i] = {"display": "inherit"}
        i=i+1
    bd_style.extend(sb_style)
    bd_style.append(toggle_style)
    bd_style.extend([{"display": "none"}])

    if (page_exists):
        return tuple(bd_style)
    else:
        n_elements = len(bd.page_index) + len(np.unique(list(filter(("Missing").__ne__, sb.sidebar_index)))) + 1
        return_style = np.repeat({"display": "none"}, n_elements).tolist()
        return_style.extend([{"display": "inherit"}])
        return return_style

# 2.2. Sidebar Toggle -------------------
@cbmanager.callback(
    Output("sidebar", "style"),
    Output("sidebar", "opened"),
    Output("page-content", "style"),
    Output("toggle-button", "style"),
    Output("toggle-button", "children"),
    Input('url', 'pathname'),
    Input("toggle-button", "n_clicks"),
    [State("sidebar", "opened")],
    prevent_initial_call=True,
)
def toggle_draw(curr_path, n_clicks, sb_opened):
    """Sidebar Toggle
    When the sidebar toggle button is pressed, the sidebar is toggled between opened/closed. 
    This callback defines the style of the sidebar and toggle button and also what content is 
    subsequently displayed in the sidebar in the application user interface.
    The sidebar style is also defined by the currently linked page so, since an element
    can only be the output of a single callback, a page location change will also trigger this 
    callback.
    """

    # Check which input triggered callback
    changed_id = [p['prop_id'] for p in dash.callback_context.triggered][0]

    if 'toggle-button' in changed_id:
        # If toggle button triggered the callback
        if sb_opened:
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
        return {"display": "inherit"}, not sb_opened, {"marginLeft": left_margin, "transition": transition}, toggle_style, toggle_icon
    
    else:
        # If a navbar page change triggered the callback
        i = 0

        sidebar_open = False
        sidebar_style = {"display": "none"}
        left_margin = 0
        transition = "margin-left 0.35s ease, border-color 0.38s"
        toggle_icon = html.I(className='fas fa-angle-right')
        toggle_style = {"marginLeft": "-3px", "borderColor": "#E8EAEC", "borderLeftColor": "transparent", 
                        "transition": transition}

        for page in dash.page_registry.values():

            page_path = page["relative_path"].rsplit(', ', 1)
            if len(page_path) == 1:
                page_path = page_path[0]
            else:
                page_path = page_path[1]

            if  page_path ==  curr_path:

                print("page path 4")
                print(page_path)
 
                if (sb.sidebar_index[i] != "Missing"):
                    sidebar_open = True
                    sidebar_style = {"display": "inherit"}
                    left_margin = gv.SIDEBAR_WIDTH
                    left_margin = gv.SIDEBAR_WIDTH
                    transition = "margin-left 0.28s ease"
                    toggle_icon = html.I(className='fas fa-angle-left')
                    toggle_style = {"marginLeft": left_margin - 40, "borderColor": "transparent", "transition": transition}
            i = i+1
            
        return sidebar_style, sidebar_open, {"marginLeft": left_margin, "transition": transition}, toggle_style, toggle_icon



