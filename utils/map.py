"""define functions related to the maps"""

import io

import pandas as pd
import plotly.express as px
from plotly.graph_objs._figure import Figure

from utils.samples import (
    add_reads_to_samples,
    cap_reads_and_add_log,
    different_species_in_sample,
)

# circle sizes
circle_min = 1
circle_max = 50
circle_diff = circle_max - circle_min


def figure_from_df(
    this_df_json, this_species_df_json, species_selected=None, selectable=True
) -> Figure:
    """generate a figure from a data frame"""
    if this_df_json is None or this_species_df_json is None:
        fig = px.scatter_mapbox(
            pd.DataFrame(columns=["Latitude", "Longitude"]),
            lat="Latitude",
            lon="Longitude",
            # show Australia by default
            center={"lat": -25.2744, "lon": 133.7751},
            zoom=2,
        )
    else:
        this_df_json = add_reads_to_samples(
            this_df_json, this_species_df_json, species_selected
        )
        this_df = pd.read_json(io.StringIO(this_df_json))
        this_species_df = pd.read_json(io.StringIO(this_species_df_json))
        if (
            species_selected is not None
            and "reads" in this_df.columns
            and this_df["reads"].max() > 0
        ):
            # first filter out rows with no reads
            this_df = this_df[this_df["reads"] > 0]
            this_df = cap_reads_and_add_log(this_df)
            circle_col = "log reads"
            circle_col_name = "reads"
            this_df = aggregate_replicas(this_df, [circle_col, circle_col_name])
        else:
            circle_col = "Species count"
            circle_col_name = circle_col
            add_species_count(this_df, this_species_df)
            this_df = aggregate_replicas_with_minimum(this_df, [circle_col])
        add_size(this_df, circle_col)
        add_colour(this_df)
        fig = px.scatter_mapbox(
            this_df,
            lat="Latitude",
            lon="Longitude",
            hover_name="Site name",
            hover_data={
                "size": False,
                "Site name": False,
                circle_col_name: ":d",
                "replicas": True,
            },
            custom_data="Site name",
            size="size",
            size_max=circle_max,
            color="replicas",
            color_discrete_map={
                "< 1": "#d0163e",
                "1-2": "#1689d0",
                ">= 3": "#16d038",
            },
        )
    fig.update_layout(mapbox_style="open-street-map")
    if selectable:
        fig.update_layout(clickmode="event+select")
    return fig


def add_species_count(this_df, this_species_df):
    """determine the species count"""
    this_df["Species count"] = this_df["Sample ID"].map(
        lambda x: different_species_in_sample(x, this_species_df)
    )


def add_size(this_df, col):
    """get the size column based on the given column"""
    min_count = this_df[col].min()
    max_count = this_df[col].max()
    diff = max_count - min_count
    if diff == 0:
        this_df["size"] = circle_min
    else:
        this_df["size"] = this_df[col].map(
            lambda x: (x - min_count) / diff * circle_diff + circle_min
        )


def aggregate_replicas(this_df, cols):
    """aggregate the samples at a location and on a date and produce number of replicas
    and averages for the columns given"""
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


def add_colour(this_df):
    """add a colour column based on the number of replicas"""
    # set a default
    this_df["replicas"] = "< 1"
    this_df.loc[
        (this_df["_replicas"] >= 1) & (this_df["_replicas"] <= 2), "replicas"
    ] = "1-2"
    this_df.loc[this_df["_replicas"] > 2, "replicas"] = ">= 3"


def aggregate_replicas_with_minimum(this_df, cols):
    """aggregate the samples at a location and on a date and produce number of replicas
    and minium for the columns given"""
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
