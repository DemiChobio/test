"""define the demo page of the TES application"""

import logging

import dash
import dash_bootstrap_components as dbc
from dash import dash_table, dcc, html

from scope import global_vars as gv
from utils.functions import (
    columns_from_df,
    figure_from_df,
    get_df,
    get_meta_df,
    records_from_df,
)

logger = logging.getLogger(__name__)

dash.register_page(__name__, title=gv.APP_NAME, path="/", order=1)

layout = dbc.Container(
    children=[
        # with with an upload section
        dbc.Row(
            dbc.Col(
                dcc.Upload(
                    id="upload-data",
                    children=html.Div(
                        [
                            "Drag and Drop or ",
                            html.A("Select Files", className="link-underline-primary"),
                        ]
                    ),
                    # define the style for the upload area
                    style={
                        "width": "100%",
                        "height": "60px",
                        "lineHeight": "60px",
                        "borderWidth": "1px",
                        "borderStyle": "dashed",
                        "borderRadius": "5px",
                        "textAlign": "center",
                        "margin": "10px",
                    },
                    # Allow multiple files to be uploaded
                    multiple=True,
                ),
            ),
        ),
        dbc.Row(
            dbc.Col(
                dcc.Graph(id="map-graph", figure=figure_from_df(get_df())),
            ),
        ),
        dbc.Row(
            dbc.Col(
                # Add the output table below the map graph
                dash_table.DataTable(
                    id="table1",
                    page_size=5,
                    columns=columns_from_df(get_df()),
                    data=records_from_df(get_df()),
                ),
            ),
        ),
        dbc.Row(
            dbc.Col(
                html.Button(
                    "Download CSV",
                    id="btn_csv_table1",
                    className="mx-2 mt-3 mb-5",
                    n_clicks=0,
                ),
            ),
        ),
        dcc.Download(id="download_dataframe_csv_table1"),
        dbc.Row(
            dbc.Col(
                dash_table.DataTable(
                    id="table2",
                    page_size=5,
                    columns=columns_from_df(get_meta_df()),
                    data=records_from_df(get_meta_df()),
                ),
            ),
        ),
        dbc.Row(
            dbc.Col(
                html.Button(
                    "Download CSV", id="btn_csv", className="mx-2 mt-3 mb-5", n_clicks=0
                ),
            ),
        ),
        dcc.Download(id="download_dataframe_csv"),
    ],
)


# # callback for table1
# @app.callback(Output("table1", "data"), Input("map-graph", "clickData"))
# def display_click_data_table1(clickData):
#     if clickData is None:
#         return df.to_dict("records")
#     else:
#         clicked_seqid = clickData["points"][0]["customdata"]
#         df_row = df[df["SEQID"] == clicked_seqid].to_dict("records")
#         # Return df_row as list of records (list of dictionaries)
#         return df_row


# # callback for table2
# @app.callback(Output("table2", "data"), Input("map-graph", "clickData"))
# def display_click_data_table2(clickData):
#     if clickData is None:
#         return meta_df.to_dict("records")
#     else:
#         clicked_seqid = clickData["points"][0]["customdata"]
#         col = [clicked_seqid, "Species", "Fish code", "GB Accession"]
#         df1 = pd.DataFrame(meta_df_tran, columns=col).to_dict("records")
#         # Return df1 as list of records (list of dictionaries)
#         return df1


# # download button for table2
# @app.callback(
#     Output("download_dataframe_csv", "data"),
#     Input("btn_csv", "n_clicks"),
#     prevent_initial_call=True,
# )
# def func(n_clicks):
#     return dcc.send_data_frame(df1.to_csv, "MetaData_df.csv")
