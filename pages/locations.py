"""define the data page"""

import dash
import dash_bootstrap_components as dbc
from dash import dcc, html

from scope import global_vars as gv
from utils.functions import footer

dash.register_page(__name__, title=gv.APP_NAME, path="/data", order=2)

layout = html.Div(
    [
        dbc.Row(dbc.Col(html.H3("locations data", className="text-center"))),
        # with with an upload section
        dbc.Row(
            dbc.Col(
                dcc.Upload(
                    id="upload-data",
                    children=html.Div(
                        [
                            "Drag and Drop or ",
                            html.A("Select Files", className="link-underline-primary"),
                        ]
                    ),
                    # define the style for the upload area
                    style={
                        "width": "100%",
                        "height": "60px",
                        "lineHeight": "60px",
                        "borderWidth": "1px",
                        "borderStyle": "dashed",
                        "borderRadius": "5px",
                        "textAlign": "center",
                        "margin": "10px",
                    },
                    # Allow multiple files to be uploaded
                    multiple=True,
                ),
            ),
        ),
        dbc.Row(
            dbc.Col(
                html.Div(id="output-data-upload"),
            )
        ),
        footer(),
    ]
)
