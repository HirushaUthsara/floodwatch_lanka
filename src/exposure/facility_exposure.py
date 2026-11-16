"""
facility_exposure.py
Critical Community Infrastructure Exposure & Inundation Analysis Module.

Performs point-in-polygon spatial intersection between critical community facilities:
- Healthcare: Hospitals, clinics, pharmacies, doctors (e.g. Colombo National Hospital, IDH Angoda)
- Shelter & Education: Schools, colleges, kindergartens (evacuation centres)
- Community Relief & Worship: Temples, churches, mosques (spontaneous relief havens)
- Emergency Lifelines: Police stations, fire stations, ambulance stations, electrical substations

Calculates inundation state, distance to flood perimeter in meters (EPSG:5235 metric projection),
and exports GeoJSON for the web interface.
"""

import os
import json
import math
from typing import Dict, List, Any, Optional, Union, Tuple
from collections import defaultdict

from .geo_transform import (
    wgs84_to_epsg5235,
    point_in_polygon,
    point_in_multipolygon,
    planar_distance_m,
    BoundingBox
)

# Tag normalization: raw OSM tags -> normalized category
# Categories strictly conform to: {"healthcare", "shelter_education", "community_worship", "emergency"}
FACILITY_CATEGORY_MAP = {
    # Healthcare
    "hospital": "healthcare",
    "clinic": "healthcare",
    "pharmacy": "healthcare",
    "doctors": "healthcare",
    "health_post": "healthcare",

    # Shelter & Education (Official Evacuation Camps)
    "school": "shelter_education",
    "college": "shelter_education",
    "kindergarten": "shelter_education",
    "university": "shelter_education",
    "community_centre": "shelter_education",

    # Community Relief & Worship (Safe Havens)
    "place_of_worship": "community_worship",
    "temple": "community_worship",
    "church": "community_worship",
    "mosque": "community_worship",

    # Emergency Lifelines & Utilities (Substations & First Responders)
    "fire_station": "emergency",
    "ambulance_station": "emergency",
    "police": "emergency",
    "substation": "emergency",
    "electrical_substation": "emergency",
    "power": "emergency",
    "transformer": "emergency"
}

CATEGORY_DISPLAY_NAMES = {
    "healthcare": "Healthcare Facilities (Hospitals & Clinics)",
    "shelter_education": "Evacuation Shelters & Schools",
    "community_worship": "Places of Worship & Community Havens",
    "emergency": "Emergency Services & Electrical Substations"
}


def _point_to_segment_dist(p: Tuple[float, float], a: Tuple[float, float], b: Tuple[float, float]) -> float:
    """Euclidean distance from point p to segment [a, b] in planar metric space."""
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    seg_len2 = dx * dx + dy * dy
    if seg_len2 < 1e-6:
        return math.hypot(p[0] - a[0], p[1] - a[1])
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / seg_len2))
    proj_x = a[0] + t * dx
    proj_y = a[1] + t * dy
    return math.hypot(p[0] - proj_x, p[1] - proj_y)


def classify_facility(properties: Dict[str, Any]) -> Optional[str]:
    """Map OSM properties to one of the 4 validated civic categories."""
    # Check amenity tag
    amenity = properties.get("amenity", "").lower()
    if amenity in FACILITY_CATEGORY_MAP:
        return FACILITY_CATEGORY_MAP[amenity]

    # Check emergency tag
    emergency = properties.get("emergency", "").lower()
    if emergency in FACILITY_CATEGORY_MAP:
        return FACILITY_CATEGORY_MAP[emergency]

    # Check power tag
    power = properties.get("power", "").lower()
    if power in FACILITY_CATEGORY_MAP:
        return FACILITY_CATEGORY_MAP[power]
    if power in ("substation", "transformer", "plant", "generator"):
        return "emergency"

    # Check place of worship
    if properties.get("religion") or properties.get("denomination"):
        return "community_worship"

    # Check facility / building / type fallback
    for key in ("facility_type", "type", "category"):
        val = properties.get(key, "").lower()
        if val in FACILITY_CATEGORY_MAP:
            return FACILITY_CATEGORY_MAP[val]

    return None


def _extract_facility_points(facilities_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Extract Point geometries and attributes from GeoJSON."""
    features = facilities_data.get("features", []) if facilities_data.get("type") == "FeatureCollection" else [facilities_data]
    points = []

    for feat in features:
        props = feat.get("properties", {})
        geom = feat.get("geometry", feat)
        gtype = geom.get("type", "")
        coords = geom.get("coordinates", [])

        if gtype == "Point" and len(coords) >= 2:
            points.append({
                "lon": float(coords[0]),
                "lat": float(coords[1]),
                "properties": props
            })
        elif gtype in ("Polygon", "MultiPolygon"):
            # If facility is mapped as a polygon building footprint, compute centroid
            if gtype == "Polygon" and coords and coords[0]:
                xs = [pt[0] for pt in coords[0]]
                ys = [pt[1] for pt in coords[0]]
                points.append({
                    "lon": sum(xs) / len(xs),
                    "lat": sum(ys) / len(ys),
                    "properties": props
                })
    return points


def _extract_flood_polygons(flood_data: Dict[str, Any]) -> List[List[List[Tuple[float, float]]]]:
    """Extract polygon coordinates from GeoJSON FeatureCollection."""
    polygons = []
    features = flood_data.get("features", []) if flood_data.get("type") == "FeatureCollection" else [flood_data]

    for feat in features:
        geom = feat.get("geometry", feat)
        gtype = geom.get("type", "")
        coords = geom.get("coordinates", [])

        if gtype == "Polygon":
            rings = [[(pt[0], pt[1]) for pt in ring] for ring in coords]
            if rings:
                polygons.append(rings)
        elif gtype == "MultiPolygon":
            for poly in coords:
                rings = [[(pt[0], pt[1]) for pt in ring] for ring in poly]
                if rings:
                    polygons.append(rings)
    return polygons


def compute_facility_exposure(
    facilities_input: Union[str, Dict[str, Any]],
    flood_input: Union[str, Dict[str, Any]],
    output_dir: Optional[str] = None,
    event_label: str = "june_2024",
    buffer_distance_m: float = 150.0
) -> Dict[str, Any]:
    """
    Intersect critical community facilities with SAR flood extent polygons.
    Filters to inundated facilities and calculates distances to flood water.

    Parameters:
    -----------
    facilities_input: GeoJSON file path or parsed GeoJSON dictionary
    flood_input: GeoJSON file path or parsed GeoJSON dictionary
    output_dir: Directory where inundated_facilities_{event_label}.geojson will be saved
    event_label: Identifier for flood event (e.g. 'june_2024', 'may_2016')
    buffer_distance_m: Distance threshold in meters to flag threatened facilities

    Returns:
    --------
    Dict containing:
      - 'geojson': FeatureCollection of inundated (and threatened) critical facilities
      - 'summary': High-level statistics by category
      - 'inundated_list': List of inundated facility records
      - 'output_path': Path to written GeoJSON file
    """
    # 1. Load inputs
    if isinstance(facilities_input, str):
        with open(facilities_input, "r", encoding="utf-8") as f:
            facs_data = json.load(f)
    else:
        facs_data = facilities_input

    if isinstance(flood_input, str):
        with open(flood_input, "r", encoding="utf-8") as f:
            flood_data = json.load(f)
    else:
        flood_data = flood_input

    facility_points = _extract_facility_points(facs_data)
    flood_polys = _extract_flood_polygons(flood_data)

    # Pre-index flood polygons
    poly_boxes = [(poly, BoundingBox.from_coords(poly[0])) for poly in flood_polys if poly and poly[0]]

    inundated_features = []
    category_counts = defaultdict(int)
    threatened_counts = defaultdict(int)
    inundated_list = []

    fac_idx = 0
    for fac in facility_points:
        lon, lat = fac["lon"], fac["lat"]
        props = fac["properties"]
        cat = classify_facility(props)

        if not cat:
            continue

        # Point in flood polygon test
        is_inundated = False
        min_dist_m = 999999.0
        pt_metric = wgs84_to_epsg5235(lon, lat)

        for poly, bbox in poly_boxes:
            # Check bounding box first
            if bbox.contains_point(lon, lat):
                if point_in_polygon(lon, lat, poly):
                    is_inundated = True
                    min_dist_m = 0.0
                    break

            # If not inside, calculate exact distance to exterior ring line segments
            if not is_inundated:
                exterior = poly[0]
                n_pts = len(exterior)
                step = max(1, n_pts // 50)
                for i in range(0, n_pts - 1, step):
                    i_next = min(i + step, n_pts - 1)
                    v1_m = wgs84_to_epsg5235(exterior[i][0], exterior[i][1])
                    v2_m = wgs84_to_epsg5235(exterior[i_next][0], exterior[i_next][1])
                    d = _point_to_segment_dist(pt_metric, v1_m, v2_m)
                    if d < min_dist_m:
                        min_dist_m = d

        is_threatened = (not is_inundated) and (min_dist_m <= buffer_distance_m)

        name = props.get("name") or props.get("name:en") or f"Unnamed {cat.replace('_', ' ').title()}"
        sub_type = props.get("amenity") or props.get("power") or props.get("emergency") or cat
        osm_id = props.get("osm_id") or props.get("id") or f"fac_{fac_idx}"

        if is_inundated:
            category_counts[cat] += 1
            status = "inundated"
        elif is_threatened:
            threatened_counts[cat] += 1
            status = "threatened"
        else:
            status = "safe"

        feat = {
            "type": "Feature",
            "id": f"fac_{event_label}_{fac_idx}",
            "geometry": {
                "type": "Point",
                "coordinates": [round(lon, 6), round(lat, 6)]
            },
            "properties": {
                "osm_id": osm_id,
                "name": name,
                "name_en": props.get("name:en", name),
                "name_si": props.get("name:si", ""),
                "name_ta": props.get("name:ta", ""),
                "category": cat,
                "facility_type": sub_type,
                "status": status,
                "inundated": is_inundated,
                "distance_to_flood_m": round(min_dist_m, 1) if not is_inundated else 0.0,
                "flood_event": event_label,
                "address": props.get("addr:street") or props.get("addr:city", "")
            }
        }
        inundated_features.append(feat)

        if is_inundated:
            inundated_list.append({
                "name": name,
                "category": cat,
                "facility_type": sub_type,
                "coordinates": [round(lon, 6), round(lat, 6)],
                "osm_id": osm_id
            })

        fac_idx += 1

    total_inundated = sum(category_counts.values())
    total_threatened = sum(threatened_counts.values())

    geojson_collection = {
        "type": "FeatureCollection",
        "crs": {
            "type": "name",
            "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}
        },
        "features": inundated_features
    }

    summary = {
        "event_label": event_label,
        "total_impacted_facilities": len(inundated_features),
        "total_inundated": total_inundated,
        "inundated_count": total_inundated,
        "total_threatened_within_buffer": total_threatened,
        "inundated_by_category": {
            "healthcare": category_counts["healthcare"],
            "shelter_education": category_counts["shelter_education"],
            "community_worship": category_counts["community_worship"],
            "emergency": category_counts["emergency"]
        },
        "calculation_crs": "EPSG:5235 (SLD99)",
        "output_crs": "EPSG:4326 (WGS84)"
    }

    output_path = None
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"inundated_facilities_{event_label}.geojson")
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(geojson_collection, f, indent=2, ensure_ascii=False)

    return {
        "geojson": geojson_collection,
        "summary": summary,
        "inundated_list": inundated_list,
        "output_path": output_path
    }
