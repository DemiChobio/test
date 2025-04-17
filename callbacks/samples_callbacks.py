# pylint: disable=no-member
"""callbacks used for the samples page of the TES app"""
import logging
from typing import Any

from dash import ctx, dcc, no_update, set_props
from dash.dependencies import Input, Output, State
from dash.exceptions import PreventUpdate

from callbacks.callback_manager import CallbackManager
from pages.samples import upload_container_disabled, upload_container_enabled
from project.data import (
    clear_databases,
    db_cannot_be_read,
    get_user_db_path,
    get_user_samples,
    get_user_species,
    write_user_samples,
    write_user_species,
)
from project.flavour import flavour
from project.map import add_reads_to_samples, samples_map
from project.samples import (
    parse_samples_contents,
    samples_df_from_json,
    update_a_samples_table,
    update_date_column,
)
from project.species import parse_species_contents, update_species_data
from scope.global_vars import data_path

# define a callback manager that doesn't attach to the app for pages that don't get
# registered


class NoAppCallbackManager(CallbackManager):
    """a callback manager that doesn't attach to the app"""

    def attach_to_app(self, app):
        """! Attach all callbacks function to the app
        Input: app dash.Dash() object
        Output: None
        """


if flavour.show_samples:
    cbmanager = CallbackManager()
else:
    cbmanager = NoAppCallbackManager()

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# -------------------------------------------
# 2. Callbacks
# -------------------------------------------


# update dates
@cbmanager.callback(
    Output("samples_start_date", "data"),
    Output("samples_end_date", "data"),
    Output("samples_date_picker", "min_date_allowed"),
    Output("samples_date_picker", "max_date_allowed"),
    # use demo reset filters here because it is in the same part as the date picker
    Input("samples_reset_filters", "n_clicks"),
    Input("samples", "modified_timestamp"),
    State("samples", "data"),
)
def initialise_demo_dates(_n_clicks, _samples_timestamp, samples_df_json):
    """Initialise the data picker based on the samples data"""
    if samples_df_json is None:
        return no_update, no_update, no_update, no_update
    df = samples_df_from_json(samples_df_json)
    update_date_column(df)
    start_date = df["date"].min()
    end_date = df["date"].max()
    return start_date, end_date, start_date, end_date


@cbmanager.callback(
    Output("samples_date_picker", "start_date"),
    Output("samples_date_picker", "end_date"),
    Input("samples_start_date", "data"),
    Input("samples_end_date", "data"),
)
def update_dates(start_date, end_date):
    """update the date picker from the stored data"""
    return start_date, end_date


# update samples page samples table
@cbmanager.callback(
    Output("samples_samples_table", "columns"),
    Output("samples_samples_table", "data"),
    Input("site_selected", "modified_timestamp"),
    Input("samples_date_picker", "start_date"),
    Input("samples_date_picker", "end_date"),
    Input("samples", "modified_timestamp"),
    State("samples", "data"),
    State("site_selected", "data"),
)
def update_samples_samples_table(
    _site_timestamp, start_date, end_date, _samples_timestamp, df_json, site_name
):
    """define what happens when the demo samples data is changed"""
    return update_a_samples_table(df_json, site_name, start_date, end_date)


# update samples page map
@cbmanager.callback(
    Output("samples_map_graph", "figure"),
    Input("samples", "modified_timestamp"),
    Input("species", "modified_timestamp"),
    Input("samples_reset_clicks", "modified_timestamp"),
    State("samples", "data"),
    State("species", "data"),
    State("samples_reset_clicks", "data"),
)
def update_samples_map_graph(
    _samples_timestamp,
    _species_timestamp,
    _reset_clicks_timestamp,
    samples_df_json,
    species_df_json,
    _reset_clicks,
):
    """define what happens to the samples map when the demo samples data is changed"""
    samples_df_with_reads = add_reads_to_samples(samples_df_json, species_df_json)
    return samples_map(samples_df_with_reads, species_df_json)


# update the species table on the samples page
@cbmanager.callback(
    Output("samples_species_table", "columns"),
    Output("samples_species_table", "data"),
    Input("site_selected", "modified_timestamp"),
    Input("species", "modified_timestamp"),
    Input("samples", "modified_timestamp"),
    State("species", "data"),
    State("site_selected", "data"),
    State("samples", "data"),
    prevent_initial_call=True,
)
def update_samples_species_data(
    _site_timestamp,
    _species_timestamp,
    _samples_timestamp,
    species_df_json,
    site_name,
    samples_df_json,
):
    """define what happens when the demo species data is changed"""
    return update_species_data(species_df_json, site_name, samples_df_json)


# update samples page filters
@cbmanager.callback(
    Output("site_selected", "data"),
    Input("samples_map_graph", "clickData"),
    Input("samples_reset_clicks", "modified_timestamp"),
    Input("samples_temp", "modified_timestamp"),
    State("samples_reset_clicks", "data"),
    State("samples_temp", "data"),
    prevent_initial_call=True,
)
def display_samples_click_data_sample(
    clickData,
    _samples_reset_clicks_timestamp,
    _samples_temp_timestamp,
    _n_clicks,
    samples_temp_df_json,
) -> Any:
    """define what happens when the map on the demo page is clicked"""
    if clickData is None and samples_temp_df_json is None:
        raise PreventUpdate
    if ctx.triggered_id == "samples_map_graph":
        return clickData["points"][0]["customdata"][0]
    return ""


# update samples page reset clicks
@cbmanager.callback(
    Output("samples_reset_clicks", "data"),
    Input("samples_reset_filters", "n_clicks"),
)
def samples_reset_pressed(n_clicks):
    """deal with the reset button being pressed"""
    return n_clicks


# update temporary samples data
@cbmanager.callback(
    Output("samples_temp", "data"),
    Input("samples", "modified_timestamp"),
    State("samples", "data"),
)
def update_samples_temp(_timestamp, samples):
    """update temporary samples data"""
    return samples


# implement samples data upload
@cbmanager.callback(
    Output("samples", "data"),
    Output("species", "data"),
    Output("samples", "clear_data"),
    Output("species", "clear_data"),
    Output("samples_alert", "is_open"),
    Output("samples_alert", "children"),
    Output("upload-samples-data", "disabled"),
    Output("upload-species-data", "disabled"),
    Output("upload-samples-data-card", "className"),
    Output("upload-species-data-card", "className"),
    Input("upload-samples-data", "contents"),
    Input("upload-species-data", "contents"),
    Input("samples_clear_data_clicks", "modified_timestamp"),
    State("upload-samples-data", "filename"),
    State("upload-species-data", "filename"),
    State("samples_clear_data_clicks", "data"),
    State("samples_temp", "data"),
)
def upload_samples_n_species_data(
    samples_contents,
    species_contents,
    _samples_clear_data_clicks_timestamp,
    samples_name,
    species_name,
    n_clicks,
    samples_df_json,
):
    """update the output page"""
    try:
        if ctx.triggered_id == "upload-samples-data" and samples_contents is not None:
            logger.debug("upload samples")
            # clear the upload properties so the same file cab be uploaded again.
            set_props("upload-samples-data", {"contents": None, "filename": None})
            new_samples_df = parse_samples_contents(samples_contents, samples_name)
            write_user_samples(new_samples_df)
            return (
                new_samples_df.to_json(),
                no_update,
                False,
                False,
                False,
                "",
                True,
                False,
                upload_container_disabled,
                upload_container_enabled,
            )
        if ctx.triggered_id == "upload-species-data" and species_contents is not None:
            logger.debug("upload species")
            set_props("upload-species-data", {"contents": None, "filename": None})
            new_species_df = parse_species_contents(
                species_contents, species_name, samples_df_json
            )
            write_user_species(new_species_df)
            return (
                no_update,
                new_species_df.to_json(),
                False,
                False,
                False,
                "",
                True,
                True,
                upload_container_disabled,
                upload_container_disabled,
            )
    except (ValueError, IOError) as e:
        return (
            no_update,
            no_update,
            no_update,
            no_update,
            True,
            str(e),
            no_update,
            no_update,
            no_update,
            no_update,
        )
    if ctx.triggered_id == "samples_clear_data_clicks":
        # check if there is user data
        db_path = get_user_db_path()
        database = True
        if db_cannot_be_read(db_path):
            logger.debug("database %s not found", db_path)
            database = False
        if (n_clicks is not None and n_clicks > 0) or not database:
            if database:
                logger.debug("clear data clicked. clear data n_clicks: %s", n_clicks)
                clear_databases()
            return (
                no_update,
                no_update,
                True,
                True,
                False,
                "",
                False,
                True,
                upload_container_enabled,
                upload_container_disabled,
            )
        logger.debug("reading in data from database")
        return (
            get_user_samples(),
            get_user_species(),
            no_update,
            no_update,
            False,
            "",
            True,
            True,
            upload_container_disabled,
            upload_container_disabled,
        )

    raise PreventUpdate


@cbmanager.callback(
    Output("samples_clear_data_clicks", "data"),
    Input("samples_clear_data", "n_clicks"),
    Input("species", "data"),
    prevent_initial_call=True,
)
def update_samples_clear_data_clicks(n_clicks, _species_df):
    """update the temporary samples clear data clicks variable"""
    if ctx.triggered_id == "samples_clear_data":
        logger.debug("update samples clear data clicks %s", n_clicks)
        return n_clicks
    # reset the clicks
    return 0


# implement download button for sample table
@cbmanager.callback(
    Output("samples_samples_download_template", "data"),
    Input("btn_samples_samples_download_template", "n_clicks"),
    prevent_initial_call=True,
)
def download_samples_pressed(n_clicks) -> Any:
    """download the demo data into an Excel workbook"""
    if n_clicks == 0:
        raise PreventUpdate

    return dcc.send_file(data_path / "samples_template.csv")


# implement download button for species table
@cbmanager.callback(
    Output("samples_species_download_template", "data"),
    Input("btn_samples_species_download_template", "n_clicks"),
    prevent_initial_call=True,
)
def download_species_pressed(n_clicks) -> Any:
    """download the demo data into an Excel workbook"""
    if n_clicks == 0:
        raise PreventUpdate
    return dcc.send_file(data_path / "species_template.csv")
