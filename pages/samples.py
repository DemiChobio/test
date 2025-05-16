"""! @brief define the data page
@file samples.py
@section samples_libs Libraries/Modules
- dash
- dash_bootstrap_components
- dash
- @link tes_layout.py layout.tes_layout @endlink
- @link global_vars.py scope.global_vars @endlink
- @link flavour.py project.flavour @endlink
@section samples_authors Author(s)
- Created by Steve McMahon on 16/05/2025 .
"""

import dash
import dash_bootstrap_components as dbc
from dash import dash_table, dcc, html

from layout.tes_layout import footer
from scope import global_vars as gv
from project.flavour import flavour

if flavour.show_samples:
    dash.register_page(__name__, title=gv.APP_NAME, path="/samples", order=2)

upload_container_margins = "p-3 m-3"
upload_container_enabled = f"text-bg-light {upload_container_margins}"
upload_container_disabled = f"upload-disabled {upload_container_margins}"


def upload_container(
    file_type: str, container_id: str, disabled: bool, card_class: str
):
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
                            "Select File",
                            className="link-underline-primary",
                        ),
                    ]
                ),
                disabled=disabled,
                className_disabled="upload-disabled",
            ),
            id=f"{container_id}-card",
            className=card_class,
        ),
    )


layout = dbc.Container(
    style={"min-height": "90vh", "min-width": "80vw"},
    children=[
        dbc.Row(dbc.Col(html.H3("Samples data", className="text-center"))),
        # with with an upload section
        dbc.Row(
            [
                dbc.Col(className="col-3"),
                dbc.Col(
                    upload_container(
                        "samples",
                        "upload-samples-data",
                        False,
                        upload_container_enabled,
                    )
                ),
                dbc.Col(
                    upload_container(
                        "species",
                        "upload-species-data",
                        True,
                        upload_container_disabled,
                    ),
                ),
                dbc.Col(className="col-3"),
            ]
        ),
        dbc.Row(
            [
                dbc.Col(class_name="col-4"),
                dbc.Col(
                    dbc.Alert(
                        id="samples_alert",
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
                "Samples data must be uploaded before the species data.",
                className="text-center",
            )
        ),
        dbc.Row(
            dbc.Col(dcc.Graph(id="samples_map_graph", responsive="auto"), width=12)
        ),
        dbc.Row(
            dbc.Col(
                # Add the output table below the map graph
                dash_table.DataTable(
                    id="samples_samples_table",
                    page_size=gv.table_rows,
                ),
                className="mb-4",
            ),
        ),
        dbc.Row(
            dbc.Col(
                dash_table.DataTable(
                    id="samples_species_table",
                    page_size=gv.table_rows,
                ),
            ),
        ),
        footer(),
        dcc.Download(id="samples_samples_download_template"),
        dcc.Download(id="samples_species_download_template"),
        dcc.Store(id="samples_reset_clicks", data=0),
        dcc.Store(id="samples_temp"),
        dcc.Store(id="samples_clear_data_clicks", data=0),
    ],
)
