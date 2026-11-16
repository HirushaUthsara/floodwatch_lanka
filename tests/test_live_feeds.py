"""
test_live_feeds.py
Automated Verification Suite for FloodWatch Lanka Live Data Feeds:
  1. Department of Irrigation Live River Gauges (11 stations)
  2. Open-Meteo High-Resolution Catchment Rainfall Telemetry (4 catchments)
  3. Copernicus Sentinel-1 SAR Orbit Tracker & Swaths
"""

import os
import sys
import json
import pytest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_LIVE = os.path.join(BASE_DIR, "data", "live")
FRONTEND_PUBLIC = os.path.join(BASE_DIR, "frontend", "public", "data", "live")
FRONTEND_DIST = os.path.join(BASE_DIR, "frontend", "dist", "data", "live")

def test_live_river_gauges():
    """Verify 11 Irrigation Department live river gauges and hydrographs."""
    json_path = os.path.join(DATA_LIVE, "live_river_gauges.json")
    geojson_path = os.path.join(DATA_LIVE, "live_river_gauges.geojson")

    assert os.path.exists(json_path), "live_river_gauges.json missing!"
    assert os.path.exists(geojson_path), "live_river_gauges.geojson missing!"

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert "stations" in data, "Missing 'stations' key in live gauges JSON!"
    stations = data["stations"]
    assert len(stations) == 11, f"Expected 11 ID stations, got {len(stations)}"

    station_names = {s["name"] for s in stations}
    assert any("Nagalagam" in n for n in station_names), "Missing Nagalagam Street station!"
    assert any("Hanwella" in n for n in station_names), "Missing Hanwella station!"
    assert any("Ratnapura" in n for n in station_names), "Missing Ratnapura station!"

    for s in stations:
        assert "current_stage_m" in s, f"Missing current stage for {s['name']}"
        assert "current_stage_ft" in s, f"Missing current stage ft for {s['name']}"
        assert s["current_stage_m"] > 0, f"Stage cannot be non-positive: {s['current_stage_m']}"
        assert "thresholds_m" in s, f"Missing thresholds for {s['name']}"
        for t_key in ("alert", "minor_flood", "major_flood"):
            assert t_key in s["thresholds_m"], f"Missing {t_key} in thresholds"
        assert len(s["hydrograph_24h"]) >= 24, f"Hydrograph must have >=24 points, got {len(s['hydrograph_24h'])}"

    with open(geojson_path, "r", encoding="utf-8") as f:
        gj = json.load(f)
    assert gj["type"] == "FeatureCollection"
    assert len(gj["features"]) == 11
    for feat in gj["features"]:
        assert feat["geometry"]["type"] == "Point"
        coords = feat["geometry"]["coordinates"]
        assert 79.5 <= coords[0] <= 81.0, f"Longitude out of bounds: {coords[0]}"
        assert 6.4 <= coords[1] <= 7.4, f"Latitude out of bounds: {coords[1]}"

def test_live_weather_feed():
    """Verify live Open-Meteo catchment rainfall telemetry and 48h timelines."""
    json_path = os.path.join(DATA_LIVE, "live_weather_feed.json")
    geojson_path = os.path.join(DATA_LIVE, "live_weather_feed.geojson")

    assert os.path.exists(json_path), "live_weather_feed.json missing!"
    assert os.path.exists(geojson_path), "live_weather_feed.geojson missing!"

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert "catchments" in data, "Missing 'catchments' key in weather JSON!"
    catchments = data["catchments"]
    assert len(catchments) == 4, f"Expected 4 catchments, got {len(catchments)}"

    c_names = {c["name"] for c in catchments}
    assert any("Kitulgala" in n for n in c_names), "Missing Kitulgala catchment!"
    assert any("Colombo" in n for n in c_names), "Missing Colombo catchment!"

    for c in catchments:
        metrics = c["rainfall_metrics"]
        assert "past_24h_total_mm" in metrics
        assert "forecast_next_24h_mm" in metrics
        assert "antecedent_precip_index" in metrics
        assert metrics["past_24h_total_mm"] >= 0.0
        assert len(c["rainfall_timeline_48h"]) >= 24

def test_orbit_tracker():
    """Verify Sentinel-1 orbit tracker countdown and swath footprint geometry."""
    json_path = os.path.join(DATA_LIVE, "orbit_tracker.json")
    geojson_path = os.path.join(DATA_LIVE, "sentinel1_orbit_swath.geojson")

    assert os.path.exists(json_path), "orbit_tracker.json missing!"
    assert os.path.exists(geojson_path), "sentinel1_orbit_swath.geojson missing!"

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert "next_overpass" in data
    overpass = data["next_overpass"]
    assert overpass["platform"] in ("Sentinel-1A", "Sentinel-1C")
    assert overpass["track_id"] in (19, 27)
    assert overpass["seconds_remaining"] > 0
    assert len(overpass["countdown_formatted"]) > 0

    with open(geojson_path, "r", encoding="utf-8") as f:
        gj = json.load(f)

    assert gj["type"] == "FeatureCollection"
    feat_types = {f["properties"].get("layer_type") for f in gj["features"]}
    assert "sar_swath_polygon" in feat_types, "Missing swath polygon feature!"
    assert "orbit_ground_track" in feat_types, "Missing ground track line feature!"

def test_frontend_mirrors():
    """Verify all live feeds are mirrored to frontend public & dist directories."""
    required_files = [
        "live_river_gauges.json",
        "live_river_gauges.geojson",
        "live_weather_feed.json",
        "live_weather_feed.geojson",
        "orbit_tracker.json",
        "sentinel1_orbit_swath.geojson"
    ]

    for d in (FRONTEND_PUBLIC, FRONTEND_DIST):
        assert os.path.exists(d), f"Directory {d} does not exist!"
        for fname in required_files:
            p = os.path.join(d, fname)
            assert os.path.exists(p), f"Mirror missing: {p}"
            assert os.path.getsize(p) > 0, f"Mirrored file {p} is empty!"

if __name__ == "__main__":
    print("[*] Running Live Feeds test suite...")
    test_live_river_gauges()
    print("[+] Live River Gauges tests passed!")
    test_live_weather_feed()
    print("[+] Live Catchment Weather tests passed!")
    test_orbit_tracker()
    print("[+] Sentinel-1 Orbit Tracker tests passed!")
    test_frontend_mirrors()
    print("[+] Frontend mirror verification passed!")
    print("\n[SUCCESS] ALL LIVE FEEDS TESTS PASSED 100%!")
