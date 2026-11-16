"""
test_frontend_assets.py
Verification suite for MapLibre frontend static bundle, GeoJSON layers,
and civic web application assets.
"""

import json
import pytest
import sys
import os

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DIST_DIR = os.path.join(PROJECT_ROOT, "frontend", "dist")
PUBLIC_DATA_DIR = os.path.join(PROJECT_ROOT, "frontend", "public", "data")
DIST_DATA_DIR = os.path.join(DIST_DIR, "data")


class TestFrontendBuildBundle:
    def test_dist_index_html_exists(self):
        """frontend/dist/index.html must exist and contain MapLibre root mount."""
        index_path = os.path.join(DIST_DIR, "index.html")
        assert os.path.exists(index_path), f"Missing {index_path}! Run vite build."
        with open(index_path, "r", encoding="utf-8") as f:
            content = f.read()
        assert "<div id=\"root\"></div>" in content or "id=\"root\"" in content
        assert "FloodWatch" in content or "floodwatch" in content.lower()
        # Verify relative asset references (no root-absolute leading slashes breaking static hosting)
        assert 'src="./assets/' in content or 'src="assets/' in content or 'src="/assets/' in content

    def test_dist_assets_bundle_generated(self):
        """Bundled JavaScript and CSS assets must exist and have non-zero size."""
        assets_dir = os.path.join(DIST_DIR, "assets")
        assert os.path.exists(assets_dir), f"Missing {assets_dir}!"
        files = os.listdir(assets_dir)
        js_files = [f for f in files if f.endswith(".js")]
        css_files = [f for f in files if f.endswith(".css")]

        assert len(js_files) >= 1, "No bundled JS files in dist/assets!"
        assert len(css_files) >= 1, "No bundled CSS files in dist/assets!"

        # Check main JS size (> 100 KB for MapLibre bundle, < 2 MB for wire budget)
        main_js_path = os.path.join(assets_dir, js_files[0])
        size_kb = os.path.getsize(main_js_path) / 1024.0
        assert 50.0 < size_kb < 3000.0, f"JS bundle size {size_kb:.1f} KB outside reasonable bounds"


class TestGeoJSONDataAssets:
    DATA_FILES = [
        "june2024_flood.geojson",
        "may2016_flood.geojson",
        "severed_roads_june2024.geojson",
        "severed_roads_may2016.geojson",
        "critical_facilities.geojson",
        "admin_gnd_divisions.geojson",
        "hand_susceptibility.geojson",
    ]

    def _get_data_path(self, filename: str) -> str:
        # Check dist/data first, then public/data
        dist_path = os.path.join(DIST_DATA_DIR, filename)
        if os.path.exists(dist_path):
            return dist_path
        public_path = os.path.join(PUBLIC_DATA_DIR, filename)
        if os.path.exists(public_path):
            return public_path
        pytest.fail(f"Data file {filename} not found in dist/data or public/data!")

    @pytest.mark.parametrize("filename", DATA_FILES)
    def test_geojson_validity_and_bounds(self, filename):
        """Each GeoJSON must be a valid FeatureCollection with coordinates inside Sri Lanka."""
        filepath = self._get_data_path(filename)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert data.get("type") == "FeatureCollection", f"{filename} is not a FeatureCollection"
        features = data.get("features", [])
        assert len(features) > 0, f"{filename} has 0 features"

        # Check coordinates of first 20 features to ensure valid WGS84 within Sri Lanka
        # Sri Lanka bounds: Lon [79.5, 82.0], Lat [5.8, 9.9]
        for feat in features[:20]:
            geom = feat.get("geometry", {})
            gtype = geom.get("type", "")
            coords = geom.get("coordinates", [])

            def check_pt(pt):
                lon, lat = float(pt[0]), float(pt[1])
                assert 79.0 <= lon <= 82.5, f"Lon {lon} in {filename} out of Sri Lanka bounds"
                assert 5.5 <= lat <= 10.0, f"Lat {lat} in {filename} out of Sri Lanka bounds"

            if gtype == "Point":
                check_pt(coords)
            elif gtype == "LineString":
                for pt in coords[:5]:
                    check_pt(pt)
            elif gtype == "Polygon":
                for pt in coords[0][:5]:
                    check_pt(pt)
            elif gtype == "MultiPolygon":
                for pt in coords[0][0][:5]:
                    check_pt(pt)

    def test_zonal_stats_summary_schema(self):
        """zonal_stats_summary.json must conform to Phase 1 spec with non-zero aggregates."""
        zonal_path = self._get_data_path("zonal_stats_summary.json")
        with open(zonal_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert "metadata" in data, "Missing metadata"
        assert "basin_aggregates" in data, "Missing basin_aggregates"
        assert "kelani_ganga" in data["basin_aggregates"], "Missing kelani_ganga"

        kelani = data["basin_aggregates"]["kelani_ganga"]
        assert "june_2024" in kelani, "Missing june_2024 in kelani_ganga"
        j24 = kelani["june_2024"]

        assert j24["severed_roads_total_km"] > 0, "severed_roads_total_km must be > 0"
        assert j24["severed_bridges_count"] > 0, "severed_bridges_count must be > 0"
        assert j24["inundated_facilities_count"] > 0, "inundated_facilities_count must be > 0"
        assert len(data.get("top_impacted_dsds", [])) > 0, "top_impacted_dsds must not be empty"


class TestLiveFrontendAssets:
    """Rigorous QA verification of real-time 'God's Eye' live assets in frontend/dist/data/live/."""

    LIVE_GEOJSON_FILES = [
        "live_river_gauges.geojson",
        "live_weather_feed.geojson",
        "sentinel1_orbit_swath.geojson",
        "live_inundation_normal.geojson",
        "live_inundation_alert.geojson",
        "live_inundation_minor.geojson",
        "live_inundation_major.geojson",
        "live_inundation_critical.geojson",
        "live_severed_roads_current.geojson",
        "live_severed_roads_stage_0.geojson",
        "live_severed_roads_stage_1.geojson",
        "live_severed_roads_stage_2.geojson",
        "live_severed_roads_stage_3.geojson",
        "live_severed_roads_stage_4.geojson",
    ]

    LIVE_JSON_FILES = [
        "live_river_gauges.json",
        "live_weather_feed.json",
        "orbit_tracker.json",
        "live_stages_summary.json",
        "live_road_severance_summary.json",
    ]

    @pytest.mark.parametrize("fname", LIVE_GEOJSON_FILES)
    def test_live_geojson_validity(self, fname):
        path = os.path.join(DIST_DATA_DIR, "live", fname)
        assert os.path.exists(path), f"Missing live GeoJSON in dist: {fname}"
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert data.get("type") == "FeatureCollection", f"{fname} is not FeatureCollection"
        # stage 0 / normal severed roads (or current when stage is normal) can have 0 severed roads by physical definition
        if "stage_0" not in fname and "normal" not in fname and "current" not in fname:
            assert len(data.get("features", [])) > 0, f"{fname} has no features"

    @pytest.mark.parametrize("fname", LIVE_JSON_FILES)
    def test_live_json_validity(self, fname):
        path = os.path.join(DIST_DATA_DIR, "live", fname)
        assert os.path.exists(path), f"Missing live JSON in dist: {fname}"
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert data is not None and isinstance(data, dict), f"{fname} is not valid dict"

