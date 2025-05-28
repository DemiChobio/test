"""! @brief define functions used in the layout of the TES app
@file tes_layout.py
@section tes_layout_libs Librairies/Modules
- dash_bootstrap_components
- dash
- @link flavour.py project.flavour @endlink
@section tes_layout_authors Author(s)
- Created by Steve McMahon on 14/05/2025 .
"""

import dash_bootstrap_components as dbc
from dash import dcc, html

from project.flavour import flavour


def footer() -> dbc.Container:
    """define a footer to appear in the app which shows the version"""
    return dbc.Container(
        html.Footer(
            [
                html.Ul(
                    html.Li(
                        html.A(
                            "Documentation",
                            href="/docs/index.html",
                            className="footer",
                            # choose whether to show the documentation based on the
                            # instance flavour
                            hidden=not flavour.show_documentation,
                        )
                    ),
                    className="nav col-md-4 justify-content-start list-unstyled d-flex",
                ),
                html.Ul(
                    [
                        html.Li(
                            html.P(
                                "Version 0.28.0" + "\u2007" + "\u2007" + "\u00a9",
                                style={"font-size": "small"},
                            ),
                        ),
                        html.A(
                            "2025",
                            href="https://www.csiro.au/en/about/Policies/Legal/Copyright",
                            className="footer",
                        ),
                        html.Li("\u2007" + "\u2007"),
                    ],
                    className="nav col-md-4 justify-content-end list-unstyled d-flex",
                ),
            ],
            className=(
                "footer fixed-bottom d-flex flex-wrap justify-content-between "
                "align-items-center"
            ),
        ),
    )


def get_sidebar(prefix):
    """create a sidebar with the prefix used for id"""
    return [
        html.H4("Filters"),
        dcc.DatePickerRange(
            id=f"{prefix}_date_picker",
            className="my-3 mx-0 px-0",
            display_format="D/M/YYYY",
        ),
        html.Button(
            "Reset dates" if prefix == "species" else "Reset filters",
            id=f"{prefix}_reset_filters",
            className="my-3",
            n_clicks=0,
        ),
    ]
