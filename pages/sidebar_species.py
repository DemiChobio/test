from dash import html

from layout.tes_layout import get_sidebar

sidebar = get_sidebar("species", None)
sidebar.append(
    html.Button(
        "Reset species selection",
        id="species_reset_species",
        className="my-3",
        n_clicks=0,
    )
)
sidebar.append(
    html.Button("Show all species", id="species_show_all", className="my-3", n_clicks=0)
)
