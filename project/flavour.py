# pylint: disable=too-few-public-methods
"""define how an instance of the app behaves"""

import os

import dash_bootstrap_components as dbc
from dash import html


class Flavour:
    """define how an instance of the app behaves"""

    using_authentication = True
    demo_page_name = "Demo"
    demo_header = "TES demonstration data"
    show_samples = True
    show_disclaimer = True
    samples_data = "samples"
    species_data = "species"
    species_header = "Species data"
    show_documentation = False
    disclaimer = dbc.Row(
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
    )


class DebugFlavour(Flavour):
    """define how the app behaves in a debugging environment"""

    using_authentication = False
    show_documentation = True


class DemoPeelFlavour(Flavour):
    """define version of the app just showing the demo data for the Peel River."""

    demo_page_name = "Samples"
    demo_header = "Peel River demonstration data - samples"
    show_disclaimer = False
    show_samples = False
    samples_data = "demo_samples"
    species_data = "demo_species"
    species_header = "Peel River demonstration data - species"
    disclaimer = dbc.Row()


class DebugDemoPeelFlavour(DemoPeelFlavour):
    """a version of the demo peel flavour without authentication for debugging"""

    using_authentication = False


# cache the flavour used by the app
flavour = None


def set_flavour():
    """decide on flavour"""
    global flavour

    if os.getenv("DEBUG_DEMO_PEEL", "false") != "false":
        flavour = DebugDemoPeelFlavour()
    elif os.getenv("DEMO_PEEL", "false") != "false":
        flavour = DemoPeelFlavour()
    elif os.getenv("DEBUG", "false") != "false":
        flavour = DebugFlavour()
    else:
        flavour = Flavour()


def get_flavour():
    """return the flavour"""
    if flavour is None:
        set_flavour()
    return flavour
