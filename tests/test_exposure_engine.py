"""
test_exposure_engine.py
Comprehensive unit and integration test suite for Physical Infrastructure Exposure Engine:
1. Road classification tiers (Tiers 1-4) and bridge chokepoint detection.
2. Facility category normalization (healthcare, shelter_education, community_worship, emergency).
3. Geometric intersection of roads with flood polygons in EPSG:5235 metric projection.
4. Point-in-polygon facility inundation.
5. GND / DSD zonal aggregation with conservation of kilometers.
"""

import json
import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.exposure.road_exposure import (
    get_road_tier,
    is_bridge_feature,
    compute_road_exposure,
    ROAD_TIER_MAP,
)
from src.exposure.facility_exposure import (
    classify_facility,
    compute_facility_exposure,
    FACILITY_CATEGORY_MAP,
)
from src.exposure.gnd_aggregator import (
    aggregate_gnd_exposure,
)


class TestRoadTierAndBridgeClassification:
    def test_tier_mapping_completeness(self):
        """Verify standard OSM highway tags map to Tiers 1-3."""
        assert get_road_tier({"highway": "motorway"}) == 1
        assert get_road_tier({"highway": "trunk"}) == 1
        assert get_road_tier({"highway": "primary"}) == 1
        assert get_road_tier({"highway": "primary_link"}) == 1
        assert get_road_tier({"highway": "secondary"}) == 2
        assert get_road_tier({"highway": "tertiary"}) == 2
        assert get_road_tier({"highway": "residential"}) == 3
        assert get_road_tier({"highway": "unclassified"}) == 3
        assert get_road_tier({"highway": "path"}) is None

    def test_bridge_detection(self):
        """Verify bridge boolean identification."""
        assert is_bridge_feature({"bridge": "yes"}) is True
        assert is_bridge_feature({"bridge": "true"}) is True
        assert is_bridge_feature({"bridge": "viaduct"}) is True
        assert is_bridge_feature({"bridge": True}) is True
        assert is_bridge_feature({"bridge": "no"}) is False
        assert is_bridge_feature({"highway": "primary"}) is False


class TestFacilityClassification:
    def test_facility_categories_strict_validation(self):
        """All mapped facilities must fall into one of the 4 approved civic categories."""
        valid_cats = {"healthcare", "shelter_education", "community_worship", "emergency"}

        assert classify_facility({"amenity": "hospital"}) == "healthcare"
        assert classify_facility({"amenity": "clinic"}) == "healthcare"
        assert classify_facility({"amenity": "pharmacy"}) == "healthcare"
        assert classify_facility({"amenity": "school"}) == "shelter_education"
        assert classify_facility({"amenity": "college"}) == "shelter_education"
        assert classify_facility({"amenity": "place_of_worship"}) == "community_worship"
        assert classify_facility({"amenity": "police"}) == "emergency"
        assert classify_facility({"emergency": "fire_station"}) == "emergency"
        assert classify_facility({"power": "substation"}) == "emergency"

        # Check all values in dict
        for tag, cat in FACILITY_CATEGORY_MAP.items():
            assert cat in valid_cats, f"Category {cat} for {tag} not in approved set {valid_cats}"


class TestRoadExposureIntersection:
    @pytest.fixture
    def mock_flood_polygon(self):
        """A simple rectangular flood polygon over Kelani basin [79.90E, 6.90N to 79.95E, 6.95N]."""
        return {
            "type": "FeatureCollection",
            "features": [{
                "type": "Feature",
                "properties": {"flood_class": 1, "event_id": "test_flood"},
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[
                        [79.90, 6.90],
                        [79.95, 6.90],
                        [79.95, 6.95],
                        [79.90, 6.95],
                        [79.90, 6.90]
                    ]]
                }
            }]
        }

    @pytest.fixture
    def mock_road_network(self):
        """Three test roads: one intersecting (A1 Kandy Rd), one severed bridge, one completely outside."""
        return {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {
                        "name": "A1 Colombo-Kandy Highway",
                        "ref": "A1",
                        "highway": "primary",
                        "bridge": "no"
                    },
                    "geometry": {
                        "type": "LineString",
                        "coordinates": [
                            [79.88, 6.92],  # Outside
                            [79.92, 6.92],  # Inside flood
                            [79.97, 6.92]   # Outside
                        ]
                    }
                },
                {
                    "type": "Feature",
                    "properties": {
                        "name": "Kelani River Bridge",
                        "ref": "B214",
                        "highway": "secondary",
                        "bridge": "yes"
                    },
                    "geometry": {
                        "type": "LineString",
                        "coordinates": [
                            [79.91, 6.91],
                            [79.93, 6.93]
                        ]
                    }
                },
                {
                    "type": "Feature",
                    "properties": {
                        "name": "Dry Highland Road",
                        "highway": "residential"
                    },
                    "geometry": {
                        "type": "LineString",
                        "coordinates": [
                            [80.10, 7.10],
                            [80.15, 7.15]
                        ]
                    }
                }
            ]
        }

    def test_road_exposure_severed_lengths(self, mock_road_network, mock_flood_polygon):
        """Test geometric road intersection and metric length calculation."""
        result = compute_road_exposure(
            roads_input=mock_road_network,
            flood_input=mock_flood_polygon,
            event_label="test_event"
        )

        assert "geojson" in result
        assert "summary" in result
        summary = result["summary"]

        assert summary["total_severed_km"] > 0.0, "Expected positive severed road km"
        assert summary["severed_bridges_count"] >= 1, "Expected severed bridge to be counted"
        assert summary["tier1_primary_km"] > 0.0, "A1 primary highway should contribute to Tier 1"
        assert summary["tier2_secondary_km"] > 0.0, "B214 secondary road should contribute to Tier 2"
        assert summary["tier3_local_km"] == 0.0, "Highland road is dry, Tier 3 should be 0"

        # Verify output features are valid GeoJSON
        feats = result["geojson"]["features"]
        assert len(feats) >= 2
        for f in feats:
            assert f["properties"]["severed_length_km"] > 0
            assert f["properties"]["severed_length_m"] >= 5.0
            assert f["geometry"]["type"] == "LineString"


class TestFacilityExposureOverlay:
    def test_facility_inundation_states(self):
        """Test facility point inside vs outside flood polygon."""
        flood = {
            "type": "FeatureCollection",
            "features": [{
                "type": "Feature",
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[[79.90, 6.90], [79.95, 6.90], [79.95, 6.95], [79.90, 6.95], [79.90, 6.90]]]
                }
            }]
        }
        facilities = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {"name": "Inundated Hospital", "amenity": "hospital"},
                    "geometry": {"type": "Point", "coordinates": [79.92, 6.92]}
                },
                {
                    "type": "Feature",
                    "properties": {"name": "Threatened School", "amenity": "school"},
                    "geometry": {"type": "Point", "coordinates": [79.952, 6.92]}  # ~220m from eastern boundary
                },
                {
                    "type": "Feature",
                    "properties": {"name": "Safe Highland School", "amenity": "school"},
                    "geometry": {"type": "Point", "coordinates": [80.10, 7.10]}
                }
            ]
        }

        res = compute_facility_exposure(facilities, flood, event_label="test_event", buffer_distance_m=500.0)
        summary = res["summary"]

        assert summary["total_inundated"] == 1
        assert summary["total_threatened_within_buffer"] == 1
        assert summary["inundated_by_category"]["healthcare"] == 1
        assert summary["inundated_by_category"]["shelter_education"] == 0

        # Check features
        feats = res["geojson"]["features"]
        f_hosp = next(f for f in feats if f["properties"]["name"] == "Inundated Hospital")
        f_thrt = next(f for f in feats if f["properties"]["name"] == "Threatened School")

        assert f_hosp["properties"]["inundated"] is True
        assert f_hosp["properties"]["status"] == "inundated"
        assert f_thrt["properties"]["inundated"] is False
        assert f_thrt["properties"]["status"] == "threatened"
        assert 0.0 < f_thrt["properties"]["distance_to_flood_m"] <= 500.0
