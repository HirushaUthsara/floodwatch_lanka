import numpy as np
import tifffile

def test_geotiff():
    # 100 x 100 dummy raster covering [79.8, 6.8, 80.4, 7.2]
    # width = 100, height = 100
    # min_lon = 79.8, max_lon = 80.4 -> dx = 0.6 / 100 = 0.006
    # min_lat = 6.8, max_lat = 7.2 -> dy = 0.4 / 100 = 0.004
    data = np.random.rand(100, 100).astype(np.float32)
    dx = 0.006
    dy = 0.004
    min_lon = 79.8
    max_lat = 7.2

    # Standard GeoTIFF tags:
    # 33550: ModelPixelScaleTag (dx, dy, dz)
    # 33922: ModelTiepointTag (I, J, K, X, Y, Z)
    # 34735: GeoKeyDirectoryTag (standard WGS84 EPSG:4326 definition)
    # GeoKeyDirectory:
    # Header: [1, 1, 0, 3] -> version 1, rev 1, minor 0, 3 keys
    # Key 1: GTModelTypeGeoKey (1024) = 2 (ModelTypeGeographic)
    # Key 2: GTRasterTypeGeoKey (1025) = 1 (RasterPixelIsArea)
    # Key 3: GeographicTypeGeoKey (2048) = 4326 (GCS_WGS_1984)
    geokey_directory = (
        1, 1, 0, 3,
        1024, 0, 1, 2,
        1025, 0, 1, 1,
        2048, 0, 1, 4326
    )

    extratags = [
        (33550, 'd', 3, (dx, dy, 0.0)),
        (33922, 'd', 6, (0.0, 0.0, 0.0, min_lon, max_lat, 0.0)),
        (34735, 'H', len(geokey_directory), geokey_directory)
    ]

    out_path = "C:/Users/hirushau/.gemini/antigravity/scratch/sri_lanka_civic_data/scripts/test_geo.tif"
    tifffile.imwrite(out_path, data, extratags=extratags)
    print("GeoTIFF written successfully!")

    with tifffile.TiffFile(out_path) as tif:
        page = tif.pages[0]
        print("Shape:", page.shape, "Dtype:", page.dtype)
        for tag in page.tags:
            if tag.code in (33550, 33922, 34735):
                print(f"Tag {tag.code} ({tag.name}): {tag.value}")

if __name__ == "__main__":
    test_geotiff()
