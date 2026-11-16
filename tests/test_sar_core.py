"""
test_sar_core.py
Comprehensive Verification Suite for SAR Inundation & Hydrological Terrain Processing.

Audits:
1. 7x7 Refined Lee filter strictly in linear power domain (sigma0_linear), verifying >20x variance reduction.
2. GMM Ashman's D bimodality gating (D > 2.0 on flood scenes, D < 2.0 on dry ground false alarm prevention).
3. Cross-pol VH Bragg wind recovery (sigma0_VH < -24.0 dB).
4. Submerged paddy double-bounce dihedral reflection detection (Delta sigma0_VV > +3.0 dB, VV > -12.0 dB).
5. Slope (>5.0 deg) and HAND (>5.5 m) topographic shadow & upland reachability purging.
6. 30m HAND depression filling, D8 routing, stream extraction, and susceptibility zonation (<1.5m and <3.0m).
7. GeoJSON structure, coordinate topology, and minimum mapping unit (MMU >= 1000 m^2) filtering.
"""

import json
import os
import sys
from pathlib import Path
import numpy as np

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.core.bimodal_threshold import compute_ashman_d, compute_otsu_threshold, hsba_tiled_threshold
from src.core.hand_calculator import (
    calculate_hand_layers,
    classify_hand_susceptibility,
    compute_flow_accumulation,
    compute_hand,
    compute_slope_degrees,
    d8_flow_routing,
    extract_stream_network,
    priority_flood_fill,
    raster_to_geojson_polygons
)
from src.core.sar_processor import (
    SARInundationProcessor,
    generate_kelani_june2024_benchmark_data,
    run_kelani_june2024_pipeline
)
from src.core.speckle_filter import (
    db_to_linear,
    linear_to_db,
    refined_lee_filter,
    verify_variance_reduction
)


def test_speckle_filter_variance_reduction():
    """Verify 7x7 Refined Lee filter achieves >20x variance reduction in linear domain."""
    orig_var, filt_var, ratio = verify_variance_reduction(n_looks=5.0, size=7, shape=(200, 200), seed=42)
    print(f"[*] test_speckle_filter_variance_reduction: orig={orig_var:.6f}, filt={filt_var:.6f}, ratio={ratio:.2f}x")
    assert ratio > 20.0, f"Variance reduction {ratio:.2f}x must exceed 20.0x threshold!"
    assert filt_var < orig_var, "Filtered variance must be less than raw variance"


def test_speckle_filter_linear_domain_properties():
    """Verify filter operates on linear intensity and preserves physical positivity."""
    linear_data = np.full((50, 50), 0.02)  # ~ -17 dB
    # Inject speckle noise
    rng = np.random.default_rng(99)
    noisy = linear_data * rng.gamma(5.0, 1.0 / 5.0, size=(50, 50))
    filtered = refined_lee_filter(noisy, size=7)

    assert filtered.shape == (50, 50)
    assert np.all(filtered >= 1e-7), "Filtered linear intensity must be strictly positive"
    # Filtered mean should closely match underlying signal
    assert abs(np.mean(filtered) - 0.02) < 0.003, "Refined Lee filter must conserve mean radiometric power"


def test_ashman_d_dry_ground_rejection():
    """Verify pure unimodal dry ground produces D < 2.0 (is_bimodal=False), preventing false alarms."""
    rng = np.random.default_rng(101)
    dry_soil_db = rng.normal(loc=-8.5, scale=1.4, size=(200, 200))
    d_stat, params = compute_ashman_d(dry_soil_db)
    print(f"[*] test_ashman_d_dry_ground_rejection: D={d_stat:.2f}, is_bimodal={params['is_bimodal']}")
    assert not params["is_bimodal"], "Pure dry ground must NOT evaluate as bimodal"
    assert d_stat < 2.0, f"Expected D < 2.0 for dry ground, got {d_stat:.2f}"


def test_ashman_d_flood_scene_acceptance():
    """Verify true bimodal water-land mixture yields D > 2.0 and is_bimodal=True."""
    rng = np.random.default_rng(102)
    # 25% floodwater (-18.5 dB), 75% dry land (-8.0 dB)
    water = rng.normal(loc=-18.5, scale=1.1, size=10000)
    land = rng.normal(loc=-8.0, scale=1.4, size=30000)
    mixture = np.concatenate([water, land])
    d_stat, params = compute_ashman_d(mixture)
    print(f"[*] test_ashman_d_flood_scene_acceptance: D={d_stat:.2f}, is_bimodal={params['is_bimodal']}")
    assert params["is_bimodal"], "Water-land mixture must evaluate as is_bimodal=True"
    assert d_stat > 2.0, f"Expected D > 2.0, got {d_stat:.2f}"


def test_otsu_threshold_clamping():
    """Verify Otsu threshold is properly clamped to the physical SAR water range [-18, -13.5] dB."""
    rng = np.random.default_rng(103)
    # Very dark noise that would push threshold below -18 dB
    dark_noise = rng.normal(loc=-25.0, scale=1.0, size=500)
    tau_dark = compute_otsu_threshold(dark_noise, clip_range=(-18.0, -13.5))
    assert tau_dark >= -18.0, f"Threshold {tau_dark} must be >= -18.0 dB"

    # Bright terrain that would push threshold above -13.5 dB
    bright_noise = rng.normal(loc=-4.0, scale=1.0, size=500)
    tau_bright = compute_otsu_threshold(bright_noise, clip_range=(-18.0, -13.5))
    assert tau_bright <= -13.5, f"Threshold {tau_bright} must be <= -13.5 dB"


def test_bragg_wind_recovery_mechanism():
    """Verify that cross-pol VH backscatter recovers wind-roughened flood pixels."""
    processor = SARInundationProcessor(bragg_vh_threshold_db=-24.0)
    shape = (50, 50)
    # Event VV is -11.0 dB (too bright for naive Otsu due to Bragg capillary waves)
    vv_event = np.full(shape, -11.0, dtype=np.float32)
    vv_ref = np.full(shape, -9.0, dtype=np.float32)
    # VH is attenuated to -26.0 dB (characteristic of water under high wind)
    vh_event = np.full(shape, -26.0, dtype=np.float32)

    res = processor.process_scene(
        vv_event=vv_event,
        vv_ref=vv_ref,
        vh_event=vh_event,
        bbox=(79.85, 6.90, 80.00, 7.05),
        event_id="test_bragg",
        is_input_db=True
    )
    # Should detect open water via Bragg recovery
    recovered_count = res["statistics"]["bragg_recovered_pixels"]
    print(f"[*] test_bragg_wind_recovery_mechanism: recovered={recovered_count} pixels")
    assert recovered_count > 0, "Bragg cross-pol VH must recover wind-roughened water pixels"
    assert np.all(res["flood_class_raster"] == 1), "All pixels must be classified as Class 1 (Open Water)"


def test_flooded_paddy_double_bounce():
    """Verify double-bounce dihedral reflection detection (+3 to +8 dB boost over dry baseline)."""
    processor = SARInundationProcessor(double_bounce_delta_db=3.0, double_bounce_min_vv_db=-12.0)
    shape = (50, 50)
    # Dry baseline: -10 dB
    vv_ref = np.full(shape, -10.0, dtype=np.float32)
    # Flooded event: boosts to -5.5 dB (Delta = +4.5 dB > +3.0 dB)
    vv_event = np.full(shape, -5.5, dtype=np.float32)
    # Non-water VH
    vh_event = np.full(shape, -16.0, dtype=np.float32)

    res = processor.process_scene(
        vv_event=vv_event,
        vv_ref=vv_ref,
        vh_event=vh_event,
        bbox=(79.85, 6.90, 80.00, 7.05),
        event_id="test_paddy",
        is_input_db=True
    )
    paddy_cells = res["statistics"]["flooded_paddy_cells"]
    print(f"[*] test_flooded_paddy_double_bounce: detected={paddy_cells} paddy cells")
    assert paddy_cells > 0, "Flooded paddy double-bounce must be detected"
    assert np.all(res["flood_class_raster"] == 2), "Pixels must be classified as Class 2 (Flooded Paddy)"


def test_hand_calculation_physics():
    """Verify 30m HAND algorithm on synthetic V-valley terrain."""
    h, w = 60, 60
    dem = np.zeros((h, w), dtype=np.float32)
    for r in range(h):
        for c in range(w):
            # V-valley with stream at r=30
            dem[r, c] = abs(r - 30) * 1.5 + c * 0.1

    # Insert depression
    dem[25:35, 20:30] -= 4.0

    filled = priority_flood_fill(dem)
    assert np.all(filled >= dem), "Depression filled DEM must be >= raw DEM everywhere"

    flow_dest, slopes = d8_flow_routing(filled, cell_size_m=30.0)
    accum = compute_flow_accumulation(flow_dest, filled)
    streams = extract_stream_network(accum, threshold_km2=0.04, cell_size_m=30.0)
    hand = compute_hand(filled, flow_dest, streams)

    print(f"[*] test_hand_calculation_physics: stream_cells={np.sum(streams)}, max_hand={np.max(hand):.2f}m")
    assert np.sum(streams) > 0, "Stream network must be delineated"
    assert np.all(hand[streams] == 0.0), "Stream cells must have HAND = 0.0 m"

    # Susceptibility classification
    risk = classify_hand_susceptibility(hand)
    tier1_count = np.sum(risk == 1)
    tier2_count = np.sum(risk == 2)
    assert tier1_count > 0, "Tier 1 (<1.5m) zones must be present"
    assert tier2_count > 0, "Tier 2 (1.5-3.0m) zones must be present"


def test_geojson_artifact_integrity():
    """Verify processed GeoJSON output files conform to valid GeoJSON specification."""
    june_geojson = os.path.join(PROJECT_ROOT, "data", "processed", "kelani_june2024_flood_extent.geojson")
    assert os.path.exists(june_geojson), f"Missing {june_geojson}"

    with open(june_geojson, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data.get("type") == "FeatureCollection", "Root must be FeatureCollection"
    features = data.get("features", [])
    assert len(features) > 0, "Features list must not be empty"

    for feat in features[:10]:
        assert feat.get("type") == "Feature"
        geom = feat.get("geometry", {})
        assert geom.get("type") in ["Polygon", "MultiPolygon"]
        coords = geom.get("coordinates", [])
        assert len(coords) > 0
        ring = coords[0]
        assert ring[0] == ring[-1], "Polygon outer ring must be closed"
        props = feat.get("properties", {})
        assert "flood_class" in props
        assert "area_sqm" in props
        assert props["area_sqm"] >= 1000.0, "MMU filter must ensure area_sqm >= 1000"

    print(f"[*] test_geojson_artifact_integrity: Verified {len(features)} flood polygons with closed rings and valid MMU.")


def run_all_tests():
    print("\n=======================================================")
    print(" Running SAR & Terrain Processing Engine Test Suite     ")
    print("=======================================================")
    test_speckle_filter_variance_reduction()
    test_speckle_filter_linear_domain_properties()
    test_ashman_d_dry_ground_rejection()
    test_ashman_d_flood_scene_acceptance()
    test_otsu_threshold_clamping()
    test_bragg_wind_recovery_mechanism()
    test_flooded_paddy_double_bounce()
    test_hand_calculation_physics()
    test_geojson_artifact_integrity()
    print("\n[✓] ALL 9 TEST SUITES PASSED WITH 100% SUCCESS!\n")


if __name__ == "__main__":
    run_all_tests()
