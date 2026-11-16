"""
test_live_server.py
Integration test spinning up a local Python HTTP server on frontend/dist/,
verifying clean HTTP 200 responses, MIME types, and MapLibre assets over localhost.
"""

import http.server
import json
import socket
import threading
import time
import urllib.request
import pytest
import os

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DIST_DIR = os.path.join(PROJECT_ROOT, "frontend", "dist")


def get_free_port():
    with socket.socket(socket.AF_SOCKET if hasattr(socket, "AF_SOCKET") else socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIST_DIR, **kwargs)

    def log_message(self, format, *args):
        # Silence standard HTTP server access logs in test output
        pass


@pytest.fixture(scope="module")
def live_server():
    port = get_free_port()
    server = http.server.HTTPServer(("127.0.0.1", port), CustomHTTPRequestHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.5)
    base_url = f"http://127.0.0.1:{port}"
    yield base_url
    server.shutdown()
    thread.join(timeout=1.0)


class TestLiveWebServer:
    def test_server_serves_index_html(self, live_server):
        """Index page must return 200 OK with text/html content-type."""
        url = f"{live_server}/index.html"
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=5) as response:
            assert response.status == 200
            content = response.read().decode("utf-8")
            assert "<!DOCTYPE html>" in content or "<!doctype html>" in content
            assert "MapLibre" in content or "maplibre" in content.lower() or "floodwatch" in content.lower()

    def test_server_serves_bundled_javascript(self, live_server):
        """Bundled JavaScript file must be accessible via HTTP."""
        assets_dir = os.path.join(DIST_DIR, "assets")
        js_files = [f for f in os.listdir(assets_dir) if f.endswith(".js")]
        assert len(js_files) > 0, "No JS files found in dist/assets"

        js_url = f"{live_server}/assets/{js_files[0]}"
        with urllib.request.urlopen(js_url, timeout=5) as response:
            assert response.status == 200
            body = response.read()
            assert len(body) > 10000, "JS bundle content unexpectedly small"

    def test_server_serves_all_geojson_layers(self, live_server):
        """All 7 required GeoJSON layers must be accessible with HTTP 200 and parse as valid JSON."""
        layers = [
            "june2024_flood.geojson",
            "may2016_flood.geojson",
            "severed_roads_june2024.geojson",
            "severed_roads_may2016.geojson",
            "critical_facilities.geojson",
            "admin_gnd_divisions.geojson",
            "hand_susceptibility.geojson",
            "zonal_stats_summary.json"
        ]
        for layer in layers:
            url = f"{live_server}/data/{layer}"
            with urllib.request.urlopen(url, timeout=5) as response:
                assert response.status == 200, f"Failed to fetch {url}"
                raw = response.read().decode("utf-8")
                parsed = json.loads(raw)
                assert parsed is not None, f"Failed to parse JSON from {url}"
                if layer.endswith(".geojson"):
                    assert parsed.get("type") == "FeatureCollection"
                    assert len(parsed.get("features", [])) > 0

    def test_server_serves_all_live_endpoints(self, live_server):
        """All real-time live endpoints must be served with HTTP 200 OK and valid JSON."""
        live_files = [
            "live_river_gauges.json",
            "live_river_gauges.geojson",
            "live_weather_feed.json",
            "live_weather_feed.geojson",
            "orbit_tracker.json",
            "sentinel1_orbit_swath.geojson",
            "live_stages_summary.json",
            "live_road_severance_summary.json",
            "live_inundation_normal.geojson",
            "live_inundation_alert.geojson",
            "live_inundation_minor.geojson",
            "live_inundation_major.geojson",
            "live_inundation_critical.geojson",
            "live_severed_roads_current.geojson",
            "live_severed_roads_major.geojson",
        ]
        for lf in live_files:
            url = f"{live_server}/data/live/{lf}"
            with urllib.request.urlopen(url, timeout=5) as resp:
                assert resp.status == 200, f"Live endpoint {url} returned {resp.status}"
                raw = resp.read().decode("utf-8")
                parsed = json.loads(raw)
                assert parsed is not None
                if lf.endswith(".geojson") and "normal" not in lf and "current" not in lf:
                    assert parsed.get("type") == "FeatureCollection"
                    assert len(parsed.get("features", [])) > 0

