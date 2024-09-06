"""define the data page"""

import dash
from dash import dcc, html

from scope import global_vars as gv
from utils.functions import figure_from_df, get_df

dash.register_page(__name__, title=gv.APP_NAME, path="/map", order=3)

layout = html.Div(
    className="row",
    children=html.Div(
        className="col",
        id="output-data-upload",
        children=dcc.Graph(
            id="map-page-graph",
            figure=figure_from_df(get_df()),
            style={"height": "80vh"},
        ),
    ),
)
