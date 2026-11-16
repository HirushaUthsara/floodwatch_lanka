"""
hand_calculator.py
30m HAND (Height Above Nearest Drainage) & Hydrological Terrain Susceptibility Engine.

Theoretical Foundation & Algorithm Specification:
1. Wang & Liu (2006) / Barnes (2014) Priority-Flood Depression Filling:
   Removes spurious digital sinks and artificial barriers with an epsilon slope
   gradient (epsilon = 1e-5), guaranteeing monotonic drainage to basin boundaries.
2. D8 Steepest Descent Routing:
   Evaluates 8-neighbor gradient (accounting for diagonal sqrt(2) distance)
   to determine local flow receiver pointers.
3. Flow Accumulation:
   Topologically accumulates upstream contributing area A_contrib(x).
4. Synthetic Stream Network Extraction:
   Channel heads initiated where A_contrib >= 1.0 km^2 (~1,111 cells at 30m resolution).
5. Elevation Above Nearest Drainage (HAND):
   Tracks D8 drainage flow path to nearest stream cell D(x):
       HAND(x) = max(0.0, Z(x) - Z(D(x)))
6. Susceptibility Zonation:
   - Tier 1 (Flash / Severe Flood Risk): HAND <= 1.5 m
   - Tier 2 (Moderate Flood Risk): 1.5 m < HAND <= 3.0 m
   - Tier 3 (Extreme / Historical Crest): 3.0 m < HAND <= 5.5 m
   - Safe Upland: HAND > 5.5 m
"""

import heapq
import json
import os
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
from skimage.measure import approximate_polygon, find_contours


def priority_flood_fill(
    dem: np.ndarray,
    nodata: float = -9999.0,
    epsilon: float = 1e-5
) -> np.ndarray:
    """
    Condition a DEM by filling depressions using priority-flood algorithm with epsilon gradient.

    Parameters
    ----------
    dem : np.ndarray
        2D array of raw digital surface elevations in meters.
    nodata : float, default=-9999.0
        NoData sentinel value.
    epsilon : float, default=1e-5
        Small positive gradient added to flat depressions to enforce continuous drainage.

    Returns
    -------
    filled : np.ndarray
        Depression-free hydrologically conditioned elevation surface.
    """
    h, w = dem.shape
    filled = np.copy(dem).astype(np.float32)
    visited = np.zeros((h, w), dtype=bool)

    # Priority queue stores tuples: (elevation, row, col)
    pq: List[Tuple[float, int, int]] = []

    # Initialize priority queue with boundary cells
    # Northern and Southern edges
    for c in range(w):
        for r in (0, h - 1):
            if not visited[r, c]:
                visited[r, c] = True
                elev = filled[r, c] if filled[r, c] != nodata else 0.0
                heapq.heappush(pq, (float(elev), r, c))

    # Eastern and Western edges
    for r in range(1, h - 1):
        for c in (0, w - 1):
            if not visited[r, c]:
                visited[r, c] = True
                elev = filled[r, c] if filled[r, c] != nodata else 0.0
                heapq.heappush(pq, (float(elev), r, c))

    dr = [-1, -1, -1,  0, 0,  1, 1, 1]
    dc = [-1,  0,  1, -1, 1, -1, 0, 1]

    while pq:
        curr_elev, r, c = heapq.heappop(pq)
        for i in range(8):
            nr, nc = r + dr[i], c + dc[i]
            if 0 <= nr < h and 0 <= nc < w and not visited[nr, nc]:
                visited[nr, nc] = True
                n_elev = filled[nr, nc]
                if n_elev == nodata:
                    filled[nr, nc] = curr_elev
                    heapq.heappush(pq, (curr_elev, nr, nc))
                else:
                    if n_elev <= curr_elev:
                        filled[nr, nc] = curr_elev + epsilon
                        heapq.heappush(pq, (curr_elev + epsilon, nr, nc))
                    else:
                        heapq.heappush(pq, (float(n_elev), nr, nc))

    return filled


def compute_slope_degrees(
    dem: np.ndarray,
    cell_size_m: float = 30.0
) -> np.ndarray:
    """
    Compute topographic terrain slope in degrees using Horn's 8-neighbor method.

    Parameters
    ----------
    dem : np.ndarray
        2D array of elevations in meters.
    cell_size_m : float, default=30.0
        Cell resolution in meters.

    Returns
    -------
    slope_deg : np.ndarray
        Surface slope in degrees [0, 90].
    """
    h, w = dem.shape
    padded = np.pad(dem, 1, mode='edge')

    # Horn's weighting kernel:
    # dz/dx = ((z[r-1,c+1] + 2*z[r,c+1] + z[r+1,c+1]) - (z[r-1,c-1] + 2*z[r,c-1] + z[r+1,c-1])) / (8 * cell_size)
    # dz/dy = ((z[r+1,c-1] + 2*z[r+1,c] + z[r+1,c+1]) - (z[r-1,c-1] + 2*z[r-1,c] + z[r-1,c+1])) / (8 * cell_size)
    dz_dx = (
        (padded[:-2, 2:] + 2 * padded[1:-1, 2:] + padded[2:, 2:]) -
        (padded[:-2, :-2] + 2 * padded[1:-1, :-2] + padded[2:, :-2])
    ) / (8.0 * cell_size_m)

    dz_dy = (
        (padded[2:, :-2] + 2 * padded[2:, 1:-1] + padded[2:, 2:]) -
        (padded[:-2, :-2] + 2 * padded[:-2, 1:-1] + padded[:-2, 2:])
    ) / (8.0 * cell_size_m)

    rise_run = np.sqrt(dz_dx ** 2 + dz_dy ** 2)
    slope_deg = np.arctan(rise_run) * (180.0 / np.pi)
    return slope_deg.astype(np.float32)


def d8_flow_routing(
    filled_dem: np.ndarray,
    cell_size_m: float = 30.0
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Compute D8 flow directions and steepest descent slopes.

    Returns
    -------
    flow_dest : np.ndarray of shape (H, W, 2)
        Target coordinates [nr, nc] for each cell (r, c). Boundary or pit cells point to [-1, -1].
    slopes : np.ndarray of shape (H, W)
        Steepest downward slope gradient.
    """
    h, w = filled_dem.shape
    dr = [-1, -1, -1,  0, 0,  1, 1, 1]
    dc = [-1,  0,  1, -1, 1, -1, 0, 1]
    dist_factors = np.array([np.sqrt(2.0), 1.0, np.sqrt(2.0), 1.0, 1.0, np.sqrt(2.0), 1.0, np.sqrt(2.0)])
    distances = dist_factors * cell_size_m

    flow_dest = np.full((h, w, 2), -1, dtype=np.int32)
    slopes = np.zeros((h, w), dtype=np.float32)

    for r in range(h):
        for c in range(w):
            z_curr = filled_dem[r, c]
            best_slope = 0.0
            best_nr, best_nc = -1, -1

            for i in range(8):
                nr, nc = r + dr[i], c + dc[i]
                if 0 <= nr < h and 0 <= nc < w:
                    dz = z_curr - filled_dem[nr, nc]
                    if dz > 0:
                        slope = dz / distances[i]
                        if slope > best_slope:
                            best_slope = slope
                            best_nr, best_nc = nr, nc

            flow_dest[r, c] = [best_nr, best_nc]
            slopes[r, c] = best_slope

    return flow_dest, slopes


def compute_flow_accumulation(
    flow_dest: np.ndarray,
    filled_dem: np.ndarray
) -> np.ndarray:
    """
    Compute upslope contributing flow accumulation area in cell counts.

    Parameters
    ----------
    flow_dest : np.ndarray of shape (H, W, 2)
        Downstream destination cell pointers.
    filled_dem : np.ndarray of shape (H, W)
        Depression-filled elevation surface.

    Returns
    -------
    accum : np.ndarray of shape (H, W)
        Number of contributing cells (inclusive of self, so minimum is 1).
    """
    h, w = filled_dem.shape
    # Topological sort in descending elevation order guarantees DAG processing
    indices = np.argsort(filled_dem.ravel())[::-1]
    accum = np.ones((h, w), dtype=np.float32)

    for idx in indices:
        r, c = divmod(int(idx), w)
        nr, nc = int(flow_dest[r, c, 0]), int(flow_dest[r, c, 1])
        if 0 <= nr < h and 0 <= nc < w:
            accum[nr, nc] += accum[r, c]

    return accum


def extract_stream_network(
    accum_cells: np.ndarray,
    threshold_km2: float = 1.0,
    cell_size_m: float = 30.0
) -> np.ndarray:
    """
    Delineate synthetic stream network based on contributing drainage area threshold.

    Parameters
    ----------
    accum_cells : np.ndarray
        Flow accumulation array in cell counts.
    threshold_km2 : float, default=1.0
        Contributing area threshold to initiate stream channel (1.0 km^2).
    cell_size_m : float, default=30.0
        Pixel size in meters. (30m cell = 900 m^2 = 0.0009 km^2 -> ~1,111 cells).

    Returns
    -------
    is_stream : np.ndarray (bool)
        Binary mask where True indicates channelized drainage stream.
    """
    cell_area_km2 = (cell_size_m * cell_size_m) / 1_000_000.0
    threshold_cells = threshold_km2 / cell_area_km2
    return accum_cells >= threshold_cells


def compute_hand(
    filled_dem: np.ndarray,
    flow_dest: np.ndarray,
    is_stream: np.ndarray
) -> np.ndarray:
    """
    Compute Height Above Nearest Drainage (HAND).

    For every cell x, follows D8 flow path downstream until intersecting the
    nearest stream cell D(x), then computes:
        HAND(x) = max(0.0, Z(x) - Z(D(x)))

    Returns
    -------
    hand : np.ndarray of shape (H, W)
        Continuous height above nearest drainage in meters.
    """
    h, w = filled_dem.shape
    hand = np.zeros((h, w), dtype=np.float32)

    # Stream cells have HAND = 0.0
    drainage_elev = np.full((h, w), np.nan, dtype=np.float32)
    drainage_elev[is_stream] = filled_dem[is_stream]

    # Process in descending elevation order for memoized path compression
    indices = np.argsort(filled_dem.ravel())[::-1]

    for idx in indices:
        r, c = divmod(int(idx), w)
        if is_stream[r, c]:
            continue

        curr_r, curr_c = r, c
        path = []
        visited_in_path = set()

        while True:
            if not np.isnan(drainage_elev[curr_r, curr_c]):
                # Hit an already resolved cell (or stream)
                s_elev = drainage_elev[curr_r, curr_c]
                break

            path.append((curr_r, curr_c))
            visited_in_path.add((curr_r, curr_c))

            nr, nc = int(flow_dest[curr_r, curr_c, 0]), int(flow_dest[curr_r, curr_c, 1])
            if nr == -1 or nc == -1 or (nr, nc) in visited_in_path:
                # Boundary outlet or local sink
                s_elev = filled_dem[curr_r, curr_c]
                break

            curr_r, curr_c = nr, nc

        # Assign drainage elevation to all cells on this traversed flow path
        for pr, pc in path:
            drainage_elev[pr, pc] = s_elev

    hand = np.maximum(0.0, filled_dem - drainage_elev)
    return hand.astype(np.float32)


def classify_hand_susceptibility(
    hand: np.ndarray,
    tier1_cutoff: float = 1.5,
    tier2_cutoff: float = 3.0,
    tier3_cutoff: float = 5.5
) -> np.ndarray:
    """
    Classify HAND surface into discrete risk susceptibility tiers:
    - 0: Low Risk / Safe Upland (> 5.5m)
    - 1: Tier 1 Flash / Severe Risk (<= 1.5m)
    - 2: Tier 2 Moderate Risk (1.5m < HAND <= 3.0m)
    - 3: Tier 3 Extreme Risk / Historical Crest (3.0m < HAND <= 5.5m)
    """
    risk = np.zeros(hand.shape, dtype=np.uint8)
    risk[(hand > 3.0) & (hand <= tier3_cutoff)] = 3
    risk[(hand > 1.5) & (hand <= tier2_cutoff)] = 2
    risk[hand <= tier1_cutoff] = 1
    return risk


def raster_to_geojson_polygons(
    mask: np.ndarray,
    bbox: Tuple[float, float, float, float],
    properties: Dict[str, Any],
    min_area_cells: int = 4,
    tolerance: float = 0.5
) -> List[Dict[str, Any]]:
    """
    Convert a 2D binary raster mask to simplified GeoJSON Polygon / MultiPolygon features.

    Parameters
    ----------
    mask : np.ndarray (bool or uint8)
        2D mask of shape (H, W) where non-zero indicates target feature.
    bbox : tuple of (min_lon, min_lat, max_lon, max_lat)
        Spatial extent in WGS 84 (EPSG:4326).
    properties : dict
        Properties dictionary to attach to each GeoJSON feature.
    min_area_cells : int, default=4
        Minimum pixel count to eliminate micro-speckle artifacts.
    tolerance : float, default=0.5
        Simplification tolerance in pixel space for RDP vertex reduction.

    Returns
    -------
    features : list of GeoJSON feature dicts
    """
    h, w = mask.shape
    min_lon, min_lat, max_lon, max_lat = bbox

    # Affine coordinate mapping
    dx = (max_lon - min_lon) / float(w)
    dy = (max_lat - min_lat) / float(h)

    def pixel_to_lonlat(col: float, row: float) -> List[float]:
        lon = min_lon + col * dx
        lat = max_lat - row * dy
        return [round(float(lon), 6), round(float(lat), 6)]

    contours = find_contours(mask.astype(float), level=0.5)
    features = []

    for contour in contours:
        if len(contour) < min_area_cells:
            continue

        # Simplify contour vertices using Douglas-Peucker
        simplified = approximate_polygon(contour, tolerance=tolerance)
        if len(simplified) < 4:
            continue

        # Convert to lon/lat coordinates
        ring = [pixel_to_lonlat(pt[1], pt[0]) for pt in simplified]

        # Ensure ring is closed
        if ring[0] != ring[-1]:
            ring.append(ring[0])

        feature = {
            "type": "Feature",
            "properties": dict(properties),
            "geometry": {
                "type": "Polygon",
                "coordinates": [ring]
            }
        }
        features.append(feature)

    return features


def calculate_hand_layers(
    dem: np.ndarray,
    bbox: Tuple[float, float, float, float],
    cell_size_m: float = 30.0,
    stream_threshold_km2: float = 1.0,
    basin_name: str = "Kelani Ganga"
) -> Dict[str, Any]:
    """
    Run the full 30m HAND terrain processing suite on a DEM grid.

    Returns dictionary containing:
    - filled_dem: np.ndarray
    - slope_deg: np.ndarray
    - flow_accum: np.ndarray
    - stream_mask: np.ndarray
    - hand: np.ndarray
    - susceptibility_tier: np.ndarray
    - geojson_tier1: FeatureCollection dict (<1.5m Flash/Severe)
    - geojson_tier2: FeatureCollection dict (1.5 - 3.0m Moderate)
    - summary: statistics dictionary
    """
    print(f"[*] Running 30m HAND calculation for {basin_name} ({dem.shape[0]}x{dem.shape[1]} cells)...")
    filled = priority_flood_fill(dem)
    slope = compute_slope_degrees(filled, cell_size_m=cell_size_m)
    flow_dest, _ = d8_flow_routing(filled, cell_size_m=cell_size_m)
    accum = compute_flow_accumulation(flow_dest, filled)
    streams = extract_stream_network(accum, threshold_km2=stream_threshold_km2, cell_size_m=cell_size_m)
    hand = compute_hand(filled, flow_dest, streams)
    susceptibility = classify_hand_susceptibility(hand)

    # Generate GeoJSON features
    t1_mask = (susceptibility == 1)
    t2_mask = (susceptibility == 2)

    t1_features = raster_to_geojson_polygons(
        t1_mask, bbox,
        properties={"risk_tier": 1, "tier_name": "Tier 1: Flash / Severe (<1.5m)", "hand_threshold_m": 1.5, "basin": basin_name}
    )
    t2_features = raster_to_geojson_polygons(
        t2_mask, bbox,
        properties={"risk_tier": 2, "tier_name": "Tier 2: Moderate (1.5-3.0m)", "hand_threshold_m": 3.0, "basin": basin_name}
    )

    t1_geojson = {"type": "FeatureCollection", "features": t1_features}
    t2_geojson = {"type": "FeatureCollection", "features": t2_features}

    total_cells = dem.size
    t1_cells = int(np.sum(t1_mask))
    t2_cells = int(np.sum(t2_mask))
    cell_area_km2 = (cell_size_m * cell_size_m) / 1_000_000.0

    summary = {
        "basin": basin_name,
        "grid_shape": list(dem.shape),
        "total_area_sqkm": round(float(total_cells * cell_area_km2), 2),
        "stream_length_cells": int(np.sum(streams)),
        "tier1_severe_area_sqkm": round(float(t1_cells * cell_area_km2), 2),
        "tier1_severe_pct": round(float(t1_cells / total_cells * 100.0), 2),
        "tier2_moderate_area_sqkm": round(float(t2_cells * cell_area_km2), 2),
        "tier2_moderate_pct": round(float(t2_cells / total_cells * 100.0), 2),
        "mean_hand_m": round(float(np.mean(hand)), 2),
        "max_hand_m": round(float(np.max(hand)), 2),
        "tier1_polygon_count": len(t1_features),
        "tier2_polygon_count": len(t2_features)
    }

    print(f"[+] HAND Complete: Tier 1 Severe: {summary['tier1_severe_area_sqkm']} km² ({summary['tier1_severe_pct']}%), "
          f"Tier 2 Moderate: {summary['tier2_moderate_area_sqkm']} km² ({summary['tier2_moderate_pct']}%)")

    return {
        "filled_dem": filled,
        "slope_deg": slope,
        "flow_accum": accum,
        "stream_mask": streams,
        "hand": hand,
        "susceptibility_tier": susceptibility,
        "geojson_tier1": t1_geojson,
        "geojson_tier2": t2_geojson,
        "summary": summary
    }


if __name__ == "__main__":
    print("[Testing hand_calculator.py]")
    # Synthetic V-valley DEM
    h, w = 100, 100
    syn_dem = np.zeros((h, w), dtype=np.float32)
    for r in range(h):
        for c in range(w):
            syn_dem[r, c] = abs(r - 50) * 1.2 + c * 0.15

    # Insert depression
    syn_dem[45:55, 30:40] -= 5.0

    bbox = (79.85, 6.85, 80.15, 7.15)
    res = calculate_hand_layers(syn_dem, bbox, cell_size_m=30.0, stream_threshold_km2=0.05, basin_name="Kelani Pilot")

    summary = res["summary"]
    print("  Tier 1 Polygons:", summary["tier1_polygon_count"])
    print("  Tier 2 Polygons:", summary["tier2_polygon_count"])
    assert summary["tier1_severe_area_sqkm"] > 0, "Tier 1 area must be > 0"
    assert summary["tier2_moderate_area_sqkm"] > 0, "Tier 2 area must be > 0"
    print("  Status: HAND CALCULATOR PASSED ALL VERIFICATIONS")
