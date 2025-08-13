import geopandas as gpd
from src.core_engine import create_offset_polygon, save_gdfs_to_svg

def main():
    """
    A test script to run the core engine functions in isolation.
    """
    print("--- Running Core Engine Test ---")

    # 1. Load the input data
    input_filepath = "survey.geojson"
    print(f"Loading site boundary from: {input_filepath}")
    try:
        site_gdf = gpd.read_file(input_filepath)
    except Exception as e:
        print(f"Error loading file: {e}")
        return

    # 2. Define parameters
    setback_distance = 25.0  # e.g., 25 feet
    print(f"Applying an inward offset of {setback_distance} ft...")

    # 3. Apply the polygon offsetting
    try:
        setback_gdf = create_offset_polygon(site_gdf, setback_distance)
        print("Offset polygon created successfully.")
    except Exception as e:
        print(f"Error during offsetting: {e}")
        return

    # 4. Save the results to an SVG for visual inspection
    output_filepath = "output.svg"
    print(f"Saving visualization to: {output_filepath}")

    layers_to_plot = [
        {
            "gdf": site_gdf,
            "facecolor": "lightblue",
            "edgecolor": "blue",
            "label": "Original Boundary"
        },
        {
            "gdf": setback_gdf,
            "facecolor": "lightgreen",
            "edgecolor": "green",
            "label": f"{setback_distance}ft Setback"
        }
    ]

    try:
        save_gdfs_to_svg(layers_to_plot, output_filepath)
        print("SVG file saved successfully.")
    except Exception as e:
        print(f"Error during SVG generation: {e}")
        return

    print("\n--- Core Engine Test Finished ---")


if __name__ == "__main__":
    main()
