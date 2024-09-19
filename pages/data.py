"""define the data page"""

import dash
import dash_bootstrap_components as dbc
from dash import html

from scope import global_vars as gv
from utils.functions import footer

dash.register_page(__name__, title=gv.APP_NAME, path="/data", order=2)

layout = html.Div(
    [
        dbc.Row(
            dbc.Col(
                html.Div(id="output-data-upload"),
            )
        ),
        footer(),
    ]
)
