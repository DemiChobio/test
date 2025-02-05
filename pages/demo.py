"""define the demo page of the TES application"""

import logging
import os
import dash
import dash_bootstrap_components as dbc
from dash import dash_table, dcc, html

from layout.tes_layout import footer
from scope import global_vars as gv
from project.functions import columns_from_df, records_from_df
from project.species import get_species_df

logger = logging.getLogger(__name__)

dash.register_page(__name__, title=gv.APP_NAME, path="/", order=1)

if os.getenv("DEMO_PEEL", "false") == "false":
    header = "TES demonstration data"
else:
    header = "TES Peel River demonstration data"
layout = dbc.Container(
    style={"min-height": "90vh", "min-width": "80vw"},
    children=[
        dbc.Row(dbc.Col(html.H3(header, className="text-center"))),
        dbc.Row(
            [
                dbc.Col(class_name="col-4"),
                dbc.Col(
                    dbc.Alert(
                        html.Table(
                            html.Tr(
                                [
                                    html.Td(
                                        (
                                            "The data shown on this page is for "
                                            "demonstration purposes only."
                                        ),
                                        style={"border-style": "none"},
                                    ),
                                    html.Td(
                                        html.A(
                                            "Disclaimer",
                                            href="/disclaimer",
                                        ),
                                        style={"border-style": "none"},
                                    ),
                                ],
                                className="table-primary",
                            ),
                            className="table",
                        ),
                        id="demo_alert",
                        color="primary",
                        dismissable=True,
                        persistence=True,
                    ),
                    class_name="col-4",
                ),
                dbc.Col(class_name="col-5"),
            ]
        ),
        dbc.Row(
            dbc.Col(dcc.Graph(id="demo_map_graph", responsive="auto"), width=12),
        ),
        dbc.Row(
            dbc.Col(
                # Add the output table below the map graph
                dash_table.DataTable(
                    id="demo_samples_table",
                    page_size=gv.table_rows,
                ),
                className="mb-4",
            ),
        ),
        dbc.Row(
            [
                dbc.Col(
                    html.Button(
                        "Download samples CSV",
                        id="btn_download_samples",
                        className="mx-2 mt-3 mb-5",
                        n_clicks=0,
                    ),
                ),
            ]
        ),
        dbc.Row(
            dbc.Col(
                dash_table.DataTable(
                    id="demo_species_table",
                    page_size=gv.table_rows,
                    columns=columns_from_df(get_species_df()),
                    data=records_from_df(get_species_df()),
                ),
            ),
        ),
        dbc.Row(
            [
                dbc.Col(
                    html.Button(
                        "Download species CSV",
                        id="btn_download_species",
                        className="mx-2 mt-3 mb-5",
                        n_clicks=0,
                    ),
                ),
            ]
        ),
        dbc.Row(dbc.Col(html.Div(id="selected_data"))),
        footer(),
        dcc.Download(id="download_samples"),
        dcc.Download(id="download_species"),
        dcc.Store(id="demo_reset_clicks", data=0),
    ],
)
