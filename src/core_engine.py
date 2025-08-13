"""
Core Geometric Engine for Subdivision Layout Generation

This module contains the primary functions and classes for performing the
geospatial analysis and procedural generation of subdivision layouts.
It is designed to be independent of the API layer, allowing it to be
tested and used in isolation.

Key algorithms to be implemented:
- Polygon Offsetting
- Skeletonization
- Recursive Partitioning
"""

import math
import geopandas as gpd
from pyproj import CRS

def get_utm_crs(gdf: gpd.GeoDataFrame) -> CRS:
    """
    Determines the appropriate UTM CRS for a GeoDataFrame based on its centroid.
    """
    if gdf.crs is None:
        raise ValueError("Input GeoDataFrame must have a CRS set.")

    # Ensure the input is in a geographic CRS (like WGS84) to get lat/lon
    gdf_geo = gdf.to_crs(epsg=4326)
    centroid = gdf_geo.geometry.unary_union.centroid

    utm_zone = math.floor((centroid.x + 180) / 6) + 1

    # Determine if it's in the northern or southern hemisphere
    hemisphere = 'north' if centroid.y >= 0 else 'south'

    epsg_code = (32600 if hemisphere == 'north' else 32700) + utm_zone
    return CRS(f"EPSG:{epsg_code}")


def create_offset_polygon(gdf: gpd.GeoDataFrame, offset_distance: float) -> gpd.GeoDataFrame:
    """
    Creates an inward offset of a polygon in a GeoDataFrame, handling CRS projection.

    Args:
        gdf: A GeoDataFrame containing the polygon(s) to offset.
        offset_distance: The distance for the inward offset (e.g., for a setback).
                         This value should be positive and is assumed to be in feet.

    Returns:
        A new GeoDataFrame containing the offset polygon, in the original CRS.
    """
    if gdf.empty or gdf.geometry.iloc[0].is_empty:
        raise ValueError("Input GeoDataFrame is empty or has no geometry.")

    original_crs = gdf.crs
    utm_crs = get_utm_crs(gdf)

    # Re-project to UTM for accurate buffering
    gdf_utm = gdf.to_crs(utm_crs)

    # Convert offset from feet to meters if the projected CRS is in meters
    if utm_crs.axis_info[0].unit_name == 'metre':
        offset_meters = offset_distance * 0.3048
    else:
        offset_meters = offset_distance # Assume CRS units are already in feet

    # Apply the buffer
    offset_utm = gdf_utm.copy()
    offset_utm['geometry'] = gdf_utm.geometry.buffer(-abs(offset_meters))

    # Remove any polygons that may have disappeared
    offset_utm = offset_utm[~offset_utm.geometry.is_empty]

    # Project back to the original CRS
    offset_gdf = offset_utm.to_crs(original_crs)

    return offset_gdf


import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from typing import List, Dict

def save_gdfs_to_svg(layers: List[Dict], filepath: str):
    """
    Plots multiple GeoDataFrames to a single SVG file with basic styling.

    Args:
        layers: A list of dictionaries. Each dictionary should have:
                'gdf': The GeoDataFrame to plot.
                'facecolor': The fill color for the polygons.
                'edgecolor': The border color for the polygons.
                'label': The label for the layer in the legend.
        filepath: The path to save the SVG file.
    """
    fig, ax = plt.subplots(1, 1, figsize=(10, 10))
    legend_patches = []

    for layer in layers:
        if not layer['gdf'].empty:
            layer['gdf'].plot(ax=ax, facecolor=layer['facecolor'], edgecolor=layer['edgecolor'])
            # Create a proxy artist for the legend
            legend_patches.append(mpatches.Patch(facecolor=layer['facecolor'], edgecolor=layer['edgecolor'], label=layer['label']))

    ax.set_aspect('equal', adjustable='box')
    ax.legend(handles=legend_patches)
    plt.savefig(filepath, format='svg')
    plt.close(fig)
