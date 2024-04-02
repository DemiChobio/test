##
# @file layout_frame.py
# @brief Layout framework
# Creates the html layout framework for the application.
#
# @section lay_frm_dependencies Libraries/Modules
# @subsection lay_frm_py_imports Plotly dash imports
# - dash_core_components
# - dash_html_components
# - dash-bootstrap-components 0.3.0 or later
# @subsection lay_frm_imports Local imports
# - \link home.py \endlink
# - \link example_page.py \endlink
#
# @section lay_frm_1 Layout for the navigation bar
# Placeholder for the navigation bar (layout_frame.navbar)
#
# @section lay_frm_2 Layout for Dashboard component
# The placeholder (layout_frame.content) combines all the layout objects
#
# @section lay_frm_author Author(s)
# - Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Date: 16/08/2021
# - Last updated by: Louise Ord
# - Last update date: 17/09/2021
# Copyright: CSIRO 2021



# 1. Libraries ------------------------------
# import logging
# 1.1. Dash imports -------------------------
from dash import dcc, html
import dash_bootstrap_components as dbc    
import dash_mantine_components as dmc 

# 1.2. Local imports -------------------------
from scope import global_vars as gv
from pages import home as lt1
from pages import example_page as lt2

# log = logging.getLogger(__name__)

# 2. Navbar layout --------------------------
navbar = dbc.Navbar(
    [
        dbc.Row(
            [
                dbc.NavbarBrand(
                    dbc.Row(
                        [
                            html.Div(
                                [gv.APP_NAME],
                                className="navbar-text",
                            )     
                        ],
                        align="center",
                        className="g-0" # No gutter
                    ),
                    style = {"width": str(gv.SIDEBAR_WIDTH) + "px"}
                ),
                dbc.Collapse(
                    [
                        dbc.Nav(
                            [
                                dbc.NavItem(
                                    dbc.NavLink(html.I(className='fas fa-bars', style={"display": 'inline-block'}), id="open-sidebar", n_clicks=0)),
                                dbc.NavItem(
                                    dbc.NavLink(gv.TAB_NAMES[0], id="btn-home", href=gv.APP_URL+gv.TAB_URLS[0]),
                                    id="tab-home"),
                                dbc.NavItem(
                                    dbc.NavLink(gv.TAB_NAMES[1], id="btn-example", href=gv.APP_URL+gv.TAB_URLS[1]),
                                    id="tab-example"),
                            ],
                            className="ml-auto", 
                            navbar=True),    
                    ],                
                    id="navbar-collapse",
                    navbar=True, 
                    is_open=True,    
                )
            ],
            align="center",
            className="g-0" # No gutter
        ),      
    ],
    color="dark",
    dark=True,
    fixed="top",
)

# 3. Dashboard content ----------------------
content = dbc.Container(
    [
        dcc.Location(id='url', refresh=False),
        dmc.Drawer(
            children = [
                html.Div(
                    [
                        lt1.sidebar,
                    ],
                    id = 'home-sidebar',
                    style = {"display": "block"}
                ),
                html.Div(
                    [
                        lt2.sidebar,
                    ],
                    id = 'example-sidebar',
                    style = {"display": "none"}
                ),
            ],
            id="sidebar",
            size=gv.SIDEBAR_WIDTH,
            withOverlay = False,
            withCloseButton = False,
            padding="md",
            opened=True,
            zIndex=1000,
        ),
        html.Div(
            [
                html.Div(
                    [
                        lt1.body,
                    ],
                    id = 'home-content',
                    style = {"display": "block"}
                ),
                html.Div(
                    [
                        lt2.body,
                    ],
                    id = 'example-content',
                    style = {"display": "none"}
                ),
            ],
            id = "page-content",
            style = {"margin-left": gv.SIDEBAR_WIDTH},
        ),
    ],
    fluid=True,)

