## @mainpage Total Environment Surveillance
#
# @section app_description Description The Total Environment Surveillance (TES) project,
# distinct from the Applied Genomics Initiative (AGI), delivers a high-throughput genomic
# assessment and diagnostics platform for routine biosecurity, environmental, and
# agricultural samples, enhancing CSIRO's methodology to process hundreds of samples
# rapidly with automated analytics and multi-species screening capabilities. It integrates
# sequencing and assembly of unavailable genomes into an expanding modular database,
# develops a retrospective evaluation module for enhanced risk assessment, and creates
# compliance dossiers to ensure regulatory adherence.
#
## @file app.py @brief Total Environment Surveillance
#
# @section app_dependencies Libraries/Modules
# @subsection app_dep_ Plotly dash imports
# - dash, dash.dcc, dash.Dash, dash.html, dash.Input, dash.Output,
#   dash.clientside_callback
# - dash_bootstrap_components
# @subsection app_dep_loc Local imports
# - scope \link global_vars \endlink
#
# @section app_environment App environment The following sections defines the style,
# layout and callbacks of the the Dash application
# @subsection app_env_css External CSS stylesheets
# @subsection app_env_java External JavaScript files
# @subsection app_dash Dash application

# @subsection app_callback Attach callbacks to app Callback function definitions are
# separated into files associated with their purpose. Callbacks class (\link
# callbacks::callback_manager::Callback \endlink) mimics the Dash callbacks decorators but
# it can be created independently of and then attached to the app object. The code in this
# section makes sure that the app uses all defined callbacks. All the callbacks for each
# page are attached to the app(see \link callbacks.py \endlink)
# - callbacks:
#   - \link navbar_callbacks \endlink
#   - \link plotly_callback \endlink

# @subsection app_lay Import app layout As with the
# callbacks, layout components are saved in different files. The code in this section
# combines these layouts to define the final app layout.
# - layout:
#   - \link layout_frame \endlink
#   - \link body \endlink
#   - \link sidebar \endlink
#   - \link layout_reactive_data \endlink
#
# @section app_connect Server connection Connect to the local or remote server.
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

# Note that the locally defined layout and callbacks are defined after the page registry is declared
import logging
from logging.config import dictConfig
from typing import List

import dash_bootstrap_components as dbc

# 1.1. Plotly dash imports -------------------
from dash import ClientsideFunction, Dash, Input, Output, clientside_callback, dcc, html

# set the flavour
from project.flavour import set_flavour

# 1.2. Local imports -------------------------
from scope import global_vars as gv

set_flavour()

# pylint: disable=unused-import
import project.api
from layout import reactive_data as rd
from project.flask_app import app as flask_app
from project.flask_app import require_login
from project.server import get_debug, get_host, get_port

# set up logging. The log level should be changed when going to production.
# use reduced logging for a particular logger
dictConfig(
    {
        "version": 1,
        "formatters": {
            "default": {
                "format": "[%(asctime)s] %(levelname)s in %(module)s: %(message)s",
            }
        },
        "handlers": {
            "wsgi": {
                "class": "logging.StreamHandler",
                "stream": "ext://flask.logging.wsgi_errors_stream",
                "formatter": "default",
            }
        },
        "root": {"level": "INFO", "handlers": ["wsgi"]},
    }
)

logging.getLogger("werkzeug").setLevel(logging.WARNING)


# -------------------------------------------
# 2. App environment
# -------------------------------------------
# 2.1 External stylesheet
external_stylesheets: List[str] = [
    dbc.themes.BOOTSTRAP,
    "https://fonts.googleapis.com/css?family=Open+Sans",
    "https://fonts.googleapis.com/css?family=Montserrat",
    dbc.icons.FONT_AWESOME,
]

# 2.2. External JavaScript files ------------
external_scripts: List[str] = [
    "https://code.jquery.com/jquery-3.4.1.min.js",
    "https://www.csiro.au/themes/default/js/csirotab.min.js",
]


# 2.3. Dash app -----------------------------
app = Dash(
    # __package__,
    __name__,
    use_pages=True,
    external_stylesheets=external_stylesheets, # type: ignore
    external_scripts=external_scripts, # type: ignore
    suppress_callback_exceptions=True,
    prevent_initial_callbacks=False,
    title=gv.APP_NAME,
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1.0"}
    ],
    server=flask_app,
    url_base_pathname="/",
)

from callbacks.demo_callbacks import cbmanager as demo_cbmanager

# 2.4. Attach callbacks to app -------------
# These need to be after app is declared so that the page registry is passed to the layout
from callbacks.framework_callbacks import cbmanager as framework_cbmanager
from callbacks.samples_callbacks import cbmanager as samples_cbmanager
from callbacks.species_callbacks import cbmanager as species_cbmanager

framework_cbmanager.attach_to_app(app)
demo_cbmanager.attach_to_app(app)
samples_cbmanager.attach_to_app(app)
species_cbmanager.attach_to_app(app)

# 2.5. Import app layout --------------------
from layout import layout_frame as lf

# 2.6. App layout ---------------------------
# Code to combine all layout defined in the local layout module
app.layout = html.Div(
    [
        # Uncomment EventListener to detect and respond to framework click events
        # An example callback is in callbacks.framework_callbacks.py and the example events
        # listened to is a click event that is defined in scope.global_vars.py
        # EventListener([
        lf.navbar,
        lf.content,
        # The dbc spinner is the only visible loading graphic;
        # The dcc loading spinner is hidden in the css and visible
        # "Loading data..." content has been added ::after.
        dcc.Loading(
            dbc.Spinner(
                [
                    # Note that no callback currently interacts with reactive data store below.
                    # This example demonstrates how to create a spinner element that triggers
                    # when reactive data elements change which becomes useful for data processing
                    # callbacks that take time to complete.
                    rd.rdata,
                ],
                id="loading-spinner",
                delay_hide=250,  # time in ms to delay dismissal of spinner (reduces glitches)
                fullscreen=True,
                spinner_style={
                    "color": gv.CSIRO_PAL[1],
                    "width": "3rem",
                    "height": "3rem",
                },
                fullscreen_style={"background-color": "#ffffff80"},
            ),
            className="loading-text",
            fullscreen=True,
            color=gv.CSIRO_PAL[1],
            style={"background-color": "transparent"},
        ),
        #     ],
        #     events=[gv.event], logging=True, id="el",
        # ),
    ]
)

# -------------------------------------------
# 3. Client side callbacks
# -------------------------------------------
clientside_callback(
    ClientsideFunction(namespace="clientside", function_name="detect_top_height"),
    Output("top-height", "data"),
    Output("top-trigger", "data"),
    Input("window-height", "data"),
    prevent_initial_call=True,
)

require_login(app)

# -------------------------------------------
# 4. Server connection
# -------------------------------------------
# # Main: Connect app to server
if __name__ == "__main__":
    # @brief Connect to local or remote server
    # @parameter debug boolean
    # @parameter port : host port
    # @parameter host : IP address
    app.run(host=get_host(), port=get_port(), debug=get_debug())
