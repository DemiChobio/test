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
# - dash_mantine_components
# @subsection lay_frm_imports Local imports
# - \link home.py \endlink
# - \link example_page.py \endlink
#
# @section lay_frm_defs Page layout definitions
# @subsection lay_frm_defs_s Python imports
#
# @section lay_frm_1 Layout for the navigation bar
# Placeholder for the navigation bar (layout_frame.navbar)
#
# @section lay_frm_2 Layout for dashboard content
# The placeholder (layout_frame.content) combines all the layout objects
#
# @section lay_frm_author Author(s)
# - Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Date: 16/08/2021
# - Last updated by: Louise Ord
# - Last update date: 17/09/2021
# Copyright: CSIRO 2021



# 1. Libraries --------------------------------

# 1.1. Dash imports ---------------------------
from dash import html, dcc
import dash_bootstrap_components as dbc    
import dash_mantine_components as dmc 
from dash_breakpoints import WindowBreakpoints

# 1.2. Local imports ---------------------------
from scope import global_vars as gv
from layout import sidebar as sb
from layout import body as bd

# 2. Page definitions --------------------------
# This framework doesn't using built in the dash 
# page container because the relative links don't 
# work with Posit Connect vanity urls.

# print(dash.page_registry.values())

# 3. Navigation bar (navbar)layout -------------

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
                            bd.navlink_list,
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

# 4. Content layout ----------------------------
content = html.Div(
    [
        dcc.Location(id='url', refresh=False),
        # This is so that window display size changes can trigger changes to the user interface
        WindowBreakpoints(
                id="breakpoints",
                # Define the width breakpoint thresholds
                widthBreakpointThresholdsPx=list(range(100, 3210, 10)),
                # And their name, note that there is one more name than breakpoint thresholds
                widthBreakpointNames=["br" + str(s) for s in list(range(1, 313))],
                # Define the height breakpoint thresholds
                heightBreakpointThresholdsPx=list(range(50, 3160, 10)),
                # And their name, note that there is one more name than breakpoint thresholds
                heightBreakpointNames=["br" + str(s) for s in list(range(1, 313))],

        ),

        dmc.Drawer(
            children = [

                dmc.ScrollArea(
                    offsetScrollbars=True,
                    type="scroll",
                    id = "sidebar-scroll",
                    h= 900,
                    children = [

                        html.Div(
                            [
                                sb.sidebar
                            ],
                            # style = {"display": "block"}
                        )
                    ]
                )

                # html.Div(
                #     [
                #         sb.sidebar
                #     ],
                #     style = {"display": "block"}
                # )
            ],
            id="sidebar",
            size=gv.SIDEBAR_WIDTH,
            withOverlay = False,
            withCloseButton = False,
            lockScroll=False,
            padding="md",
            opened=True,
            zIndex=1000,
        ),

        html.Div(
            [
                html.Button(html.I(className='fas fa-angle-left'), 
                    style={"display": 'inline-block', "marginLeft": sb.sb_width - 40}, 
                    id='toggle-button', className = "sb-toggle", n_clicks=0),
            ],
            id='toggle-div'
        ),

        dmc.ScrollArea(
            offsetScrollbars=True,
            type="scroll",
            id = "body-scroll",
            h= 900,
            children = [html.Div(
                [
                    bd.body
                ],
                id = "page-content",
                style = {"marginLeft": sb.sb_width}
            )]
        )
    ]
)
