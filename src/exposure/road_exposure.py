"""
road_exposure.py
Physical Infrastructure Exposure Engine - Road Network & Transit Severance Module.

Computes geometric overlay between OpenStreetMap road networks and SAR flood polygons:
- Projects geometries to Sri Lanka Datum 1999 (EPSG:5235 SLD99) for millimeter-grade metric lengths
- Outputs valid WGS84 (EPSG:4326) GeoJSON for MapLibre WebGL client rendering
- Classifies roads into Tiers 1-4 (Strategic Arteries, Regional Connectors, Local Access, Bridges)
- Quantifies exact submerged lengths (km and meters) per named highway (e.g., A1 Kandy Rd, B214, Low Level Rd)
- Detects severed transit corridors and cut bridge chokepoints
"""

import os
import json
import math
from typing import Dict, List, Any, Optional, Union, Tuple
from collections import defaultdict

from .geo_transform import (
    wgs84_to_epsg5235,
    polyline_length_m,
    wgs84_polyline_length_km,
    clip_linestring_by_polygon,
    clip_linestring_by_multipolygon,
    BoundingBox
)

# Tag normalization dictionaries: raw OSM tags -> normalized platform schema
ROAD_TIER_MAP = {
    # Tier 1: Strategic Evacuation Arteries (Expressways, Trunks, National Primary Highways)
    "motorway": 1, "motorway_link": 1,
    "trunk": 1, "trunk_link": 1,
    "primary": 1, "primary_link": 1,
    # Tier 2: Regional Connectors (B-grade Secondary & Tertiary links)
    "secondary": 2, "secondary_link": 2,
    "tertiary": 2, "tertiary_link": 2,
    # Tier 3: Local Community Access
    "unclassified": 3, "residential": 3, "living_street": 3, "service": 3
}

TIER_NAMES = {
    1: "Tier 1: Strategic Evacuation Arteries",
    2: "Tier 2: Regional Connectors",
    3: "Tier 3: Local Community Access"
}


def get_road_tier(properties: Dict[str, Any]) -> Optional[int]:
    """Determine road tier (1, 2, 3) from OSM highway tag."""
    hwy = properties.get("highway", "").lower()
    return ROAD_TIER_MAP.get(hwy)


def is_bridge_feature(properties: Dict[str, Any]) -> bool:
    """Detect if road feature is a bridge chokepoint."""
    b = properties.get("bridge")
    if b is True or b == 1:
        return True
    if isinstance(b, str) and b.lower() in ("yes", "true", "viaduct", "aqueduct", "suspension"):
        return True
    return False


def _extract_flood_polygons(flood_data: Dict[str, Any]) -> List[List[List[Tuple[float, float]]]]:
    """
    Extract list of polygons (each polygon is a list of rings: [exterior, hole1, ...])
    from GeoJSON FeatureCollection or Geometry dict.
    Coordinates are in (lon, lat) WGS84.
    """
    polygons = []
    features = flood_data.get("features", []) if flood_data.get("type") == "FeatureCollection" else [flood_data]

    for feat in features:
        geom = feat.get("geometry", feat)
        gtype = geom.get("type", "")
        coords = geom.get("coordinates", [])

        if gtype == "Polygon":
            # coords is list of rings: [[[lon, lat], ...], ...]
            rings = []
            for ring in coords:
                rings.append([(pt[0], pt[1]) for pt in ring])
            if rings:
                polygons.append(rings)
        elif gtype == "MultiPolygon":
            # coords is list of polygons: [[[[lon, lat], ...], ...], ...]
            for poly in coords:
                rings = []
                for ring in poly:
                    rings.append([(pt[0], pt[1]) for pt in ring])
                if rings:
                    polygons.append(rings)
    return polygons


def _extract_road_lines(roads_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Extract line features from roads GeoJSON.
    Returns list of dicts: {'coords': [(lon, lat), ...], 'properties': dict}
    """
    features = roads_data.get("features", []) if roads_data.get("type") == "FeatureCollection" else [roads_data]
    road_items = []

    for feat in features:
        props = feat.get("properties", {})
        geom = feat.get("geometry", feat)
        gtype = geom.get("type", "")
        coords = geom.get("coordinates", [])

        if gtype == "LineString":
            line = [(pt[0], pt[1]) for pt in coords]
            if len(line) >= 2:
                road_items.append({"coords": line, "properties": props})
        elif gtype == "MultiLineString":
            for line_coords in coords:
                line = [(pt[0], pt[1]) for pt in line_coords]
                if len(line) >= 2:
                    road_items.append({"coords": line, "properties": props})
    return road_items


def compute_road_exposure(
    roads_input: Union[str, Dict[str, Any]],
    flood_input: Union[str, Dict[str, Any]],
    output_dir: Optional[str] = None,
    event_label: str = "june_2024",
    min_segment_length_m: float = 5.0
) -> Dict[str, Any]:
    """
    Intersect road network with flood polygons, computing exact metric lengths
    projected in EPSG:5235 SLD99 while retaining WGS84 GeoJSON geometry.

    Parameters:
    -----------
    roads_input: GeoJSON file path or parsed GeoJSON dictionary
    flood_input: GeoJSON file path or parsed GeoJSON dictionary
    output_dir: Directory where severed_roads_{event_label}.geojson will be saved
    event_label: Identifier for the flood scenario (e.g. 'june_2024', 'may_2016')
    min_segment_length_m: Minimum length to filter out boundary sliver artifacts (default 5.0m)

    Returns:
    --------
    Dict containing:
      - 'geojson': FeatureCollection of severed road segments
      - 'summary': High-level statistics (total_km, tier breakdown, bridge counts)
      - 'by_highway': Detailed table of severed lengths per named highway
      - 'output_path': Path to written GeoJSON file if output_dir provided
    """
    # 1. Load inputs
    if isinstance(roads_input, str):
        with open(roads_input, "r", encoding="utf-8") as f:
            roads_data = json.load(f)
    else:
        roads_data = roads_input

    if isinstance(flood_input, str):
        with open(flood_input, "r", encoding="utf-8") as f:
            flood_data = json.load(f)
    else:
        flood_data = flood_input

    road_lines = _extract_road_lines(roads_data)
    flood_polys = _extract_flood_polygons(flood_data)

    severed_features = []
    tier_totals_m = {1: 0.0, 2: 0.0, 3: 0.0}
    bridge_count = 0
    highway_stats = defaultdict(lambda: {"length_m": 0.0, "segments": 0, "tier": 3, "ref": "", "is_bridge": False})

    # Pre-index flood polygons by bounding box for high-speed spatial filtering
    poly_boxes = [(poly, BoundingBox.from_coords(poly[0])) for poly in flood_polys if poly and poly[0]]

    # 2. Geometric Intersection Pipeline
    seg_idx = 0
    for road in road_lines:
        coords = road["coords"]
        props = road["properties"]
        tier = get_road_tier(props)
        if tier is None:
            continue  # Skip non-target highway classes (e.g. footway, path, cycleway)

        is_bridge = is_bridge_feature(props)
        road_bbox = BoundingBox.from_coords(coords)

        # Check candidate flood polygons overlapping road bounding box
        candidate_polys = [p for p, bbox in poly_boxes if road_bbox.intersects(bbox)]
        if not candidate_polys:
            continue

        # Clip polyline against candidate polygons
        sub_lines = []
        for poly in candidate_polys:
            clipped = clip_linestring_by_polygon(coords, poly)
            sub_lines.extend(clipped)

        if not sub_lines:
            continue

        # Extract highway names / refs
        name = props.get("name") or props.get("ref") or "Unnamed Road"
        ref = props.get("ref") or ""
        osm_id = props.get("osm_id") or props.get("id") or f"road_{seg_idx}"

        for sub_coords in sub_lines:
            # Project to EPSG:5235 for exact metric length
            metric_coords = [wgs84_to_epsg5235(lon, lat) for lon, lat in sub_coords]
            len_m = round(polyline_length_m(metric_coords), 1)

            # Filter microscopic slivers (boundary intersection artifacts)
            if len_m < min_segment_length_m:
                continue

            len_km = round(len_m / 1000.0, 3)
            tier_totals_m[tier] += len_m
            if is_bridge:
                bridge_count += 1

            # Determine transit hazard severity
            if tier == 1 or is_bridge:
                hazard_level = "critical"
            elif tier == 2:
                hazard_level = "high"
            else:
                hazard_level = "moderate"

            # Aggregate by named highway
            hw_key = name if name != "Unnamed Road" else (ref or f"Unnamed Tier {tier} Road")
            hw_entry = highway_stats[hw_key]
            hw_entry["length_m"] += len_m
            hw_entry["segments"] += 1
            hw_entry["tier"] = min(hw_entry["tier"], tier)
            if ref and not hw_entry["ref"]:
                hw_entry["ref"] = ref
            if is_bridge:
                hw_entry["is_bridge"] = True

            seg_feature = {
                "type": "Feature",
                "id": f"sev_road_{event_label}_{seg_idx}",
                "geometry": {
                    "type": "LineString",
                    "coordinates": [[round(pt[0], 6), round(pt[1], 6)] for pt in sub_coords]
                },
                "properties": {
                    "osm_id": osm_id,
                    "name": name,
                    "name_en": props.get("name:en", name),
                    "name_si": props.get("name:si", ""),
                    "name_ta": props.get("name:ta", ""),
                    "ref": ref,
                    "highway": props.get("highway", ""),
                    "tier": tier,
                    "tier_name": TIER_NAMES.get(tier, f"Tier {tier}"),
                    "is_bridge": is_bridge,
                    "severed_length_m": len_m,
                    "severed_length_km": len_km,
                    "hazard_level": hazard_level,
                    "flood_event": event_label
                }
            }
            severed_features.append(seg_feature)
            seg_idx += 1

    total_severed_km = round(sum(tier_totals_m.values()) / 1000.0, 2)
    tier1_km = round(tier_totals_m[1] / 1000.0, 2)
    tier2_km = round(tier_totals_m[2] / 1000.0, 2)
    tier3_km = round(tier_totals_m[3] / 1000.0, 2)

    # Format highway breakdown list
    by_highway = []
    for hw_name, data in sorted(highway_stats.items(), key=lambda x: x[1]["length_m"], reverse=True):
        by_highway.append({
            "road_name": hw_name,
            "ref": data["ref"],
            "tier": data["tier"],
            "submerged_km": round(data["length_m"] / 1000.0, 2),
            "submerged_meters": round(data["length_m"], 1),
            "severed_segments": data["segments"],
            "bridge_affected": data["is_bridge"]
        })

    geojson_collection = {
        "type": "FeatureCollection",
        "crs": {
            "type": "name",
            "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}
        },
        "features": severed_features
    }

    summary = {
        "event_label": event_label,
        "calculation_crs": "EPSG:5235 (SLD99)",
        "output_crs": "EPSG:4326 (WGS84)",
        "total_severed_segments": len(severed_features),
        "total_severed_km": total_severed_km,
        "tier_breakdown": {
            "tier1_km": tier1_km,
            "tier2_km": tier2_km,
            "tier3_km": tier3_km
        },
        "tier1_primary_km": tier1_km,
        "tier2_secondary_km": tier2_km,
        "tier3_local_km": tier3_km,
        "severed_bridges_count": bridge_count,
        "named_highways_impacted_count": len(by_highway)
    }

    output_path = None
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"severed_roads_{event_label}.geojson")
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(geojson_collection, f, indent=2, ensure_ascii=False)

    return {
        "geojson": geojson_collection,
        "summary": summary,
        "by_highway": by_highway,
        "output_path": output_path
    }
