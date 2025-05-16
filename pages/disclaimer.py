"""! @brief define the demo page of the TES application
@file disclaimer.py
@section disclaimer_libs Libraries/Modules
- logging
- dash
- dash_bootstrap_components
- dash
- @link tes_layout.py layout.tes_layout @endlink
- @link global_vars.py scope.global_vars @endlink
- @link flavour.py project.flavour @endlink
@section disclaimer_authors Author(s)
- Created by Steve McMahon on 14/05/2025 .
"""

import logging

import dash
import dash_bootstrap_components as dbc
from dash import html

from layout.tes_layout import footer
from project.flavour import flavour
from scope import global_vars as gv

logger = logging.getLogger(__name__)

if flavour.show_disclaimer:
    dash.register_page(__name__, title=gv.APP_NAME)

layout = dbc.Container(
    style={"min-height": "90vh", "min-width": "80vw"},
    children=[
        dbc.Row(
            dbc.Col(
                dbc.Card(
                    [
                        html.H3("Important Disclaimer"),
                        dbc.CardBody(
                            html.P(
                                """CSIRO advises that the information contained in this data is
incomplete and comprises general statements based on scientific research. The reader is
advised and needs to be aware that such information may be incomplete or unable to be used
in any specific situation. No reliance or actions must therefore be made on that
information without seeking prior expert professional, scientific and technical advice.
To the extent permitted by law, CSIRO (including its employees and consultants) excludes
all liability to any person for any consequences, including but not limited to all losses,
damages, costs, expenses and any other compensation, arising directly or indirectly from
using this publication (in part or in whole) and any information or material contained in
it.""",
                            )
                        ),
                    ]
                )
            )
        ),
        footer(),
    ],
)
