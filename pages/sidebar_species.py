"""!
@file sidebar_species.py
@brief Creates the html layout for species page sidebar.

@section sidebar_species_dependencies Libraries/Modules
@subsection sidebar_species_imports_plotly Plotly dash imports
- from dash import html
@subsection sidebar_species_imports_local Local imports
- @link tes_layout.py layout.tes_layout @endlink

@section sidebar_species_author Author(s)
- Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
- Date: 16/08/2021
- Last updated by: Steve McMahon
- Last update date: 2025-05-16
Copyright: CSIRO 2024
"""

from dash import html

from layout.tes_layout import get_sidebar

sidebar = get_sidebar("species")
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
