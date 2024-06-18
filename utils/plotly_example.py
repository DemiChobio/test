"""
Plotly Figure

Description:
Example static function for drawing a plotly figure.

Dependencies:
* plotly.express
* data.global_vars (local)

Authors:
Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>

Date: 18/06/2024

Copyright: CSIRO 2024

Last updated by: Louise Ord
Last update date: 18/06/2024

Contents:
---------------------------------------------
1. Libraries
---------------------------------------------
1.1. Plotly dash imports
1.2. Local imports
---------------------------------------------
2. Plotly figures
---------------------------------------------
2.1. Empty plotly figure
2.2. Plotly example figure
---------------------------------------------
"""

# -------------------------------------------
# 1. Libraries
# -------------------------------------------

# 1.1. Plotly dash imports ------------------
import plotly.express as px

# 1.2. Local imports ------------------------
from scope import global_vars as gv

# -------------------------------------------
# 2. Plotly figures
# -------------------------------------------

# 2.1. Plotly example figure ------------------
def plotly_fig(value):
    dff = gv.DF[gv.DF.country == value]
    return px.line(dff, x='year', y='pop')