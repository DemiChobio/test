##
# @file framework_callbacks.py
# @brief Framework callbacks:
# Dash callbacks that respond to interactions with the application
# framework.
#
# @section framework_callback_dependencies Libraries/Modules
# @subsection framework_callback_plotly Plotly dash imports
# - dash_html_components
# - dash.dependencies
# @subsection framework_callback_python Python imports
# - numpy
# @subsection framework_callback_local Local imports
# - callbacks.callback_manager (\link callback_manager.py \endlink)
# - global_vars
# - pages sidebar
# - pages body
#
# @section framework_callback_clb framework callbacks
# @subsection framework_callback_clb_1 Framework click events
# If the EventListener in app.py is uncommented, all click events in the
# UI are detected and printed
# @subsection framework_callback_clb_2 Sidebar scroll height
# Change sidebar scroll height when window size changes
# opened/closed. This callback defines what content subsequently
# displayed in the application user interface. The style of the toggle
# button depends on whether the menu is open or closed as well as what
# page is currently selected in the framework menu.
# @subsection framework_callback_clb_3 Change page content
# Changes content shown and hidden in the UI sidebar and body of the page
# @subsection framework_callback_clb_4 Sidebar toggle
# When the Menu button is pressed, the sidebar toggles between
# opened/closed. This callback defines what content subsequently
# displayed in the application user interface. The style of the toggle
# button depends on whether the menu is open or closed as well as what
# page is currently selected in the framework menu.
#
# @section framework_callback_author Author(s)
# - Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Date: 16/08/2021
# - Last updated by: Louise Ord
# - Last update date: 17/07/2024
#
# Copyright (c) 2021 CSIRO

# -------------------------------------------
# 1. Libraries/Modules
# -------------------------------------------

import time
from typing import Any

# 1.1. Plotly dash imports ------------------
import dash

# 1.2. Python imports -----------------------
import numpy as np
from dash import html
from dash.dependencies import Input, Output, State

from callbacks.callback_manager import CallbackManager
from layout import sidebar as sb

# 1.3. Local imports ------------------------
from scope import global_vars as gv

cbmanager = CallbackManager()

# -------------------------------------------
# 2. framework callbacks
# -------------------------------------------


# 2.1. Framework click events ---------------
@cbmanager.callback(Input("el", "n_events"), [State("el", "event")])
def click_event(n_events, e) -> None:
    """store the state of click events"""
    if e is not None:
        print(
            ",".join(f"{prop} is '{e[prop]}' " for prop in gv.event["props"])
            + f" (number of clicks is {n_events})"
        )


# 2.2. Window height store ------------------
@cbmanager.callback(
    Output("window-height", "data"),
    Input("breakpoints", "heightBreakpoint"),
    State("breakpoints", "height"),
)
def store_window_height(
    breakpoint_name: str | None, breakpoint_height: int | None
) -> int:
    """store the window height"""
    time.sleep(0.75)

    if (breakpoint_name is None) or (breakpoint_height is None):
        return dash.no_update
    return breakpoint_height


# 2.2. Sidebar scroll height ----------------
@cbmanager.callback(
    Output("sidebar-scroll", "h"),
    Output("body-scroll", "h"),
    Input("top-trigger", "data"),
    State("top-height", "data"),
    State("window-height", "data"),
    State("breakpoints", "height")
)
def sidebar_scroll_height(
    _top_trigger: int, top_height: int, window_height: int | None, breakpoint_height: int
) -> tuple[Any | int, Any | int]:
    """set sidebar scroll height"""
    if window_height is None:
        window_height = breakpoint_height
        top_height = 65
    sidebar_scroll = window_height - top_height - 45
    body_scroll = window_height - top_height
    return sidebar_scroll, body_scroll


# 2.3. Change page content ------------------


@cbmanager.callback(
    [
        Output(sb, "style")
        for sb in np.unique(list(filter(("Missing").__ne__, sb.sidebar_index)))
    ],
    Output("toggle-div", "style"),
    [Input("url", "pathname")],
)
def display_body(curr_path):
    """Hide/show pages in body content
    When a framework button is clicked on, it changes the application path url. This
    callback defines what content subsequently displayed in the body of the application.
    """

    sb_unique = list(np.unique(list(filter(("Missing").__ne__, sb.sidebar_index))))
    sb_style = np.repeat({"display": "none"}, len(sb_unique)).tolist()

    i = 0
    toggle_style = {"display": "none"}

    for page in dash.page_registry.values():

        page_path = page["relative_path"].rsplit(", ", 1)
        if len(page_path) == 1:
            page_path = page_path[0]
        else:
            page_path = page_path[1]

        if page_path == curr_path:

            if sb.sidebar_index[i] == "Missing":
                toggle_style = {"opacity": 0}
            else:
                j = sb_unique.index(sb.sidebar_index[i])
                toggle_style = {"opacity": 1}
                sb_style[j] = {"display": "inherit", "width": "100%"}
        i = i + 1

    sb_style.append(toggle_style)

    return tuple(sb_style)


# 2.4. Sidebar Toggle -------------------
@cbmanager.callback(
    Output("sidebar", "style"),
    Output("sidebar", "opened"),
    Output("page-content", "style"),
    Output("toggle-button", "style"),
    Output("toggle-button", "children"),
    Input("url", "pathname"),
    Input("toggle-button", "n_clicks"),
    [State("sidebar", "opened")],
    prevent_initial_call=True,
)
def toggle_draw(curr_path, _n_clicks, sb_opened):
    """Sidebar Toggle
    When the sidebar toggle button is pressed, the sidebar is toggled between opened/closed.
    This callback defines the style of the sidebar and toggle button and also what content is
    subsequently displayed in the sidebar in the application user interface.
    The sidebar style is also defined by the currently linked page so, since an element
    can only be the output of a single callback, a page location change will also trigger this
    callback.
    """

    # Check which input triggered callback
    changed_id = [p["prop_id"] for p in dash.callback_context.triggered][0]

    if "toggle-button" in changed_id:
        # If toggle button triggered the callback
        if sb_opened:
            left_margin = 0
            transition = "margin-left 0.35s ease, border-color 0.38s"
            toggle_icon = html.I(className="fas fa-angle-right")
            toggle_style = {
                "marginLeft": "-3px",
                "borderColor": "#E8EAEC",
                "borderLeftColor": "transparent",
                "transition": transition,
            }
        else:
            left_margin = gv.SIDEBAR_WIDTH
            transition = "margin-left 0.28s ease"
            toggle_icon = html.I(className="fas fa-angle-left")
            toggle_style = {
                "marginLeft": left_margin - 40,
                "borderColor": "transparent",
                "transition": transition,
            }
        return (
            {"display": "inherit"},
            not sb_opened,
            {"marginLeft": left_margin, "transition": transition},
            toggle_style,
            toggle_icon,
        )

    else:
        # If a framework page change triggered the callback
        i = 0

        sidebar_open = False
        sidebar_style = {"display": "none"}
        left_margin = 0
        transition = "margin-left 0.35s ease, border-color 0.38s"
        toggle_icon = html.I(className="fas fa-angle-right")
        toggle_style = {
            "marginLeft": "-3px",
            "borderColor": "#E8EAEC",
            "borderLeftColor": "transparent",
            "transition": transition,
        }

        for page in dash.page_registry.values():

            page_path = page["relative_path"].rsplit(", ", 1)
            if len(page_path) == 1:
                page_path = page_path[0]
            else:
                page_path = page_path[1]

            if page_path == curr_path:

                if sb.sidebar_index[i] != "Missing":
                    sidebar_open = True
                    sidebar_style = {"display": "inherit"}
                    left_margin = gv.SIDEBAR_WIDTH
                    left_margin = gv.SIDEBAR_WIDTH
                    transition = "margin-left 0.28s ease"
                    toggle_icon = html.I(className="fas fa-angle-left")
                    toggle_style = {
                        "marginLeft": left_margin - 40,
                        "borderColor": "transparent",
                        "transition": transition,
                    }
            i = i + 1

        return (
            sidebar_style,
            sidebar_open,
            {"marginLeft": left_margin, "transition": transition},
            toggle_style,
            toggle_icon,
        )
