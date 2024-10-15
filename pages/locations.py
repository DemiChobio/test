"""define the data page"""

import dash
import dash_bootstrap_components as dbc
from dash import dash_table, dcc, html

from scope import global_vars as gv
from utils.functions import footer

dash.register_page(__name__, title=gv.APP_NAME, path="/locations", order=2)


def upload_container(file_type, container_id):
    """define how an upload container is rendered"""
    return (
        dbc.Card(
            dcc.Upload(
                id=container_id,
                children=html.Div(
                    [
                        "Drag and Drop a ",
                        html.Span(file_type, style={"font-weight": "bold"}),
                        " CSV file or ",
                        html.A(
                            "Select Files",
                            className="link-underline-primary",
                        ),
                    ]
                ),
            ),
            className="text-bg-light p-3 m-3",
        ),
    )


layout = dbc.Container(
    fluid=True,
    style={"min-height": "90vh"},
    children=[
        dbc.Row(dbc.Col(html.H3("Locations data", className="text-center"))),
        # with with an upload section
        dbc.Row(
            [
                dbc.Col(className="col-3"),
                dbc.Col(upload_container("locations", "upload-locations-data")),
                dbc.Col(
                    upload_container("species", "upload-species-data"),
                ),
                dbc.Col(className="col-3"),
            ]
        ),
        dbc.Row(
            [
                dbc.Col(class_name="col-4"),
                dbc.Col(
                    dbc.Alert(
                        id="locations_alert",
                        color="warning",
                        dismissable=True,
                        is_open=False,
                    ),
                    class_name="col-4",
                ),
                dbc.Col(class_name="col-5"),
            ]
        ),
        dbc.Row(
            dbc.Col(
                dcc.Graph(
                    id="locations_map_graph",
                ),
            )
        ),
        dbc.Row(
            dbc.Col(
                # Add the output table below the map graph
                dash_table.DataTable(
                    id="locations_locations_table",
                    page_size=5,
                ),
                className="mb-4",
            ),
        ),
        dbc.Row(
            dbc.Col(
                dash_table.DataTable(
                    id="locations_species_table",
                    page_size=5,
                ),
            ),
        ),
        footer(),
        dcc.Store(id="locations_reset_clicks", data=0),
        dcc.Store(id="locations_temp"),
        dcc.Store(id="locations_clear_data_clicks", data=0),
    ],
)
