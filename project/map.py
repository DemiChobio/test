"""! @brief define functions related to the maps
@file map.py
@section map_libs Libraries/Modules
- io
- logging
- typing
- pandas
- plotly.express
- plotly.graph_objs._figure
- @link samples.py project.samples @endlink
- @link global_vars.py scope.global_vars @endlink
@section map_authors Author(s)
- Created by Steve McMahon on 19/05/2025 .
"""

import io
import logging
from typing import List, Union

import pandas as pd
import plotly.express as px
from plotly.graph_objs._figure import Figure

from project.samples import (
    add_reads_to_samples,
    cap_reads_and_add_log,
    different_species_in_sample,
)
from scope.global_vars import map_height

# setup logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# circle sizes in pixels
circle_min = 1
circle_min_unique = 8
circle_max = 50
circle_diff = circle_max - circle_min

# define the categories and colours of map circles
replica_categories = ["reads < replicas", "1-2", ">=3"]
replica_colours = ["#d0163e", "#1689d0", "#16d038"]


def default_map_shown(
    this_df_json: str, this_species_df_json: str
) -> Union[Figure, None]:
    """!
    @brief draw a default map if necessary

    Parameters :
        @param this_df_json => the json of the samples table to map
        @param this_species_df_json => the json of the species table to be used in the map

    Returns: :
        @return pd.DataFrame => the map to display
    """
    if this_df_json is not None and this_species_df_json is None:
        return samples_only_map(this_df_json)
    if this_df_json is None:
        logger.debug("Map will be default")
        return px.scatter_mapbox(
            pd.DataFrame(columns=["Latitude", "Longitude"]),
            lat="Latitude",
            lon="Longitude",
            # show Australia by default
            center={"lat": -25.2744, "lon": 133.7751},
            zoom=2,
        )
    return None


def samples_only_map(this_df_json: str) -> Figure:
    """!
    @brief show a map based on just the samples data

    Parameters:
        @param this_df_json : str => the samples data to display

    Returns:
        @return the samples only map figure
    """
    logger.debug("Only samples data")
    this_df = pd.read_json(io.StringIO(this_df_json), dtype={"Sample ID": str})  # type: ignore
    fig = px.scatter_mapbox(
        this_df, lat="Latitude", lon="Longitude", custom_data=["Site name"]
    )
    fig.update_traces(hovertemplate="<b>%{customdata[0]}</b>")
    return fig


def samples_map(
    this_df_json: str, this_species_df_json: str, selectable: bool = True
) -> Figure:
    """!
    @brief generate a map figure from samples and species data

    Parameters :
        @param this_df_json : str => the samples data to display
        @param this_species_df_json : str => the species data to display
        @param selectable = True => whether the map points are selectable or not
    Returns :
        @return Figure => the map figure to display

    """

    fig = default_map_shown(this_df_json, this_species_df_json)
    if fig is None:
        # add the total reads in a sample to the samples data frame
        this_df_json = add_reads_to_samples(this_df_json, this_species_df_json)
        this_df = pd.read_json(io.StringIO(this_df_json), dtype={"Sample ID": str})
        this_species_df = pd.read_json(io.StringIO(this_species_df_json))
        logger.debug("Producing a samples map")
        circle_col = "Species count"
        circle_col_name = circle_col
        hover_data_name = circle_col_name
        add_species_count(this_df, this_species_df)
        # add the minimum of the species count
        this_df = aggregate_replicas_with_minimum(this_df, [circle_col])
        add_colour(this_df)
        add_size(this_df, circle_col)
        fig = px.scatter_mapbox(
            this_df,
            lat="Latitude",
            lon="Longitude",
            # define the data to use when a point is hovered over
            custom_data=["Site name", circle_col_name, "_replicas", "reads"],
            size="size",
            size_max=(
                circle_min_unique
                if (this_df["size"] == circle_min).all()
                else circle_max
            ),
            color="replicas",
            color_discrete_map=dict(zip(replica_categories, replica_colours)),
            category_orders={"replicas": [">=3", "1-2", "reads < replicas"]},
        )

        # define what will appear when a point is hovered over
        fig.update_traces(
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                f"{hover_data_name}: "
                "%{customdata[1]:d}<br>"
                "Replicas: %{customdata[2]}<br>"
                "<extra></extra>"
            )
        )
    fig.update_layout(
        mapbox_style="open-street-map",
        height=map_height,
    )
    if selectable:
        fig.update_layout(clickmode="event+select")
    return fig


def species_map(
    this_df_json: str,
    this_species_df_json: str,
    species_selected: Union[List[str], None] = None,
) -> Figure:
    """!
    @brief generate a map figure from samples and species data

    Parameters :
        @param this_df_json : str => the samples data to display
        @param this_species_df_json : str => the species data to display
        @param species_selected : List[str] or None => the species selected to display on
                                                        the map
    Returns :
        @return Figure => the map figure to display
    """
    fig = default_map_shown(this_df_json, this_species_df_json)
    if fig is None:
        # add the total reads in a sample to the samples data frame
        this_df_json = add_reads_to_samples(
            this_df_json, this_species_df_json, species_selected
        )
        this_df = pd.read_json(io.StringIO(this_df_json), dtype={"Sample ID": str})
        if (
            species_selected is not None
            and len(species_selected) > 0
            and "reads" in this_df.columns
            and this_df["reads"].max() > 0
        ):
            logger.debug("Producing a species map")
            # first filter out rows with no reads
            this_df = cap_reads_and_add_log(this_df)
            circle_col = "log reads"
            circle_col_name = "reads"
            hover_data_name = "Average reads"
            # add the average of the reads
            this_df = aggregate_replicas(this_df, [circle_col, circle_col_name])
            add_colour(this_df)
            add_size(this_df, circle_col)
            fig = px.scatter_mapbox(
                this_df,
                lat="Latitude",
                lon="Longitude",
                # define the data to use when a point is hovered over
                custom_data=["Site name", circle_col_name, "_replicas", "reads"],
                size="size",
                size_max=(
                    circle_min_unique
                    if (this_df["size"] == circle_min).all()
                    else circle_max
                ),
                color="replicas",
                color_discrete_map=dict(zip(replica_categories, replica_colours)),
                category_orders={"replicas": [">=3", "1-2", "reads < replicas"]},
            )

            # define what will appear when a point is hovered over
            fig.update_traces(
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    f"{hover_data_name}: "
                    "%{customdata[1]:d}<br>"
                    "Replicas: %{customdata[2]}<br>"
                    "<extra></extra>"
                )
            )
        else:
            fig = samples_only_map(this_df_json)
    fig.update_layout(
        mapbox_style="open-street-map",
        height=map_height,
    )
    return fig


def add_species_count(this_df: pd.DataFrame, this_species_df: pd.DataFrame):
    """!
    @brief determine the species count

    Parameters :
        @param this_df : pd.DataFrame => the samples data frame to add the species count to
        @param this_species_df : pd.DataFrame => the species data frame to use for the count
    """
    this_df["Species count"] = this_df["Sample ID"].map(
        lambda x: different_species_in_sample(x, this_species_df)
    )


def add_size(this_df: pd.DataFrame, col: str):
    """!
    @brief get the size column based on the given column

    Parameters :
        @param this_df : pd.DataFrame => the samples data frame to add the size column to
        @param col : str => the column to use for the size calculation
    """
    min_count = this_df[col].min()
    max_count = this_df[col].max()
    diff = max_count - min_count
    if diff == 0:
        this_df["size"] = circle_min
    else:
        this_df["size"] = this_df[col].map(
            lambda x: (x - min_count) / diff * circle_diff + circle_min
        )

    # if any location has minimal reads according set that to the minimum size
    this_df.loc[this_df["replicas"] == replica_categories[0], "size"] = circle_min


def aggregate_replicas(this_df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """!
    @brief aggregate the samples at a location and on a date and produce number of replicas
    and averages for the columns given

    Parameters :
        @param this_df => the samples data frame to aggregate
        @param cols => the columns to aggregate

    """
    logger.debug("Aggregating samples at a location")
    grouped_df = this_df.groupby(
        ["Site name", "Latitude", "Longitude", "Collection date"], as_index=False
    )
    # aggregate by count
    df1 = grouped_df.count().reset_index()
    # aggregate by mean
    df2 = grouped_df.mean(numeric_only=True).reset_index()
    df1.drop(columns=cols, inplace=True)
    df1[cols] = df2[cols]
    df1.rename(columns={"Replicate": "_replicas"}, inplace=True)
    return df1


def add_colour(this_df: pd.DataFrame):
    """!
    @brief add a colour column based on the number of replicas

    Parameters :
        @param this_df : pd.DataFrame => the samples data frame to add the colour column to
    """
    # set a default
    mask = this_df["reads"] < this_df["_replicas"]
    this_df.loc[
        mask,
        "replicas",
    ] = replica_categories[0]
    this_df.loc[
        (~mask) & (this_df["_replicas"] >= 1) & (this_df["_replicas"] <= 2), "replicas"
    ] = replica_categories[1]
    this_df.loc[(~mask) & (this_df["_replicas"] > 2), "replicas"] = replica_categories[
        2
    ]


def aggregate_replicas_with_minimum(
    this_df: pd.DataFrame, cols: list[str]
) -> pd.DataFrame:
    """!
    @brief aggregate the samples at a location and on a date and produce number of replicas
    and minium for the columns given

    Parameters :
        @param this_df => the samples data frame to aggregate
        @param cols => the columns to aggregate

    """
    grouped_df = this_df.groupby(
        ["Site name", "Latitude", "Longitude", "Collection date"], as_index=False
    )
    # aggregate by count
    df1 = grouped_df.count().reset_index()
    # aggregate by minimum
    df2 = grouped_df.min(numeric_only=True).reset_index()
    df1.drop(columns=cols, inplace=True)
    df1[cols] = df2[cols]
    df1.rename(columns={"Replicate": "_replicas"}, inplace=True)
    return df1
