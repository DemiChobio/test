"""!
@file sidebar_demo.py
@brief Creates the html layout for demo page sidebar.

@section sidebar_demo_dependencies Libraries/Modules
@subsection sidebar_demo_imports_local Local imports
- @link tes_layout.py layout.tes_layout @endlink

@section sidebar_demo_author Author(s)
- Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
- Date: 16/08/2021
- Last updated by: Steve McMahon
- Last update date: 2025-05-16
Copyright: CSIRO 2024
"""

# -------------------------------------------
# 1. Libraries/Modules
# -------------------------------------------


# 1.1. Plotly dash imports -------------------

# 1.2. Local imports -------------------------


from layout.tes_layout import get_sidebar

# -------------------------------------------
# 2. Homepage sidebar
# -------------------------------------------


# 2.1. Homepage sidebar -----------------
sidebar = get_sidebar("demo")
