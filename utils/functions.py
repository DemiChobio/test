"""define some functions to be used in other parts of the app"""

import pandas as pd


# Convert 'S' coordinates to negative and remove trailing letter
def process_coords(coord) -> float | None:
    """process the coordinates converting S coordinates to negative"""
    try:
        if coord[-1] == "S":
            return -float(coord[:-1])
        # assuming all other coords are 'N'
        return float(coord[:-1])
    except ValueError as e:
        print(f"Couldn't convert '{coord}': {e}")
        return None


# def function for long/lat data
def longlat(this_df) -> pd.DataFrame:
    """create the latitude and longitude columns"""
    this_df["Latitude"] = this_df["Latitude"].apply(process_coords)
    # Remove any rows with invalid lat/lon values
    this_df = this_df.dropna(subset=["Latitude", "Longitude"])
    # Assuming your data frame name is df and column name is "lon"
    this_df["Longitude"] = this_df["Longitude"].apply(
        lambda x: float(x.rstrip("E")) if isinstance(x, str) else x
    )
    this_df["Latitude"] = this_df["Latitude"].apply(
        lambda x: float(x.rstrip("E")) if isinstance(x, str) else x
    )
    return this_df
