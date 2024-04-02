##
# @mainpage Dash Application
#
# @section app_description Description
# A dashboard web-application.
#
##
# @file app.py
# @brief Hydraspectra web application definition
#
#
# @section app_dependences Libraries/Modules
# @subsection app_dep_ Plotly dash imports
# - dash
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
import json
# import logging.config
# import logging

# 1.1. Plotly dash imports -------------------
import dash
from dash import dcc  
from dash import html
import dash_bootstrap_components as dbc     

# 1.2. Local imports -------------------------
from scope import global_vars as gv

from layout import layout_frame as lf
# from layout import layout_login as ll
# from layout import reactive_data as rd

# from callbacks.login_callbacks import cbmanager as login_cbmanager
from callbacks.navbar_callbacks import cbmanager as navbar_cbmanager

# from callbacks.widget_callbacks import cbmanager as widget_cbmanager
# from callbacks.plotly_callbacks import cbmanager as plotly_cbmanager
# from callbacks.download_callbacks import cbmanager as download_cbmanager
# from callbacks.obs_callbacks import cbmanager as obs_cbmanager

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
    "http://code.jquery.com/jquery-3.4.1.min.js",
    'https://www.csiro.au/themes/default/js/csirotab.min.js'
    ]


# with open('logging.conf.json') as reader:
#     logging_conf = json.load(reader)
# logging.config.dictConfig(logging_conf)

# _log_root = logging.getLogger()

# log = logging.getLogger(__name__)
# LOG_LEVEL = log.level
# log_handler = log.handlers[0]

# 2.3. Dash app -----------------------------
app = dash.Dash(
    __name__,
    # use_pages=True,
    external_stylesheets=external_stylesheets,
    external_scripts=external_scripts,
    suppress_callback_exceptions=True,
    prevent_initial_callbacks=True,
    title="Dash Application",
    meta_tags=[
        {"name": "viewport",
            "content": "width=device-width, initial-scale=1.0"}
    ],
)

# app.logger.removeHandler(app.logger.handlers[-1])
# app.logger.addHandler(log_handler)
# app.logger.setLevel(LOG_LEVEL)

# app.logger.info(f'{app.title} app')

# app.logger.debug('app logger debug')
# app.logger.info('app logger info')
# app.logger.warning('app logger warning')
# app.logger.error('app logger error')
# app.logger.critical('app logger critical')

# _log_root.info('root logger info')
# _log_root.debug('root logger debug')
# _log_root.warning('root logger warning')
# _log_root.error('root logger error')
# _log_root.critical('root logger critical')

# 2.4. Attach callbacks to app---------------
# login_cbmanager.attach_to_app(app)
navbar_cbmanager.attach_to_app(app)

# widget_cbmanager.attach_to_app(app) 
# plotly_cbmanager.attach_to_app(app) 
# download_cbmanager.attach_to_app(app)
# obs_cbmanager.attach_to_app(app)


# 2.5. App layout  --------------------------
# # Code to combine all layout defined in the local layout module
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
    #   
    # @brief Connect to local or remote server
    # @parameter debug boolean
    # @parameter port : host port
    # @parameter host : IP address

    # _log_root.critical(f'logging: logger={_log_root.name} | level={logging.getLevelName(_log_root.level)}')

    # # Manually hack the root logger level
    # LOG_LEVEL = logging.DEBUG
    # _log_root.setLevel(LOG_LEVEL)
    # _log_root.error(f'error message check: name={_log_root.name} | level={logging.getLevelName(_log_root.level)}')
    # _log_root.warning(f'warning message check: name={_log_root.name} | level={logging.getLevelName(_log_root.level)}')
    # _log_root.info(f'info message check: name={_log_root.name} | level={logging.getLevelName(_log_root.level)}')
    # _log_root.debug(f'debug message check: name={_log_root.name} | level={logging.getLevelName(_log_root.level)}')

    # # Manually hack the Dash 'werkzeug' logger level
    # _log_werkzeug = logging.getLogger('werkzeug')
    # _log_werkzeug.setLevel('WARN')

    # app.logger.critical(f'app logger check: name={app.logger.name} | level={logging.getLevelName(app.logger.level)}')
    app.run_server(
        debug=True,
        port=5001, host='0.0.0.0',
        dev_tools_hot_reload=True,
        dev_tools_silence_routes_logging=True
    )
