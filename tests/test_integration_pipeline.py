"""
test_integration_pipeline.py
End-to-End Integration Test for FloodWatch Lanka Phase 1:
Data Ingestion -> SAR Inundation -> HAND Susceptibility -> Physical Exposure Engine -> Static Serving.
Verifies complete pipeline interoperability, metric conservation, and schema fidelity.
"""

import json
import numpy as np
import pytest
import sys
import os

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PROJECT_ROOT)

from src.core.speckle_filter import refined_lee_filter, linear_to_db, db_to_linear
from src.core.bimodal_threshold import compute_ashman_d, compute_otsu_threshold
from src.core.sar_processor import SARInundationProcessor
from src.core.hand_calculator import calculate_hand_layers
from src.exposure.road_exposure import compute_road_exposure
from src.exposure.facility_exposure import compute_facility_exposure
from src.exposure.gnd_aggregator import aggregate_gnd_exposure
from src.exposure.geo_transform import wgs84_polyline_length_km, wgs84_to_epsg5235


class TestEndToEndPipeline:
    @pytest.fixture
    def synthetic_basin_environment(self, tmp_path):
        """Build synthetic yet physically calibrated Kelani basin test datasets."""
        shape = (100, 100)
        rng = np.random.default_rng(42)

        # 1. SAR Scenes: 100x100 grid covering [79.88E, 6.90N] to [79.98E, 7.00N]
        # Pre-flood dry baseline (VV ~ -9 dB)
        vv_ref = rng.normal(loc=-9.0, scale=1.0, size=shape).astype(np.float32)

        # Event: River corridor inundated (rows 40 to 60, cols 10 to 90) -> VV drops to -21 dB
        vv_event = np.copy(vv_ref)
        vv_event[40:60, 10:90] = rng.normal(loc=-21.0, scale=0.8, size=(20, 80))

        # Flooded paddy double-bounce zone (rows 30 to 40, cols 20 to 60) -> VV rises to -7 dB
        vv_event[30:40, 20:60] = -7.0
        vv_ref[30:40, 20:60] = -14.0  # Delta = +7 dB > +3 dB

        # Bragg wind patch (rows 60 to 70, cols 30 to 50) -> VV rises to -11 dB, but VH drops to -26 dB
        vv_event[60:70, 30:50] = -11.0
        vh_event = rng.normal(loc=-16.0, scale=1.0, size=shape).astype(np.float32)
        vh_event[40:60, 10:90] = -27.0
        vh_event[60:70, 30:50] = -26.0

        # 2. Topography: River corridor at 4m MSL, valley slopes up to 25m
        dem = np.full(shape, 20.0, dtype=np.float32)
        dem[30:70, :] = 4.0

        # Precomputed slope & HAND
        slope = np.full(shape, 1.0, dtype=np.float32)
        slope[0:15, :] = 8.0  # Top ridge is steep > 5 deg (masked)

        hand = np.full(shape, 10.0, dtype=np.float32)
        hand[30:70, :] = 1.0  # Floodplain HAND = 1.0m (Tier 1)

        jrc = np.zeros(shape, dtype=np.float32)
        # Permanent channel at row 50
        jrc[48:52, 10:90] = 90.0

        # 3. Roads GeoJSON
        roads_geojson = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {"name": "A1 Colombo-Kandy Rd", "highway": "primary", "ref": "A1", "bridge": "no"},
                    "geometry": {
                        "type": "LineString",
                        "coordinates": [[79.88, 6.95], [79.93, 6.95], [79.98, 6.95]]
                    }
                },
                {
                    "type": "Feature",
                    "properties": {"name": "Kelani River Bridge", "highway": "primary", "ref": "A1", "bridge": "yes"},
                    "geometry": {
                        "type": "LineString",
                        "coordinates": [[79.92, 6.945], [79.94, 6.955]]
                    }
                },
                {
                    "type": "Feature",
                    "properties": {"name": "B214 Secondary Connector", "highway": "secondary", "ref": "B214", "bridge": "no"},
                    "geometry": {
                        "type": "LineString",
                        "coordinates": [[79.91, 6.92], [79.91, 6.98]]
                    }
                }
            ]
        }

        # 4. Critical Facilities GeoJSON
        facilities_geojson = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {"name": "Angoda IDH Hospital", "amenity": "hospital"},
                    "geometry": {"type": "Point", "coordinates": [79.93, 6.955]}
                },
                {
                    "type": "Feature",
                    "properties": {"name": "Kelaniya Maha Vidyalaya (Shelter)", "amenity": "school"},
                    "geometry": {"type": "Point", "coordinates": [79.92, 6.942]}
                },
                {
                    "type": "Feature",
                    "properties": {"name": "Highland Police Station", "amenity": "police"},
                    "geometry": {"type": "Point", "coordinates": [79.90, 6.99]}
                }
            ]
        }

        # 5. GND Administrative Boundary
        gnd_geojson = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {
                        "pcode": "LK1101",
                        "name_en": "Kolonnawa East",
                        "name_si": "කොලොන්නාව නැගෙනහිර",
                        "dsd_name": "Kolonnawa",
                        "district": "Colombo"
                    },
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [[
                            [79.88, 6.90],
                            [79.98, 6.90],
                            [79.98, 7.00],
                            [79.88, 7.00],
                            [79.88, 6.90]
                        ]]
                    }
                }
            ]
        }

        return {
            "vv_event": vv_event,
            "vv_ref": vv_ref,
            "vh_event": vh_event,
            "dem": dem,
            "hand": hand,
            "slope": slope,
            "jrc": jrc,
            "roads": roads_geojson,
            "facilities": facilities_geojson,
            "gnd": gnd_geojson,
            "tmp_path": str(tmp_path)
        }

    def test_complete_integration_cycle(self, synthetic_basin_environment):
        """Execute full integration cycle and verify data flow consistency."""
        env = synthetic_basin_environment
        out_dir = env["tmp_path"]

        # Phase 1 Step 1: SAR Processing
        processor = SARInundationProcessor(
            pixel_size_m=30.0,
            mmu_sqm=900.0,
            slope_mask_deg=5.0,
            hand_mask_m=5.5,
            jrc_permanent_water_pct=80.0
        )
        sar_res = processor.process_scene(
            vv_event=env["vv_event"],
            vv_ref=env["vv_ref"],
            vh_event=env["vh_event"],
            hand=env["hand"],
            slope=env["slope"],
            jrc_occurrence=env["jrc"],
            bbox=(79.88, 6.90, 79.98, 7.00),
            event_id="e2e_june_2024"
        )

        flood_geojson = sar_res["geojson"]
        assert len(flood_geojson["features"]) > 0, "SAR processor produced 0 flood features"

        # Phase 1 Step 2: Road Exposure Calculation
        road_res = compute_road_exposure(
            roads_input=env["roads"],
            flood_input=flood_geojson,
            output_dir=out_dir,
            event_label="e2e_test"
        )
        road_summary = road_res["summary"]
        assert road_summary["total_severed_km"] > 0
        assert road_summary["tier1_primary_km"] > 0
        assert road_summary["severed_bridges_count"] >= 1

        # Phase 1 Step 3: Critical Facilities Inundation
        fac_res = compute_facility_exposure(
            facilities_input=env["facilities"],
            flood_input=flood_geojson,
            output_dir=out_dir,
            event_label="e2e_test"
        )
        fac_summary = fac_res["summary"]
        assert fac_summary["total_inundated"] >= 1
        assert fac_summary["inundated_by_category"]["healthcare"] >= 1

        # Phase 1 Step 4: Grama Niladhari Zonal Aggregation
        gnd_res = aggregate_gnd_exposure(
            gnd_boundaries_input=env["gnd"],
            severed_roads_input=road_res["geojson"],
            inundated_facs_input=fac_res["geojson"],
            flood_polygons_input=flood_geojson,
            output_dir=out_dir,
            event_label="e2e_test"
        )
        zonal = gnd_res["zonal_gnd_summary"]
        assert len(zonal) == 1
        gnd_record = zonal[0]
        assert gnd_record["gnd_pcode"] == "LK1101"
        assert gnd_record["roads_submerged_km"]["total"] > 0
        assert gnd_record["inundated_facilities"]["total"] >= 1

        # Phase 1 Step 5: Kilometer Conservation Validation
        # Total kilometers in GND record must equal or closely match road exposure total
        diff_km = abs(gnd_record["roads_submerged_km"]["total"] - road_summary["total_severed_km"])
        assert diff_km < 0.1, f"Kilometer conservation mismatch: {diff_km} km discrepancy"
