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
# 1.1. Dash imports -------------------------
import dash
from dash import html, dcc
import dash_bootstrap_components as dbc    
import dash_mantine_components as dmc 

# 1.2. Local imports -------------------------
from scope import global_vars as gv
from pages import sidebar as sb

# 2. Navbar layout --------------------------

# 2.1. Define navbar page link list ---------
# print(dash.page_registry.values())
navlink_list_page = []
for page in dash.page_registry.values():
    navlink_list_page.append(dbc.NavItem(dbc.NavLink(f"{page['name']}", href = page["relative_path"])))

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
                            navlink_list_page,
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
    class_name = "relative-top",
)

# 3. Dashboard content ----------------------
content = html.Div(
    [
        dcc.Location(id='url', refresh=False),

        dmc.Drawer(
            children = [
                html.Div(
                    [
                        sb.sidebar
                    ],
                    style = {"display": "block"}
                )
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
                html.Button(html.I(className='fas fa-angle-left'), 
                    style={"display": 'inline-block', "margin-left": gv.SIDEBAR_WIDTH - 40}, 
                    id='toggle-button', className = "sb-toggle", n_clicks=0),
            ],
            id='toggle-div'
        ),

        html.Div(
            [
                dash.page_container,
            ],
            id = "page-content",
            style = {"marginLeft": gv.SIDEBAR_WIDTH}
        )
    ]
)
