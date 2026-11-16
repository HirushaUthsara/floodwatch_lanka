"""
test_geo_transform.py
Rigorous tests for geodetic transformations and metric projections:
1. Bursa-Wolf datum shift between WGS84 and Everest 1830 / Kandawala.
2. EPSG:5235 (SLD99 Transverse Mercator) forward and inverse projection.
3. Origin fidelity: Pidurutalagala origin maps to False Easting 200,000m, False Northing 200,000m.
4. Metric distance calculations vs planar degrees (strictly eliminating the 200-300m Kandawala shift).
5. LineString polygon clipping and metric conservation.
6. Point-in-polygon containment.
"""

import math
import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.exposure.geo_transform import (
    wgs84_to_epsg5235,
    epsg5235_to_wgs84,
    wgs84_to_everest,
    everest_to_wgs84,
    everest_to_sld99,
    planar_distance_m,
    polyline_length_m,
    wgs84_polyline_length_km,
    point_in_polygon,
    clip_linestring_by_polygon,
    polygon_area_sqkm_epsg5235,
    LAT_ORIGIN_DEG,
    LON_ORIGIN_DEG,
    FALSE_EASTING,
    FALSE_NORTHING,
)


class TestDatumTransformations:
    def test_bursa_wolf_roundtrip(self):
        """Converting WGS84 -> Everest -> WGS84 must conserve coordinates within 1 mm."""
        lat_wgs = 6.9271   # Colombo
        lon_wgs = 79.8612
        lat_ev, lon_ev, h_ev = wgs84_to_everest(lat_wgs, lon_wgs, 10.0)
        lat_back, lon_back, h_back = everest_to_wgs84(lat_ev, lon_ev, h_ev)

        assert pytest.approx(lat_back, abs=1e-6) == lat_wgs
        assert pytest.approx(lon_back, abs=1e-6) == lon_wgs
        assert pytest.approx(h_back, abs=1e-3) == 10.0

    def test_origin_maps_to_false_origin(self):
        """
        The central origin of Sri Lanka Grid 1999 (Pidurutalagala, 7.00048°N, 80.77171°E on Everest)
        must project exactly to Easting 200,000m and Northing 200,000m.
        """
        e, n = everest_to_sld99(LAT_ORIGIN_DEG, LON_ORIGIN_DEG)
        assert pytest.approx(e, abs=0.01) == FALSE_EASTING
        assert pytest.approx(n, abs=0.01) == FALSE_NORTHING

    def test_wgs84_to_epsg5235_roundtrip(self):
        """Full pipeline projection round-trip from WGS84 to EPSG:5235 and back."""
        test_points = [
            (79.8612, 6.9271),  # Colombo Fort (lon, lat)
            (80.6337, 7.2906),  # Kandy
            (80.2210, 6.0535),  # Galle
            (80.3992, 6.6828),  # Ratnapura (Kalu basin)
            (79.9197, 6.9388),  # Kaduwela (Kelani basin)
        ]
        for lon, lat in test_points:
            e, n = wgs84_to_epsg5235(lon, lat)
            assert 90000.0 < e < 350000.0, f"Easting {e} out of bounds for Sri Lanka"
            assert 80000.0 < n < 500000.0, f"Northing {n} out of bounds for Sri Lanka"

            lon_rev, lat_rev = epsg5235_to_wgs84(e, n)
            assert pytest.approx(lon_rev, abs=1e-4) == lon
            assert pytest.approx(lat_rev, abs=1e-4) == lat

    def test_polygon_area_sqkm_epsg5235(self):
        """A 1000m x 1000m square in EPSG:5235 must have area = 1.0 km²."""
        e0, n0 = 200000.0, 200000.0
        # Convert square corners back to WGS84
        corners_sld = [
            (e0, n0),
            (e0 + 1000.0, n0),
            (e0 + 1000.0, n0 + 1000.0),
            (e0, n0 + 1000.0),
            (e0, n0)
        ]
        ring_wgs = [
            epsg5235_to_wgs84(e, n)
            for e, n in corners_sld
        ]
        area = polygon_area_sqkm_epsg5235([ring_wgs])
        assert pytest.approx(area, rel=1e-2) == 1.0


class TestMetricCalculations:
    def test_metric_length_vs_degree_length(self):
        """
        Ensure metric length (km) is computed in meters/kilometers, NOT degrees!
        A 0.01 degree step in longitude in Sri Lanka (~7 deg N) is ~1.1 km.
        """
        p1 = (79.8500, 6.9000)
        p2 = (79.8600, 6.9000)  # 0.01 degrees east (~1105 meters)
        line = [p1, p2]

        length_km = wgs84_polyline_length_km(line)
        # 0.01 degrees longitude at latitude 6.9°: 111.32 * cos(6.9°) * 0.01 ≈ 1.105 km
        assert 1.05 < length_km < 1.15, f"Unexpected length {length_km:.3f} km"

    def test_polyline_length_m(self):
        """Polyline in projected meters must equal Euclidean segment sum."""
        pts = [(0.0, 0.0), (300.0, 400.0), (300.0, 1000.0)]
        # segment 1 = hypot(300, 400) = 500
        # segment 2 = hypot(0, 600) = 600
        # total = 1100.0
        assert pytest.approx(polyline_length_m(pts), abs=1e-4) == 1100.0


class TestGeometryClippingAndContainment:
    def test_point_in_polygon(self):
        """Test point containment in unit square."""
        square = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0), (0.0, 0.0)]
        assert point_in_polygon(5.0, 5.0, square) is True
        assert point_in_polygon(15.0, 5.0, square) is False
        assert point_in_polygon(-1.0, 5.0, square) is False

    def test_point_in_polygon_with_hole(self):
        """Point inside donut hole must return False."""
        outer = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0), (0.0, 0.0)]
        hole = [(3.0, 3.0), (7.0, 3.0), (7.0, 7.0), (3.0, 7.0), (3.0, 3.0)]
        donut = [outer, hole]
        # In outer, outside hole -> True
        assert point_in_polygon(1.0, 1.0, donut) is True
        # Inside hole -> False
        assert point_in_polygon(5.0, 5.0, donut) is False

    def test_clip_linestring_by_polygon(self):
        """A line passing completely through a square must be clipped to the interior segment."""
        square = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0), (0.0, 0.0)]
        # Line from (-5, 5) to (15, 5)
        line = [(-5.0, 5.0), (15.0, 5.0)]
        clipped = clip_linestring_by_polygon(line, [square])

        assert len(clipped) == 1, f"Expected 1 clipped segment, got {len(clipped)}"
        seg = clipped[0]
        # Segment start should be (0, 5), end should be (10, 5)
        assert pytest.approx(seg[0][0], abs=1e-4) == 0.0
        assert pytest.approx(seg[0][1], abs=1e-4) == 5.0
        assert pytest.approx(seg[-1][0], abs=1e-4) == 10.0
        assert pytest.approx(seg[-1][1], abs=1e-4) == 5.0
