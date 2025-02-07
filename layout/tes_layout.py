"""define functions used in the layout of the TES app"""

import dash_bootstrap_components as dbc
from dash import dcc, html


def footer() -> dbc.Row:
    """define a footer to appear in the app which shows the version"""
    return dbc.Row(
        dbc.Col(
            html.Footer(
                html.Div(
                    [
                        html.Div(
                            "Version 0.25.6" + "\u2007" + "\u2007" + "\u00A9",
                            style={"font-size": "0.7em"},
                        ),
                        html.A(
                            "2025 " + "\u2007" + "\u2007",
                            href="https://www.csiro.au/en/about/Policies/Legal/Copyright",
                            className="footer text-decoration-none",
                        ),
                    ],
                    className="container-fluid d-flex justify-content-end",
                ),
                className="footer fixed-bottom",
            ),
        ),
    )


def get_sidebar(prefix, df):
    """create a sidebar with the prefix used for id"""
    if df is None:
        min_date_allowed = None
        max_date_allowed = None
        start_date = None
        end_date = None
    else:
        min_date_allowed = df["date"].min()
        max_date_allowed = df["date"].max()
        start_date = df["date"].min()
        end_date = df["date"].max()
    return [
        html.H4("Filters"),
        dcc.DatePickerRange(
            id=f"{prefix}_date_picker",
            className="my-3 mx-0 px-0",
            min_date_allowed=min_date_allowed,
            max_date_allowed=max_date_allowed,
            start_date=start_date,
            end_date=end_date,
            display_format="D/M/YYYY",
        ),
        html.Button(
            "Reset dates" if prefix == "species" else "Reset filters",
            id=f"{prefix}_reset_filters",
            className="my-3",
            n_clicks=0,
        ),
    ]
