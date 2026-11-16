"""
src/exposure - Physical Infrastructure Exposure Engine for FloodWatch Lanka.

Submodules:
- geo_transform: EPSG:5235 (SLD99) & EPSG:4326 geodetic transformations and pure-Python spatial geometry engine
- road_exposure: OpenStreetMap road overlay, transit severance detection & metric km calculations
- facility_exposure: Critical community facility (healthcare, schools/shelters, worship, emergency) intersection
- gnd_aggregator: Grama Niladhari Division (GND) & DSD exposure statistics aggregation
- pipeline: End-to-end exposure orchestration engine
"""

from .geo_transform import (
    wgs84_to_epsg5235,
    epsg5235_to_wgs84,
    polyline_length_m,
    wgs84_polyline_length_km,
    point_in_polygon,
    point_in_multipolygon,
    clip_linestring_by_polygon,
    clip_linestring_by_multipolygon,
    polygon_area_sqkm_epsg5235,
    BoundingBox
)

from .road_exposure import (
    compute_road_exposure,
    get_road_tier,
    is_bridge_feature,
    ROAD_TIER_MAP,
    TIER_NAMES
)

from .facility_exposure import (
    compute_facility_exposure,
    classify_facility,
    FACILITY_CATEGORY_MAP,
    CATEGORY_DISPLAY_NAMES
)

from .gnd_aggregator import (
    aggregate_gnd_exposure,
    generate_master_zonal_stats_summary
)

from .live_road_severance import (
    build_and_export_live_road_severance,
    evaluate_stage_road_severance,
    LIVE_STAGES_CONFIG
)

__all__ = [
    "wgs84_to_epsg5235",
    "epsg5235_to_wgs84",
    "polyline_length_m",
    "wgs84_polyline_length_km",
    "point_in_polygon",
    "point_in_multipolygon",
    "clip_linestring_by_polygon",
    "clip_linestring_by_multipolygon",
    "polygon_area_sqkm_epsg5235",
    "BoundingBox",
    "compute_road_exposure",
    "get_road_tier",
    "is_bridge_feature",
    "ROAD_TIER_MAP",
    "TIER_NAMES",
    "compute_facility_exposure",
    "classify_facility",
    "FACILITY_CATEGORY_MAP",
    "CATEGORY_DISPLAY_NAMES",
    "aggregate_gnd_exposure",
    "generate_master_zonal_stats_summary",
    "build_and_export_live_road_severance",
    "evaluate_stage_road_severance",
    "LIVE_STAGES_CONFIG"
]
