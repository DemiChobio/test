##
# @file reactive_data.py
# @brief Reactive data
# Reactive data used dynamically by the app is stored in a hidden html div.
# @section reac_dependencies Libraries/Modules
# @subsection lay_dwl_imports Plotly dash imports
# - dash_html_components
# - dash_core_components
# - dash_bootstrap_components
# @section reac_object Data stored
# - Login data stores
# - Global data stores
#   - Platforms id (retrieved by senaps_reqs.request_platform_ids \endlink)
#   - Deployment Location
#   - Metadata (senaps_reqs.request_meta_data \endlink)
# - Filtered data stores
# - Current reactive values (from dropdown and click events)
# - Recorded current platform/location change (triggers data update)
# - Current observations
# - Stored state of displayed image so the the spinner is active until images are loaded
# @section reac_author Author(s)
# - Louise Ord (IMT, Eveleigh) <louise.ord@csiro.au>
# - Date: 16/08/2021
# - Last updated by: Louise Ord
# - Last update date: 16/12/2021
# Copyright: CSIRO 2021


# 1. Libraries --------------------------
import logging

from dash import dcc, html

from project.samples import get_samples_df
from project.species import get_species_df

log = logging.getLogger(__name__)

# 2. Reactive data ----------------------
rdata = html.Div(
    [
        # Reactive data store
        dcc.Store(id="rdata"),
        # Reactive navbar + CSIRO banner height
        dcc.Store(id="top-height"),
        dcc.Store(id="top-trigger"),
        # Reactive window height
        dcc.Store(id="window-height"),
        # Add extra reactive data stores below this line [do not delete this line]
        # define data stores for the various tables and maps
        # the demo data is global so can be accessed from memory
        dcc.Store(id="demo_samples", data=get_samples_df().to_json()),
        dcc.Store(id="demo_species", data=get_species_df().to_json()),
        # other data depends on a user.  Use local storage so it persists.
        dcc.Store(id="demo_site_selected", data="", storage_type="local"),
        dcc.Store(id="samples"),
        dcc.Store(id="species"),
        dcc.Store(id="site_selected", data="", storage_type="local"),
        dcc.Store(id="species_selected", data=[], storage_type="local"),
        dcc.Store(id="species_samples_filtered", storage_type="local"),
        dcc.Store(id="species_samples_to_map", storage_type="local"),
        dcc.Store(id="species_reset_clicks", data=0),
        dcc.Store(id="demo_start_date", storage_type="local"),
        dcc.Store(id="demo_end_date", storage_type="local"),
        dcc.Store(id="samples_start_date", storage_type="local"),
        dcc.Store(id="samples_end_date", storage_type="local"),
        dcc.Store(id="species_start_date", storage_type="local"),
        dcc.Store(id="species_end_date", storage_type="local"),
    ]
)
