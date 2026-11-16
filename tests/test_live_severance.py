"""
test_live_severance.py
Rigorous automated test suite for Real-Time Live Road Severance & Bridge Isolation Engine.

Validates:
1. Dynamic stage progression: Monotonic growth of severed road km across stages (0 to 4).
2. Bridge chokepoint severance hierarchy (New Kelani, Sedawatte, Kaduwela, Hanwella).
3. Highway corridor coverage (A1, Low Level Rd, B214, B096).
4. Dual-alias GeoJSON asset integrity and schema compliance.
5. Live telemetry active stage determination.
"""

import os
import json
import pytest
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PROJECT_ROOT)

from src.exposure.live_road_severance import (
    build_and_export_live_road_severance,
    evaluate_stage_road_severance,
    determine_active_live_stage,
    load_road_network,
    LIVE_STAGES_CONFIG
)


class TestLiveRoadSeveranceProgression:
    @pytest.fixture(scope="class")
    def severance_run(self):
        """Run the live road severance engine once and retain results for assertions."""
        return build_and_export_live_road_severance()

    def test_monotonic_severance_growth(self, severance_run):
        """Total severed kilometers must strictly grow as river stage rises."""
        summary = severance_run["master_summary"]["stages"]

        km_0 = summary["normal"]["total_severed_km"]
        km_1 = summary["alert"]["total_severed_km"]
        km_2 = summary["minor"]["total_severed_km"]
        km_3 = summary["major"]["total_severed_km"]
        km_4 = summary["critical"]["total_severed_km"]

        assert km_0 == 0.0, "Normal baseflow stage must have 0.0 severed kilometers"
        assert km_1 > km_0, f"Alert stage ({km_1}km) should be greater than normal ({km_0}km)"
        assert km_2 > km_1, f"Minor flood ({km_2}km) should exceed alert stage ({km_1}km)"
        assert km_3 > km_2, f"Major flood ({km_3}km) should exceed minor flood ({km_2}km)"
        assert km_4 > km_3, f"Critical crest ({km_4}km) should exceed major flood ({km_3}km)"

    def test_bridge_chokepoint_progression(self, severance_run):
        """Bridge closures must accurately reflect hydrologic stage elevation thresholds."""
        summary = severance_run["master_summary"]["stages"]

        b_0 = summary["normal"]["severed_bridges_count"]
        b_1 = summary["alert"]["severed_bridges_count"]
        b_2 = summary["minor"]["severed_bridges_count"]
        b_3 = summary["major"]["severed_bridges_count"]
        b_4 = summary["critical"]["severed_bridges_count"]

        assert b_0 == 0, "Normal baseflow must have 0 severed bridges"
        assert b_1 == 0, "Alert level (+1.5m) does not reach bridge superstructures"
        assert b_2 >= 1, "Minor flood (+2.5m) must sever low Sedawatte bridge approach"
        assert b_3 >= 3, "Major flood (+4.0m) must sever New Kelani & Kaduwela bridge approaches"
        assert b_4 >= 4, "Critical crest (+5.5m) must sever all river bridge crossings including Hanwella"

    def test_named_highway_corridors_at_major_stage(self, severance_run):
        """Major flood stage must register inundation on primary national highway corridors."""
        major_stage = severance_run["master_summary"]["stages"]["major"]
        corridors = {h["name"] for h in major_stage["by_highway"]}

        assert any("A1" in c for c in corridors), "A1 Colombo-Kandy Road must be severed at Major Stage"
        assert any("Low Level" in c for c in corridors), "Low Level Road must be severed at Major Stage"
        assert any("Sedawatte" in c for c in corridors), "Sedawatte crossing must be severed at Major Stage"
        assert any("B214" in c or "Kaduwela" in c for c in corridors), "Kaduwela B214 corridor must be severed"

    def test_dual_alias_files_exist_and_valid(self):
        """Verify all dual-alias GeoJSON files and master summary JSON are properly written."""
        live_dir = os.path.join(PROJECT_ROOT, "frontend", "public", "data", "live")
        required_files = [
            "live_severed_roads_stage_0.geojson",
            "live_severed_roads_stage_1.geojson",
            "live_severed_roads_stage_2.geojson",
            "live_severed_roads_stage_3.geojson",
            "live_severed_roads_stage_4.geojson",
            "live_severed_roads_normal.geojson",
            "live_severed_roads_alert.geojson",
            "live_severed_roads_minor.geojson",
            "live_severed_roads_major.geojson",
            "live_severed_roads_critical.geojson",
            "live_severed_roads_current.geojson",
            "live_road_severance_summary.json"
        ]
        for fname in required_files:
            p = os.path.join(live_dir, fname)
            assert os.path.exists(p), f"Missing live severance file: {fname}"
            assert os.path.getsize(p) > 0, f"File {fname} is empty!"
            with open(p, "r", encoding="utf-8") as f:
                doc = json.load(f)
            if fname.endswith(".geojson"):
                assert doc.get("type") == "FeatureCollection"
                for feat in doc.get("features", []):
                    assert feat["geometry"]["type"] == "LineString"
                    assert feat["properties"]["severed_length_km"] > 0
                    assert "impassable_for" in feat["properties"]


class TestActiveLiveStageDetermination:
    def test_gauge_threshold_mappings(self):
        """Verify dynamic gauge reading maps to correct stage."""
        mock_gauges_alert = {
            "stations": [{
                "name": "Nagalagam Street (Modara / Colombo)",
                "current_stage_m": 1.66,
                "thresholds_m": {"alert": 1.52, "minor": 2.13, "major": 2.74, "critical": 3.66}
            }]
        }
        idx, key = determine_active_live_stage(mock_gauges_alert)
        assert idx == 1
        assert key == "alert"

        mock_gauges_major = {
            "stations": [{
                "name": "Nagalagam Street (Modara / Colombo)",
                "current_stage_m": 3.10,
                "thresholds_m": {"alert": 1.52, "minor": 2.13, "major": 2.74, "critical": 3.66}
            }]
        }
        idx, key = determine_active_live_stage(mock_gauges_major)
        assert idx == 3
        assert key == "major"
