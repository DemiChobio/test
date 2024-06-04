##
# @mainpage CSIRO branded Dash Application
#
# @section app_description Description
# A dashboard web-application.
#
##
# @file app.py
# @brief CSIRO branded web application definition
#
# @section app_dependences Libraries/Modules
# @subsection app_dep_ Plotly dash imports
# - dash, dash.dcc, dash.Dash, dash.html
# - dash_bootstrap_components
# @subsection app_dep_loc Local imports
# - scope \link global_vars \endlink
# - layout:
#   - \link layout_frame \endlink 
#   - \link layout_login \endlink 
#   - \link layout_reactive_data \endlink 
# - callbacks:
#   - \link login_callback \endlink 
#   - \link navbar_callbacks \endlink 
#   - \link widget_callbacks \endlink 
#   - \link plotly_callbacks \endlink 
#   - \link download_callbacks \endlink 
#   - \link obs_callbacks \endlink 
# @subsection app_dep_loc Python imports
#   - os
#
# @section app_enviroment App environment
# The following sections defines the style, layout and callbacks of the
# the Dash application
# @subsection app_env_css External CSS stylesheets
# @subsection app_env_java External JavaScript files
# @subsection app_dash Dash application
# @subsection app_callback Attach callbacks to app
# Callback function definitions are separated into files associated with their purpose.
# Callbacks class (\link callbacks.py \endlink) mimics the Dash callbacks decorators
# but it can be created independently of and then attached to the app object. 
# The code in this section makes sure that the app uses all defined callbacks.
# All the callbacks for each page are attached to the app(see \link callbacks.py \endlink)
# @subsection app_lay App layout
# As with the callbacks, layout components are saved in different files.
# The code in this section combines these layouts to define the final app layout. 
#
# @section app_connect Server connection
# Connect to the local or remote server. 
#
# @section app_author Author(s)
# - Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Magda Guglielmo (IMT, Eveleigh) <magda.guglielmo@csiro.au>
# - Created at: 24/02/2024
# - Last updated by: Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Last update date: 24/02/2024
#
# Copyright (c) 2024 CSIRO

# -------------------------------------------
# 1. Libraries
# -------------------------------------------

# 1.1. Plotly dash imports -------------------
from dash import dcc, Dash, html
import dash_bootstrap_components as dbc     
from dash.dependencies import Input, Output

# 1.2. Local imports -------------------------
from scope import global_vars as gv
from layout import reactive_data as rd

# 1.3. Python imports -------------------
import os

# -------------------------------------------
# 2. App environment
# -------------------------------------------
# 2.1 External stylesheet 
external_stylesheets = [
    dbc.themes.BOOTSTRAP,
    "https://fonts.googleapis.com/css?family=Open+Sans",
    "https://fonts.googleapis.com/css?family=Montserrat",
    dbc.icons.FONT_AWESOME
    ]
                  
# 2.2. External JavaScript files ------------
external_scripts = [
    "https://code.jquery.com/jquery-3.4.1.min.js",
    'https://www.csiro.au/themes/default/js/csirotab.min.js',
    ]

# 2.3. Dash app -----------------------------
app = Dash(
    # __package__,
    __name__,
    use_pages=True,
    external_stylesheets=external_stylesheets,
    external_scripts=external_scripts,
    suppress_callback_exceptions=True,
    prevent_initial_callbacks=True,
    # url_base_pathname=gv.APP_PATH,
    title=gv.APP_NAME,
    meta_tags=[
        {"name": "viewport",
         "content": "width=device-width, initial-scale=1.0"}
    ],
)

# 2.4. Import layout amd callbacks ----------
# These need to be after app is declared so that the page registry is passed to the layout

from layout import layout_frame as lf
from callbacks.navbar_callbacks import cbmanager as navbar_cbmanager
navbar_cbmanager.attach_to_app(app)

# 2.6. App layout ---------------------------
# Code to combine all layout defined in the local layout module
app.layout = html.Div([
    lf.navbar,
    lf.content, 
    # The dbc spinner is the only visible loading graphic;
    # The dcc loading spinner is hidden in the css and visible
    # "Loading data..." content has been added ::after.
    dcc.Loading(
        dbc.Spinner(
            [
                rd.rdata,
            ],
            id="loading-spinner",
            delay_hide=250,  # time in ms to delay dismissal of spinner (reduces glitches)
            fullscreen=True,
            spinner_style={"color": gv.CSIRO_PAL[1], "width": "3rem", "height": "3rem"},
            fullscreen_style={"background-color": "#ffffff80"}),
        className="loading-text",
        fullscreen=True,
        color=gv.CSIRO_PAL[1],
        style={"background-color": "transparent"}
    )
])

# -------------------------------------------
# 3. Server connection
# -------------------------------------------
# # Main: Connect app to server
if __name__ == '__main__':
    # @brief Connect to local or remote server
    # @parameter debug boolean
    # @parameter port : host port
    # @parameter host : IP address
    app.run_server(
        debug=True,
        port=5001, host='0.0.0.0',
        dev_tools_hot_reload=True,
        dev_tools_silence_routes_logging=True
    )