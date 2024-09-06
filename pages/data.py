"""define the data page"""

import dash
from dash import dash_table, html

from scope import global_vars as gv
from utils.functions import columns_from_df, records_from_df, get_df

dash.register_page(__name__, title=gv.APP_NAME, path="/data", order=2)

layout = html.Div(
    className="row",
    children=html.Div(
        className="col",
        id="output-data-upload",
        children=dash_table.DataTable(
            id="data_table",
            page_size=10,
            cell_selectable=False,
            # Add sorting
            sort_action="native",
            # Add filtering
            filter_action="native",
            columns=columns_from_df(get_df()),
            data=records_from_df(get_df()),
        ),
    ),
)
