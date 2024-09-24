"""define the demo page of the TES application"""

import logging

import dash
import dash_bootstrap_components as dbc
from dash import dash_table, dcc, html

from scope import global_vars as gv
from utils.functions import (
    columns_from_df,
    figure_from_df,
    footer,
    get_sample_df,
    get_species_df,
    records_from_df,
)

logger = logging.getLogger(__name__)

dash.register_page(__name__, title=gv.APP_NAME, path="/", order=1)

layout = dbc.Container(
    fluid=True,
    children=[
        dbc.Row(dbc.Col(html.H2("TES Demo", className="text-center"))),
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
                dcc.Graph(id="map-graph", figure=figure_from_df(get_sample_df())),
            ),
        ),
        dbc.Row(
            dbc.Col(
                # Add the output table below the map graph
                dash_table.DataTable(
                    id="sample_table",
                    page_size=5,
                    columns=columns_from_df(get_sample_df()),
                    data=records_from_df(get_sample_df()),
                ),
            ),
        ),
        dbc.Row(
            dbc.Col(
                html.Button(
                    "Download CSV",
                    id="btn_csv_sample",
                    className="mx-2 mt-3 mb-5",
                    n_clicks=0,
                ),
            ),
        ),
        dcc.Download(id="download_dataframe_csv_sample"),
        dbc.Row(
            dbc.Col(
                dash_table.DataTable(
                    id="species",
                    page_size=5,
                    columns=columns_from_df(get_species_df()),
                    data=records_from_df(get_species_df()),
                ),
            ),
        ),
        dbc.Row(
            dbc.Col(
                html.Button(
                    "Download CSV", id="btn_csv", className="mx-2 mt-3 mb-5", n_clicks=0
                ),
            ),
        ),
        dcc.Download(id="download_dataframe_csv"),
        footer(),
    ],
)
