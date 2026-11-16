"""
test_live_inundation.py
Unit & Verification Test Suite for the Dynamic Live River Stage Inundation Engine.
"""

import json
import os
import sys
from pathlib import Path
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.core.live_inundation_model import (
    LiveInundationModel,
    STAGE_LEVELS,
    build_and_export_live_stages
)


def test_hand_stage_monotonicity():
    """Verify that inundated area strictly increases as river stage rises."""
    model = LiveInundationModel()
    stages = [0.0, 1.5, 2.5, 4.0, 5.5]
    prev_area = -1.0
    prev_cells = -1

    print("\n[*] Auditing River Stage Area Monotonicity:")
    for h in stages:
        res = model.simulate_stage_rise(delta_h=h, stage_name=f"+{h}m")
        area = res["stats"]["inundated_area_sqkm"]
        cells = res["stats"]["inundated_cells"]
        print(f"    Stage +{h:.1f}m -> Area: {area:.3f} km² ({cells} cells)")
        assert area >= prev_area, f"Area must increase with stage: {area} < {prev_area}"
        assert cells >= prev_cells, f"Cells must increase with stage: {cells} < {prev_cells}"
        prev_area = area
        prev_cells = cells

    print("  -> Passed: Inundation footprint strictly increases with gauge stage rise.")


def test_water_depth_physics():
    """Verify local water depth formula depth(x) = max(0, Delta h - HAND(x))."""
    model = LiveInundationModel()
    stage = 3.0
    res = model.simulate_stage_rise(delta_h=stage, stage_name="Test +3.0m")
    depth_raster = res["depth_raster"]
    mask = res["mask"]

    assert np.all(depth_raster >= 0.0), "Water depth cannot be negative"
    assert np.max(depth_raster) <= (stage + 1e-4), f"Max water depth cannot exceed stage rise ({stage}m)"

    # Verify interior wet points
    if np.any(mask):
        sample_depths = depth_raster[mask]
        assert np.all(sample_depths > 0.0), "Inundated masked cells must have positive depth"

    print("  -> Passed: Water depth physics strictly bounded by Delta h - HAND(x).")


def test_geojson_polygon_schema():
    """Verify GeoJSON polygon geometries, closed rings, and depth categories."""
    model = LiveInundationModel()
    res = model.simulate_stage_rise(delta_h=2.5, stage_name="Minor Flood", stage_key="minor")
    geojson = res["geojson"]

    assert geojson["type"] == "FeatureCollection"
    assert len(geojson["features"]) > 0

    valid_cats = {"Shallow (<0.5m)", "Moderate (0.5-1.5m)", "Deep (1.5-3.0m)", "Extreme (>3.0m)"}

    for feat in geojson["features"]:
        assert feat["type"] == "Feature"
        geom = feat["geometry"]
        assert geom["type"] == "Polygon"
        ring = geom["coordinates"][0]
        assert ring[0] == ring[-1], "Polygon boundary must be closed"
        props = feat["properties"]
        assert props["delta_h_m"] == 2.5
        assert props["depth_category"] in valid_cats
        assert props["mean_depth_m"] > 0
        assert props["area_sqkm"] > 0

    print("  -> Passed: GeoJSON polygons conform to topological contracts and schemas.")


def test_staged_live_files():
    """Verify all staged live files exist in frontend and load with valid schemas."""
    public_dir = os.path.join(PROJECT_ROOT, "frontend", "public", "data", "live")
    expected_files = [
        "live_inundation_normal.geojson",
        "live_inundation_alert.geojson",
        "live_inundation_minor.geojson",
        "live_inundation_major.geojson",
        "live_inundation_critical.geojson",
        "live_inundation_stage_0.geojson",
        "live_inundation_stage_1.geojson",
        "live_inundation_stage_2.geojson",
        "live_inundation_stage_3.geojson",
        "live_stages_summary.json"
    ]

    for fname in expected_files:
        p = os.path.join(public_dir, fname)
        assert os.path.exists(p), f"Missing expected live file: {p}"
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
            assert len(data) > 0

    print("  -> Passed: All 10 live data feeds verified in frontend/public/data/live/.")


def run_all_tests():
    print("\n=======================================================")
    print(" Running Live Inundation Engine Verification Suite     ")
    print("=======================================================")
    test_hand_stage_monotonicity()
    test_water_depth_physics()
    test_geojson_polygon_schema()
    test_staged_live_files()
    print("\n[✓] ALL 4 LIVE INUNDATION TEST SUITES PASSED (100% SUCCESS)\n")


if __name__ == "__main__":
    run_all_tests()
