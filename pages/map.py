"""define the data page"""

import dash
import dash_bootstrap_components as dbc
from dash import dcc

from scope import global_vars as gv
from utils.functions import figure_from_df, get_df

dash.register_page(__name__, title=gv.APP_NAME, path="/map", order=3)

layout = dbc.Row(
    dbc.Col(
        dcc.Graph(
            id="map-page-graph",
            figure=figure_from_df(get_df()),
            style={"height": "80vh"},
        ),
    ),
)
