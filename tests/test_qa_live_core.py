"""
tests/test_qa_live_core.py
Comprehensive QA verification suite for real-time live telemetry, orbit tracking,
and dynamic river stage inundation modeling.
"""

import json
import math
import os
import sys
from pathlib import Path
import pytest
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

DATA_LIVE_DIR = PROJECT_ROOT / "data" / "live"
DIST_LIVE_DIR = PROJECT_ROOT / "frontend" / "dist" / "data" / "live"


# ==============================================================================
# 1. LIVE RIVER GAUGES VERIFICATION
# ==============================================================================
class TestLiveRiverGaugesQA:
    @pytest.fixture(autouse=True)
    def setup_data(self):
        json_file = DATA_LIVE_DIR / "live_river_gauges.json"
        geojson_file = DATA_LIVE_DIR / "live_river_gauges.geojson"
        assert json_file.exists(), f"Missing {json_file}"
        assert geojson_file.exists(), f"Missing {geojson_file}"
        with open(json_file, "r", encoding="utf-8") as f:
            self.json_data = json.load(f)
        with open(geojson_file, "r", encoding="utf-8") as f:
            self.geojson_data = json.load(f)

    def test_station_count_and_basins(self):
        stations = self.json_data["stations"]
        assert len(stations) == 11, f"Expected 11 ID stations, got {len(stations)}"
        
        basins = {s["basin"] for s in stations}
        assert "Kelani Ganga" in basins, "Kelani Ganga basin missing"
        assert "Kalu Ganga" in basins, "Kalu Ganga basin missing"
        
        kelani_stations = [s for s in stations if s["basin"] == "Kelani Ganga"]
        kalu_stations = [s for s in stations if s["basin"] == "Kalu Ganga"]
        assert len(kelani_stations) >= 5, f"Expected >=5 Kelani stations, got {len(kelani_stations)}"
        assert len(kalu_stations) >= 4, f"Expected >=4 Kalu stations, got {len(kalu_stations)}"

    def test_gauge_threshold_monotonicity(self):
        """Ensure threshold levels are strictly ascending: Alert < Minor < Major."""
        for s in self.json_data["stations"]:
            t = s["thresholds_m"]
            assert t["alert"] < t["minor_flood"], f"Station {s['name']}: Alert {t['alert']} >= Minor {t['minor_flood']}"
            assert t["minor_flood"] < t["major_flood"], f"Station {s['name']}: Minor {t['minor_flood']} >= Major {t['major_flood']}"
            if "critical" in t:
                assert t["major_flood"] <= t["critical"]

    def test_unit_conversion_fidelity(self):
        """Ensure metric meters and imperial feet are physically equivalent within 1%."""
        for s in self.json_data["stations"]:
            m = s["current_stage_m"]
            ft = s["current_stage_ft"]
            expected_ft = m * 3.28084
            assert abs(ft - expected_ft) < 0.05, f"Station {s['name']} stage mismatch: {m}m vs {ft}ft"

    def test_rate_of_change_trend_agreement(self):
        """Ensure rate of change sign matches trend label."""
        for s in self.json_data["stations"]:
            roc = s.get("rate_of_change_m_per_hr", 0.0)
            trend = s.get("trend", "Steady")
            if trend == "Rising":
                assert roc >= 0.0, f"Station {s['name']} marked Rising but roc={roc}"
            elif trend == "Falling":
                assert roc <= 0.0, f"Station {s['name']} marked Falling but roc={roc}"

    def test_hydrograph_continuity(self):
        """Ensure 24h hydrographs have >=24 entries with valid physical ranges."""
        for s in self.json_data["stations"]:
            hg = s["hydrograph_24h"]
            assert len(hg) >= 24
            stages = [h["stage_m"] for h in hg]
            assert all(st > 0.0 for st in stages), f"Station {s['name']} has non-positive stage in hydrograph"
            assert all(not math.isnan(st) and not math.isinf(st) for st in stages)

    def test_geojson_point_layer_matching(self):
        """Ensure GeoJSON features match JSON stations 1:1 with correct coordinates."""
        features = self.geojson_data["features"]
        assert len(features) == 11
        for feat in features:
            props = feat["properties"]
            coords = feat["geometry"]["coordinates"]
            assert 79.8 <= coords[0] <= 80.6, f"Invalid longitude: {coords[0]}"
            assert 6.5 <= coords[1] <= 7.2, f"Invalid latitude: {coords[1]}"
            assert props["status_code"] in ("normal", "alert", "minor", "minor_flood", "major", "major_flood", "critical")
            assert "marker_color" in props
            assert props["alert_m"] < props["minor_m"] < props["major_m"]


# ==============================================================================
# 2. LIVE WEATHER & CATCHMENT PRECIPITATION VERIFICATION
# ==============================================================================
class TestLiveWeatherQA:
    @pytest.fixture(autouse=True)
    def setup_data(self):
        json_file = DATA_LIVE_DIR / "live_weather_feed.json"
        geojson_file = DATA_LIVE_DIR / "live_weather_feed.geojson"
        assert json_file.exists()
        assert geojson_file.exists()
        with open(json_file, "r", encoding="utf-8") as f:
            self.json_data = json.load(f)
        with open(geojson_file, "r", encoding="utf-8") as f:
            self.geojson_data = json.load(f)

    def test_catchment_coverage(self):
        catchments = self.json_data["catchments"]
        assert len(catchments) == 4
        names = " ".join([c["name"] for c in catchments])
        for key in ["Kitulgala", "Avissawella", "Colombo", "Ratnapura"]:
            assert key in names, f"Missing catchment matching {key}"

    def test_rainfall_metrics_non_negative(self):
        for c in self.json_data["catchments"]:
            metrics = c["rainfall_metrics"]
            assert metrics["past_24h_total_mm"] >= 0.0
            assert metrics["forecast_next_24h_mm"] >= 0.0
            assert metrics["antecedent_precip_index"] >= 0.0

    def test_hourly_timeline_integrity(self):
        for c in self.json_data["catchments"]:
            tl = c["rainfall_timeline_48h"]
            assert len(tl) >= 24
            for pt in tl:
                assert "time" in pt
                assert "rain_mm" in pt
                assert pt["rain_mm"] >= 0.0


# ==============================================================================
# 3. SENTINEL-1 ORBIT TRACKER QA
# ==============================================================================
class TestOrbitTrackerQA:
    @pytest.fixture(autouse=True)
    def setup_data(self):
        json_file = DATA_LIVE_DIR / "orbit_tracker.json"
        geojson_file = DATA_LIVE_DIR / "sentinel1_orbit_swath.geojson"
        assert json_file.exists()
        assert geojson_file.exists()
        with open(json_file, "r", encoding="utf-8") as f:
            self.json_data = json.load(f)
        with open(geojson_file, "r", encoding="utf-8") as f:
            self.geojson_data = json.load(f)

    def test_ephemeris_properties(self):
        overpass = self.json_data["next_overpass"]
        telem = self.json_data["satellite_telemetry"]
        assert overpass["platform"] in ("Sentinel-1A", "Sentinel-1C")
        assert overpass["track_id"] in (19, 27)
        assert overpass["seconds_remaining"] > 0
        assert 600 < telem["altitude_km"] < 800
        assert telem["velocity_kms"] > 7.0

    def test_swath_geometry_bounds(self):
        features = self.geojson_data["features"]
        swaths = [f for f in features if f["properties"].get("layer_type") == "sar_swath_polygon"]
        tracks = [f for f in features if f["properties"].get("layer_type") == "orbit_ground_track"]
        
        assert len(swaths) >= 1, "Missing SAR swath polygon"
        assert len(tracks) >= 1, "Missing orbit ground track line"

        # Check swath coordinates span Sri Lanka region
        swath_geom = swaths[0]["geometry"]
        assert swath_geom["type"] == "Polygon"
        ring = swath_geom["coordinates"][0]
        lons = [p[0] for p in ring]
        lats = [p[1] for p in ring]
        assert min(lons) <= 80.0 <= max(lons), "Swath longitude does not encompass central Sri Lanka"
        assert min(lats) <= 7.0 <= max(lats), "Swath latitude does not encompass central Sri Lanka"


# ==============================================================================
# 4. DYNAMIC HAND STAGE INUNDATION MODEL QA
# ==============================================================================
class TestDynamicInundationQA:
    def test_dynamic_stage_monotonicity_and_depths(self):
        from src.core.live_inundation_model import LiveInundationModel, STAGE_LEVELS
        
        model = LiveInundationModel()
        stages = ["normal", "alert", "minor", "major", "critical"]
        areas = []
        max_depths = []

        for stg in stages:
            cfg = STAGE_LEVELS[stg]
            res = model.simulate_stage_rise(
                delta_h=cfg["delta_h_m"],
                stage_name=cfg["stage_name"],
                stage_key=stg,
                color=cfg["color"]
            )
            stats = res["stats"]
            area_km2 = stats["inundated_area_sqkm"]
            max_d = stats["max_water_depth_m"]
            areas.append(area_km2)
            max_depths.append(max_d)

            # Assert depth does not exceed stage rise + small buffer
            if cfg["delta_h_m"] > 0:
                assert max_d <= cfg["delta_h_m"] + 0.1, f"Max depth {max_d}m exceeded delta_h {cfg['delta_h_m']}m"

        # Check monotonic area expansion: Normal <= Alert <= Minor <= Major <= Critical
        for i in range(len(areas) - 1):
            assert areas[i] <= areas[i + 1] + 1e-3, (
                f"Non-monotonic inundation area between {stages[i]} ({areas[i]} km²) "
                f"and {stages[i+1]} ({areas[i+1]} km²)"
            )

    def test_staged_dist_files_integrity(self):
        """Ensure all required live stage GeoJSON files exist in frontend/dist/data/live/."""
        required_stages = ["normal", "alert", "minor", "major", "critical"]
        for s in required_stages:
            name_file = DIST_LIVE_DIR / f"live_inundation_{s}.geojson"
            assert name_file.exists(), f"Missing {name_file}"
            with open(name_file, "r", encoding="utf-8") as f:
                doc = json.load(f)
            assert doc["type"] == "FeatureCollection"
            assert len(doc["features"]) > 0, f"Empty features in {name_file}"
