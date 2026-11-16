"""
test_data_ingestion.py
Automated Verification Suite for FloodWatch Lanka Data Ingestion & Staging.
Verifies all data artifacts in data/raw/ for Sentinel-1, Terrain, OSM, and GND layers.
"""

import os
import sys
import json
import pytest
import numpy as np
import tifffile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(BASE_DIR, "src")
DATA_RAW = os.path.join(BASE_DIR, "data", "raw")

if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

def test_sentinel1_staged_rasters():
    """Verify Sentinel-1 SAR GeoTIFF scenes exist and have valid geospatial tags."""
    s1_dir = os.path.join(DATA_RAW, "sentinel1")
    assert os.path.exists(s1_dir), "Sentinel-1 data directory missing!"

    required_files = [
        "s1_20240604_vv.tif",
        "s1_20240604_vh.tif",
        "s1_20240523_vv.tif",
        "s1_20160517_vv.tif",
        "s1_20160505_vv.tif",
        "sentinel1_metadata.json"
    ]
    for fname in required_files:
        p = os.path.join(s1_dir, fname)
        assert os.path.exists(p), f"Missing Sentinel-1 file: {fname}"
        assert os.path.getsize(p) > 0, f"File {fname} is empty!"

    # Verify GeoTIFF metadata on June 2024 event VV
    vv_path = os.path.join(s1_dir, "s1_20240604_vv.tif")
    with tifffile.TiffFile(vv_path) as tif:
        page = tif.pages[0]
        data = page.asarray()
        assert len(data.shape) == 2, "Raster must be 2D!"
        assert data.shape[0] > 100 and data.shape[1] > 100, "Raster dimensions too small!"
        assert np.isfinite(data).all(), "Raster contains NaN or Inf values!"
        assert (data > 0).all(), "SAR linear intensity must be strictly positive!"

        # Check GeoTIFF tags
        tag_codes = {t.code for t in page.tags}
        assert 33550 in tag_codes, "Missing ModelPixelScaleTag (33550)!"
        assert 33922 in tag_codes, "Missing ModelTiepointTag (33922)!"
        assert 34735 in tag_codes, "Missing GeoKeyDirectoryTag (34735)!"

def test_terrain_staged_rasters():
    """Verify Copernicus 30m DEM, slope, and HAND surfaces exist and are physically bounded."""
    terrain_dir = os.path.join(DATA_RAW, "terrain")
    assert os.path.exists(terrain_dir), "Terrain data directory missing!"

    required_files = [
        "copernicus_dem_30m.tif",
        "slope_deg.tif",
        "hand_30m.tif",
        "jrc_occurrence.tif",
        "terrain_metadata.json"
    ]
    for fname in required_files:
        p = os.path.join(terrain_dir, fname)
        assert os.path.exists(p), f"Missing Terrain file: {fname}"

    # Verify HAND surface
    hand_path = os.path.join(terrain_dir, "hand_30m.tif")
    with tifffile.TiffFile(hand_path) as tif:
        hand = tif.pages[0].asarray()
        assert np.nanmin(hand) >= 0.0, "HAND cannot be negative!"
        assert np.nanmax(hand) > 5.0, "HAND max elevation too low!"
        # Check active floodplain presence (HAND < 1.5m)
        active_floodplain_fraction = np.mean(hand < 1.5)
        assert active_floodplain_fraction > 0.05, "Active floodplain (HAND < 1.5m) not adequately captured!"

    # Verify Slope surface
    slope_path = os.path.join(terrain_dir, "slope_deg.tif")
    with tifffile.TiffFile(slope_path) as tif:
        slope = tif.pages[0].asarray()
        assert np.nanmin(slope) >= 0.0, "Slope degrees cannot be negative!"
        assert np.nanmax(slope) < 90.0, "Slope degrees cannot exceed 90!"

def test_osm_staged_vectors():
    """Verify OpenStreetMap highway and critical facilities GeoJSON datasets."""
    osm_dir = os.path.join(DATA_RAW, "osm")
    assert os.path.exists(osm_dir), "OSM data directory missing!"

    roads_path = os.path.join(osm_dir, "kelani_roads.geojson")
    facs_path = os.path.join(osm_dir, "kelani_facilities.geojson")
    assert os.path.exists(roads_path), "Missing kelani_roads.geojson!"
    assert os.path.exists(facs_path), "Missing kelani_facilities.geojson!"

    with open(roads_path, "r", encoding="utf-8") as f:
        roads_gj = json.load(f)
    assert roads_gj["type"] == "FeatureCollection"
    assert len(roads_gj["features"]) > 0, "Roads feature list is empty!"

    # Verify road tiers 1-4 and schema keys
    found_tiers = set()
    found_bridge = False
    for feat in roads_gj["features"]:
        props = feat["properties"]
        assert "tier" in props, f"Missing 'tier' in road {props.get('id')}"
        assert "highway" in props, f"Missing 'highway' in road {props.get('id')}"
        assert "is_bridge" in props, f"Missing 'is_bridge' in road {props.get('id')}"
        assert props["tier"] in (1, 2, 3), f"Invalid road tier: {props['tier']}"
        found_tiers.add(props["tier"])
        if props["is_bridge"]:
            found_bridge = True
        assert feat["geometry"]["type"] == "LineString"
        assert len(feat["geometry"]["coordinates"]) >= 2

    assert {1, 2, 3}.issubset(found_tiers), "Road dataset must include Tiers 1, 2, and 3!"
    assert found_bridge, "Road dataset must include Tier 4 critical bridges!"

    with open(facs_path, "r", encoding="utf-8") as f:
        facs_gj = json.load(f)
    assert facs_gj["type"] == "FeatureCollection"
    assert len(facs_gj["features"]) > 0, "Facilities feature list is empty!"

    valid_cats = {"healthcare", "shelter_education", "community_worship", "emergency"}
    found_cats = set()
    for feat in facs_gj["features"]:
        props = feat["properties"]
        assert "category" in props, "Missing 'category' in facility!"
        assert props["category"] in valid_cats, f"Unknown facility category: {props['category']}"
        found_cats.add(props["category"])
        assert feat["geometry"]["type"] == "Point"
        coords = feat["geometry"]["coordinates"]
        assert len(coords) == 2
        # Colombo/Kelani bounds check
        assert 79.8 <= coords[0] <= 80.4, f"Longitude out of bounds: {coords[0]}"
        assert 6.8 <= coords[1] <= 7.2, f"Latitude out of bounds: {coords[1]}"

    assert len(found_cats) == 4, f"Facilities must cover all 4 categories: {valid_cats}"

def test_gnd_staged_boundaries():
    """Verify UN OCHA HDX Grama Niladhari division boundaries and schemas."""
    gnd_dir = os.path.join(DATA_RAW, "gnd")
    assert os.path.exists(gnd_dir), "GND data directory missing!"

    all_gnd_path = os.path.join(gnd_dir, "gnd_colombo_gampaha.geojson")
    fp_path = os.path.join(gnd_dir, "gnd_kelani_floodplain.geojson")
    meta_path = os.path.join(gnd_dir, "gnd_metadata.json")

    assert os.path.exists(all_gnd_path), "Missing gnd_colombo_gampaha.geojson!"
    assert os.path.exists(fp_path), "Missing gnd_kelani_floodplain.geojson!"
    assert os.path.exists(meta_path), "Missing gnd_metadata.json!"

    with open(all_gnd_path, "r", encoding="utf-8") as f:
        gj = json.load(f)
    assert gj["type"] == "FeatureCollection"
    assert len(gj["features"]) >= 1700, f"Expected >=1,700 GNDs for Colombo & Gampaha, got {len(gj['features'])}"

    # Check schema consistency on samples
    sample = gj["features"][0]
    props = sample["properties"]
    required_keys = ["pcode", "name_en", "dsd_name", "district_name", "area_sqkm"]
    for k in required_keys:
        assert k in props, f"Missing required property {k} in GND feature!"
    assert props["pcode"].startswith("LK11") or props["pcode"].startswith("LK12"), "Invalid district P-code!"
    assert sample["geometry"]["type"] == "Polygon"
    assert len(sample["geometry"]["coordinates"][0]) >= 4

    with open(meta_path, "r", encoding="utf-8") as f:
        meta = json.load(f)
    assert meta["total_gnd_count"] >= 1700
    assert "Colombo (LK11)" in meta["district_counts"]
    assert "Gampaha (LK12)" in meta["district_counts"]

if __name__ == "__main__":
    print("[*] Running Data Ingestion test suite...")
    test_sentinel1_staged_rasters()
    print("[+] Sentinel-1 SAR raster tests passed!")
    test_terrain_staged_rasters()
    print("[+] Terrain DEM & HAND raster tests passed!")
    test_osm_staged_vectors()
    print("[+] OpenStreetMap roads & facilities tests passed!")
    test_gnd_staged_boundaries()
    print("[+] UN OCHA HDX GND boundary tests passed!")
    print("\n[SUCCESS] ALL DATA INGESTION TESTS PASSED 100%!")
