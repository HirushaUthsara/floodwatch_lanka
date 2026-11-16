"""
test_spatial_integrity.py
Automated test suite verifying the integrity of the Phase 1 pipeline outputs.
Validates GeoJSON schemas, CRS representations, metric lengths in EPSG:5235,
and zonal aggregation summaries.
"""

import os
import json
import pytest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DIST_DIR = os.path.join(REPO_ROOT, "dist")
OUTPUT_DIR = os.path.join(REPO_ROOT, "data", "output")


def _load_geojson(path: str) -> dict:
    assert os.path.exists(path), f"File {path} does not exist!"
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert data.get("type") == "FeatureCollection", f"{path} is not a valid FeatureCollection"
    return data


def test_severed_roads_integrity():
    """Verify severed roads layer exists, has positive lengths, and valid geometry."""
    roads_path = os.path.join(DIST_DIR, "geojson", "severed_roads_june2024.geojson")
    data = _load_geojson(roads_path)
    features = data.get("features", [])
    assert len(features) > 0, "Severed roads layer is empty!"

    for feat in features:
        props = feat.get("properties", {})
        assert "severed_length_km" in props, "Missing metric severed_length_km column!"
        assert props["severed_length_km"] > 0, "Found non-positive severed road lengths!"
        assert feat.get("geometry", {}).get("type") == "LineString"


def test_critical_facilities_integrity():
    """Verify critical facilities layer has valid categories and inundation flags."""
    facs_path = os.path.join(DIST_DIR, "geojson", "inundated_facilities_june2024.geojson")
    data = _load_geojson(facs_path)
    features = data.get("features", [])
    assert len(features) > 0, "Inundated facilities layer is empty!"

    valid_categories = {"healthcare", "shelter_education", "community_worship", "emergency"}
    categories = {f["properties"]["category"] for f in features}
    assert categories.issubset(valid_categories), f"Invalid facility category detected: {categories - valid_categories}"

    # Verify at least one facility is marked inundated
    inundated_count = sum(1 for f in features if f["properties"].get("inundated") is True)
    assert inundated_count > 0, "No inundated facilities detected in ground truth flood envelope!"


def test_zonal_statistics_schema():
    """Verify master zonal statistics summary JSON matches Section 5.3 specification."""
    zonal_path = os.path.join(DIST_DIR, "data", "zonal_stats_summary.json")
    assert os.path.exists(zonal_path), "Zonal summary JSON does not exist!"
    with open(zonal_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert "metadata" in data, "Missing metadata key!"
    assert data["metadata"].get("calculation_crs") == "EPSG:5235 (SLD99)"

    assert "basin_aggregates" in data, "Missing basin_aggregates key!"
    assert "kelani_ganga" in data["basin_aggregates"], "Missing Kelani Ganga summary!"
    kelani = data["basin_aggregates"]["kelani_ganga"]
    assert "june_2024" in kelani, "Missing june_2024 in Kelani summary"
    assert "may_2016" in kelani, "Missing may_2016 in Kelani summary"

    assert len(data.get("top_impacted_dsds", [])) > 0, "Top impacted DSDs table is empty!"
    dsd_names = [d["dsd_name"] for d in data["top_impacted_dsds"]]
    assert any("Kolonnawa" in name for name in dsd_names), "Kolonnawa should be in top impacted DSDs"
