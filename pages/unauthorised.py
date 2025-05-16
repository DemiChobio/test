"""! @brief define the page shown when there is unauthorised access
@file unauthorised.py
@section unauthorised_libs Libraries/Modules
- logging
- dash
- dash_bootstrap_components
- dash
- @link tes_layout.py layout.tes_layout @endlink
- @link global_vars.py scope.global_vars @endlink
@section unauthorised_authors Author(s)
- Created by Steve McMahon on 16/05/2025 .
"""

import logging

import dash
import dash_bootstrap_components as dbc
from dash import html

from layout.tes_layout import footer
from scope import global_vars as gv

logger = logging.getLogger(__name__)

dash.register_page(__name__, title=gv.APP_NAME)

layout = dbc.Container(
    style={"min-height": "90vh", "min-width": "80vw"},
    children=[
        dbc.Row(
            dbc.Col(
                html.H4(
                    "The account used is not authorised to access this application.",
                    className="text-center",
                )
            )
        ),
        footer(),
    ],
)
