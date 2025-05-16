"""! @brief define the demo page of the TES application
@file demo.py
@section demo_libs Libraries/Modules
- logging
- dash
- dash_bootstrap_components
- dash
- @link tes_layout.py layout.tes_layout @endlink
- @link flavour.py project.flavour @endlink
- @link functions.py project.functions @endlink
- @link species.py project.species @endlink
- @link global_vars.py scope.global_vars @endlink
@section demo_authors Author(s)
- Created by Steve McMahon on 14/05/2025 .
"""

import logging

import dash
import dash_bootstrap_components as dbc
from dash import dash_table, dcc, html

from layout.tes_layout import footer
from project.flavour import flavour
from project.functions import columns_from_df, records_from_df
from project.species import get_species_df
from scope import global_vars as gv

logger = logging.getLogger(__name__)

dash.register_page(
    __name__, title=gv.APP_NAME, path="/", order=1, name=flavour.demo_page_name
)

layout = dbc.Container(
    style={"min-height": "90vh", "min-width": "80vw"},
    children=[
        dbc.Row(dbc.Col(html.H3(flavour.demo_header, className="text-center"))),
        flavour.disclaimer,
        dbc.Row(
            dbc.Col(
                dcc.Graph(
                    id="demo_map_graph",
                    responsive="auto",
                    config={
                        "toImageButtonOptions": {
                            "format": "svg",  # one of png, svg, jpeg, webp
                            "filename": "samples_plot",
                            "width": 3288,
                            "height": 1600,
                            "scale": 1,  # Multiply title/legend/axis/canvas sizes by this factor
                        }
                    },
                ),
                width=12,
            ),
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
