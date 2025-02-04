##
# @file global_vars.py
# @brief Global Variables
# These global variables are static variables that are used throughout the scope of the framework.
# @section gv_seanps Senaps
# @section lay_frm_author Author(s)
# - Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Date: 25/02/2024
# - Last updated by: Louise Ord
# - Last update date: 25/02/2024
# Copyright: CSIRO 2024

# -------------------------------------------
# 1. Libraries/Modules
# -------------------------------------------

# 1.1 Python imports ------------------------
import os
from pathlib import Path

# 1.2 Local imports ------------------------
from scope import sys_path

# -------------------------------------------
# 2. Global definitions
# -------------------------------------------

# 2.1. App design ---------------------------
APP_NAME = "TES app"
SIDEBAR_WIDTH = 330

# 2.2. Colour palettes ----------------------
# CSIRO palette: Blueberry, Light teal, Teal, Light mint, Plum, Lavender, Dark Fuchsia,
# Fuchsia, CSIRO primary dark

CSIRO_PAL = [
    "#1E22AA",
    "#2dccd3",
    "#007377",
    "#71CC98",
    "#6D2077",
    "#9faee5",
    "#8f005b",
    "#DC1894",
    "#142C3F",
]

# 2.3. Example user defined global vars -----
# These can be commented out when not using the examples

# e.g. data frame
# DF = pd.read_csv(
#     "https://raw.githubusercontent.com/plotly/datasets/master/gapminder_unfiltered.csv"
# )

# e.g. system path - pass the name of your Bowen Storage drive as the argument to the
# sys_path function
SYS_PATH = sys_path.sys_path("bowen-drive-name")
WD_PATH = os.path.join(SYS_PATH, "work")

# EventListener JavaScript event(s) that we want to listen to and what properties to collect
event = {"event": "click", "props": ["srcElement.className", "srcElement.innerText"]}

# 2.4. User defined global vars -------------
no_nav_pages = "Unauthorised"

# Add global definitions here

# define the two data frames used in this demo
samples_df = None
species_df = None
samples_csv = "samples.csv"
species_csv = "species.csv"

# define the minimum columns for input files
samples_columns = [
    "Sample ID",
    "Site name",
    "Replicate",
    "Latitude",
    "Longitude",
    "Collection date",
]
species_columns = ["Species"]

# define some paths to use
script_path = Path(__file__).parent.absolute()
data_path = script_path.parent / "data"
user_data = script_path.parent / "user_data"

# define some page parameters to use on all pages
map_height = 800
table_rows = 6
