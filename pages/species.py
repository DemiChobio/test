"""define the data page"""

import dash
import dash_bootstrap_components as dbc
from dash import dash_table, dcc, html

from scope import global_vars as gv
from utils.functions import footer

dash.register_page(__name__, title=gv.APP_NAME, path="/species", order=3)

layout = dbc.Container(
    fluid=True,
    style={"min-height": "90vh"},
    children=[
        dbc.Row(dbc.Col(html.H3("Species data", className="text-center"))),
        # with with an upload section
        dbc.Row(
            dbc.Col(
                dcc.Graph(
                    id="species_map_graph",
                ),
            )
        ),
        dbc.Row(
            dbc.Col(
                dash_table.DataTable(
                    id="species_species_table",
                    page_size=5,
                    filter_action="native",
                    sort_action="native",
                    sort_mode="multi",
                    row_selectable="multi",
                    selected_rows=[],
                ),
            ),
            id="species_species_table_parent",
            className="mb-3",
        ),
        dbc.Row(
            dbc.Col(
                # Add the output table below the map graph
                dash_table.DataTable(
                    id="species_locations_table",
                    page_size=5,
                ),
                className="mb-4",
            ),
        ),
        footer(),
        dcc.Store(id="species_reset_clicks_temp", data=0),
    ],
)
