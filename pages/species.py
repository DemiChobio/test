"""! @brief define the species page
@file species.py
@section species_page_libs Libraries/Modules
- dash
- dash_bootstrap_components
- dash
- @link tes_layout.py layout.tes_layout @endlink
- @link flavour.py project.flavour @endlink
- @link global_vars.py scope.global_vars @endlink
@section species_page_authors Author(s)
- Created by Steve McMahon on 16/05/2025 .
"""

import dash
import dash_bootstrap_components as dbc
from dash import dash_table, dcc, html

from layout.tes_layout import footer
from project.flavour import flavour
from scope import global_vars as gv

dash.register_page(__name__, title=gv.APP_NAME, path="/species", order=3)

layout = dbc.Container(
    style={"min-height": "90vh", "min-width": "80vw"},
    children=[
        dbc.Row(dbc.Col(html.H3(flavour.species_header, className="text-center"))),
        # with with an upload section
        dbc.Row(
            dbc.Col(
                dcc.Graph(
                    id="species_map_graph",
                    responsive="auto",
                    config={
                        "toImageButtonOptions": {
                            "format": "svg",  # one of png, svg, jpeg, webp
                            "filename": "species_plot",
                            "width": 3288,
                            "height": 1600,
                            "scale": 1,  # Multiply title/legend/axis/canvas sizes by this factor
                        }
                    },
                ),
                width=12,
            )
        ),
        dbc.Row(
            dbc.Col(
                dash_table.DataTable(
                    id="species_species_table",
                    page_size=gv.table_rows,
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
                    id="species_samples_table",
                    page_size=gv.table_rows,
                ),
                className="mb-4",
            ),
        ),
        footer(),
        dcc.Store(id="species_reset_clicks_temp", data=0),
    ],
)
