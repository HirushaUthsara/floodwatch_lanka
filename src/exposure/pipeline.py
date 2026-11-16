"""
pipeline.py
Physical Infrastructure Exposure Engine Orchestrator for FloodWatch Lanka Phase 1.

Executes end-to-end exposure analysis for June 2024 and May 2016 flood events:
1. Intersects OpenStreetMap highway network with SAR inundation polygons in EPSG:5235 (SLD99).
2. Intersects critical community infrastructure (hospitals, schools/shelters, worship, emergency).
3. Performs zonal aggregation at Grama Niladhari Division (GND) level with UN OCHA P-codes.
4. Serializes GeoJSON layers and master zonal summary JSON across data/output/, dist/, and frontend/public/data/.
"""

import os
import json
import shutil
from typing import Dict, Any, Optional

from .geo_transform import wgs84_to_epsg5235
from .road_exposure import compute_road_exposure
from .facility_exposure import compute_facility_exposure
from .gnd_aggregator import aggregate_gnd_exposure, generate_master_zonal_stats_summary
from .pilot_data_generator import (
    generate_pilot_roads,
    generate_pilot_facilities,
    generate_pilot_gnd_boundaries,
    generate_pilot_flood_polygons
)


def _find_or_fallback(file_candidates: list, fallback_generator):
    """Attempt to load from candidate file paths; fall back to generator if none exist."""
    for path in file_candidates:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    print(f"[+] Loaded dataset from {path}")
                    return data
            except Exception as e:
                print(f"[!] Warning: failed to parse {path}: {e}")
    print(f"[*] Using calibrated pilot dataset generator for {fallback_generator.__name__}")
    return fallback_generator()


def run_exposure_pipeline(
    base_dir: Optional[str] = None,
    output_dir: Optional[str] = None
) -> Dict[str, Any]:
    """
    Run complete exposure pipeline for both June 2024 and May 2016 flood scenarios.
    """
    if base_dir is None:
        # Default to repo root
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

    if output_dir is None:
        output_dir = os.path.join(base_dir, "data", "output")

    os.makedirs(output_dir, exist_ok=True)

    dist_geojson_dir = os.path.join(base_dir, "dist", "geojson")
    dist_data_dir = os.path.join(base_dir, "dist", "data")
    frontend_data_dir = os.path.join(base_dir, "frontend", "public", "data")
    frontend_dist_data_dir = os.path.join(base_dir, "frontend", "dist", "data")

    for d in (dist_geojson_dir, dist_data_dir, frontend_data_dir, frontend_dist_data_dir):
        os.makedirs(d, exist_ok=True)

    print("================================================================================")
    print("FLOODWATCH LANKA - PHYSICAL INFRASTRUCTURE EXPOSURE ENGINE (PHASE 1)")
    print("Metric Calculation Datum: Sri Lanka Datum 1999 (EPSG:5235 SLD99)")
    print("Output Geodetic Reference: WGS 84 (EPSG:4326)")
    print("================================================================================")

    # 1. Load or generate raw and processed inputs
    raw_dir = os.path.join(base_dir, "data", "raw")
    proc_dir = os.path.join(base_dir, "data", "processed")

    roads_data = _find_or_fallback(
        [
            os.path.join(raw_dir, "osm", "kelani_roads.geojson"),
            os.path.join(raw_dir, "osm_roads.geojson"),
            os.path.join(raw_dir, "pilot_roads.geojson"),
            os.path.join(raw_dir, "kelani_roads.geojson"),
            os.path.join(raw_dir, "roads.geojson")
        ],
        generate_pilot_roads
    )

    facs_data = _find_or_fallback(
        [
            os.path.join(raw_dir, "osm", "kelani_facilities.geojson"),
            os.path.join(raw_dir, "osm_facilities.geojson"),
            os.path.join(raw_dir, "pilot_facilities.geojson"),
            os.path.join(raw_dir, "kelani_facilities.geojson"),
            os.path.join(raw_dir, "facilities.geojson")
        ],
        generate_pilot_facilities
    )

    gnd_data = _find_or_fallback(
        [
            os.path.join(raw_dir, "gnd", "gnd_kelani_floodplain.geojson"),
            os.path.join(raw_dir, "gnd", "gnd_colombo_gampaha.geojson"),
            os.path.join(raw_dir, "gnd_boundaries.geojson"),
            os.path.join(raw_dir, "admin_gnd.geojson"),
            os.path.join(raw_dir, "pilot_gnd.geojson")
        ],
        generate_pilot_gnd_boundaries
    )

    # Inundation polygons
    flood_june24 = _find_or_fallback(
        [
            os.path.join(proc_dir, "kelani_june2024_flood_extent.geojson"),
            os.path.join(proc_dir, "flood_extent_june2024.geojson"),
            os.path.join(proc_dir, "flood_polygons_june2024.geojson"),
            os.path.join(proc_dir, "flood_polygons.geojson")
        ],
        lambda: generate_pilot_flood_polygons("june_2024")
    )

    flood_may16 = _find_or_fallback(
        [
            os.path.join(proc_dir, "kelani_may2016_flood_extent.geojson"),
            os.path.join(proc_dir, "flood_extent_may2016.geojson"),
            os.path.join(proc_dir, "flood_polygons_may2016.geojson")
        ],
        lambda: generate_pilot_flood_polygons("may_2016")
    )

    os.makedirs(proc_dir, exist_ok=True)
    with open(os.path.join(proc_dir, "flood_extent_june2024.geojson"), "w", encoding="utf-8") as f:
        json.dump(flood_june24, f, indent=2)
    with open(os.path.join(proc_dir, "flood_extent_may2016.geojson"), "w", encoding="utf-8") as f:
        json.dump(flood_may16, f, indent=2)

    # 2. Process June 2024 Flood Event
    print("\n[+] Processing Scenario 1: June 4, 2024 Southwest Monsoon Surge...")
    res_roads_j24 = compute_road_exposure(roads_data, flood_june24, output_dir=output_dir, event_label="june2024")
    res_facs_j24 = compute_facility_exposure(facs_data, flood_june24, output_dir=output_dir, event_label="june2024")
    res_gnd_j24 = aggregate_gnd_exposure(
        gnd_data,
        res_roads_j24["geojson"],
        res_facs_j24["geojson"],
        flood_polygons_input=flood_june24,
        output_dir=output_dir,
        event_label="june2024"
    )

    print(f"    - Submerged Roads: {res_roads_j24['summary']['total_severed_km']} km "
          f"({res_roads_j24['summary']['total_severed_segments']} segments, "
          f"{res_roads_j24['summary']['severed_bridges_count']} severed bridges)")
    print(f"    - Inundated Facilities: {res_facs_j24['summary']['total_inundated']} facilities "
          f"(Healthcare: {res_facs_j24['summary']['inundated_by_category']['healthcare']}, "
          f"Shelters: {res_facs_j24['summary']['inundated_by_category']['shelter_education']})")
    print(f"    - Impacted GNDs: {len(res_gnd_j24['zonal_gnd_summary'])} divisions")

    # 3. Process May 2016 Flood Event
    print("\n[+] Processing Scenario 2: May 2016 Historical 100-Year Crest...")
    res_roads_m16 = compute_road_exposure(roads_data, flood_may16, output_dir=output_dir, event_label="may2016")
    res_facs_m16 = compute_facility_exposure(facs_data, flood_may16, output_dir=output_dir, event_label="may2016")
    res_gnd_m16 = aggregate_gnd_exposure(
        gnd_data,
        res_roads_m16["geojson"],
        res_facs_m16["geojson"],
        flood_polygons_input=flood_may16,
        output_dir=output_dir,
        event_label="may2016"
    )

    print(f"    - Submerged Roads: {res_roads_m16['summary']['total_severed_km']} km "
          f"({res_roads_m16['summary']['total_severed_segments']} segments, "
          f"{res_roads_m16['summary']['severed_bridges_count']} severed bridges)")
    print(f"    - Inundated Facilities: {res_facs_m16['summary']['total_inundated']} facilities")

    # 4. Generate Master Zonal Summary JSON
    master_summary = generate_master_zonal_stats_summary(
        june_2024_roads_summary=res_roads_j24["summary"],
        june_2024_facs_summary=res_facs_j24["summary"],
        june_2024_gnd_data=res_gnd_j24,
        may_2016_roads_summary=res_roads_m16["summary"],
        may_2016_facs_summary=res_facs_m16["summary"],
        may_2016_gnd_data=res_gnd_m16,
        output_dir=output_dir
    )

    # 5. Distribute outputs across dist/ and frontend/public/data/
    print("\n[+] Syncing enriched layers to dist/ and frontend/public/data/...")
    files_to_sync = [
        ("severed_roads_june2024.geojson", dist_geojson_dir, "geojson"),
        ("severed_roads_may2016.geojson", dist_geojson_dir, "geojson"),
        ("inundated_facilities_june2024.geojson", dist_geojson_dir, "geojson"),
        ("inundated_facilities_may2016.geojson", dist_geojson_dir, "geojson"),
        ("gnd_exposure_june2024.geojson", dist_geojson_dir, "geojson"),
        ("gnd_exposure_may2016.geojson", dist_geojson_dir, "geojson"),
        ("zonal_stats_june2024.json", dist_data_dir, "data"),
        ("zonal_stats_may2016.json", dist_data_dir, "data"),
        ("zonal_stats_summary.json", dist_data_dir, "data")
    ]

    for fname, target_dir, cat in files_to_sync:
        src_path = os.path.join(output_dir, fname)
        if os.path.exists(src_path):
            # Copy to dist target
            shutil.copy2(src_path, os.path.join(target_dir, fname))
            # Copy to frontend public data
            shutil.copy2(src_path, os.path.join(frontend_data_dir, fname))
            # Copy to frontend dist data (production static bundle)
            shutil.copy2(src_path, os.path.join(frontend_dist_data_dir, fname))

    # Also copy flood extent polygons so frontend can render them directly
    for event_tag in ("june2024", "may2016"):
        src_flood = os.path.join(proc_dir, f"flood_extent_{event_tag}.geojson")
        if os.path.exists(src_flood):
            shutil.copy2(src_flood, os.path.join(dist_geojson_dir, f"flood_extent_{event_tag}.geojson"))
            shutil.copy2(src_flood, os.path.join(frontend_data_dir, f"flood_extent_{event_tag}.geojson"))
            shutil.copy2(src_flood, os.path.join(frontend_dist_data_dir, f"flood_extent_{event_tag}.geojson"))

    print("\n[+] Pipeline execution completed successfully!")
    print(f"[+] Output artifacts stored in:\n  - {output_dir}\n  - {dist_geojson_dir}\n  - {dist_data_dir}\n  - {frontend_data_dir}")

    return {
        "status": "success",
        "output_dir": output_dir,
        "master_summary": master_summary,
        "june_2024": {
            "roads": res_roads_j24["summary"],
            "facilities": res_facs_j24["summary"]
        },
        "may_2016": {
            "roads": res_roads_m16["summary"],
            "facilities": res_facs_m16["summary"]
        }
    }


if __name__ == "__main__":
    run_exposure_pipeline()
