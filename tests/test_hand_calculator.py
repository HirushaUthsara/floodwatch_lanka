"""
test_hand_calculator.py
Mathematical and hydrological property-based tests for HAND terrain engine:
1. Priority-flood depression filling with epsilon-gradient (Wang & Liu algorithm).
2. Horn's 8-neighbor topographic slope calculation.
3. D8 flow routing and topological flow accumulation.
4. Synthetic stream network delineation (1.0 km^2 threshold).
5. Continuous HAND normalization surface: HAND(x) = Z(x) - Z(D(x)).
6. Discrete susceptibility tier classification (<1.5m, 1.5-3.0m, 3.0-5.5m).
"""

import numpy as np
import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.core.hand_calculator import (
    priority_flood_fill,
    compute_slope_degrees,
    d8_flow_routing,
    compute_flow_accumulation,
    extract_stream_network,
    compute_hand,
    classify_hand_susceptibility,
)


class TestHydrologicalConditioning:
    def test_priority_flood_fill_depression(self):
        """A closed sink surrounded by higher elevations must be filled to spillway elevation."""
        dem = np.full((5, 5), 10.0, dtype=np.float32)
        # Create a deep depression in center
        dem[2, 2] = 2.0
        # Lowest boundary outlet is at (0, 2) with elevation 8.0
        dem[0, 2] = 8.0

        filled = priority_flood_fill(dem, epsilon=1e-4)

        # Center depression must be filled at least to spillway elevation 8.0
        assert filled[2, 2] >= 8.0, f"Depression not filled: {filled[2, 2]}"
        # Non-sink boundary cells should remain unchanged
        assert filled[0, 2] == 8.0
        assert filled[4, 4] == 10.0

    def test_horns_slope_calculation(self):
        """Flat plane must have slope 0; known ramp must evaluate to exact trigonometric slope."""
        flat = np.full((20, 20), 15.0, dtype=np.float32)
        slope_flat = compute_slope_degrees(flat, cell_size_m=30.0)
        np.testing.assert_allclose(slope_flat[2:-2, 2:-2], 0.0, atol=1e-5)

        # Ramp with 45 degree slope: rise = 30m over run = 30m
        # z(r, c) = c * 30.0
        c_coords = np.arange(20, dtype=np.float32)
        ramp = np.tile(c_coords * 30.0, (20, 1))
        slope_ramp = compute_slope_degrees(ramp, cell_size_m=30.0)
        # Core cells should have slope = 45 degrees
        np.testing.assert_allclose(slope_ramp[3:-3, 3:-3], 45.0, atol=0.1)


class TestD8FlowAndAccumulation:
    def test_d8_routing_on_inclined_plane(self):
        """On a uniform slope descending west (columns decreasing), flow should point west."""
        h, w = 10, 10
        # Elevation decreases as column increases (eastward downhill)
        dem = np.zeros((h, w), dtype=np.float32)
        for c in range(w):
            dem[:, c] = (w - c) * 5.0

        flow_dest, slopes = d8_flow_routing(dem, cell_size_m=30.0)

        # For intermediate columns (1 to w-2), flow destination should be (r, c+1)
        for r in range(1, h - 1):
            for c in range(1, w - 2):
                dest_r = flow_dest[r, c, 0]
                dest_c = flow_dest[r, c, 1]
                assert dest_r == r, f"Unexpected row routing at ({r},{c}): {dest_r}"
                assert dest_c == c + 1, f"Unexpected col routing at ({r},{c}): {dest_c}"

    def test_flow_accumulation_conservation(self):
        """In a linear downhill flume, flow accumulation must increment monotonically."""
        # 1x10 strip: cell 0 (highest) -> cell 9 (lowest)
        dem = np.arange(10, 0, -1, dtype=np.float32).reshape(1, 10)
        flow_dest, _ = d8_flow_routing(dem, cell_size_m=30.0)
        accum = compute_flow_accumulation(flow_dest, dem)

        expected = np.arange(1, 11, dtype=np.float32).reshape(1, 10)
        np.testing.assert_array_equal(accum, expected)


class TestHANDCalculation:
    def test_synthetic_hand_profile(self):
        """
        Verify HAND(x) = Z(x) - Z(D(x)) on a valley cross section:
        Left ridge (15m) -> Slope (8m) -> Stream cell (5m) -> Slope (8m) -> Right ridge (15m)
        """
        # 5 columns valley profile
        elev_profile = np.array([[15.0, 8.0, 5.0, 8.0, 15.0]], dtype=np.float32)
        flow_dest = np.zeros((1, 5, 2), dtype=np.int32)
        # Flow converges to center col 2
        flow_dest[0, 0] = [0, 1]
        flow_dest[0, 1] = [0, 2]
        flow_dest[0, 2] = [-1, -1]  # Stream outlet
        flow_dest[0, 3] = [0, 2]
        flow_dest[0, 4] = [0, 3]

        is_stream = np.array([[False, False, True, False, False]], dtype=bool)

        hand = compute_hand(elev_profile, flow_dest, is_stream)

        # Expected HAND:
        # col 0: 15 - 5 = 10m
        # col 1: 8 - 5 = 3m
        # col 2: stream = 0m
        # col 3: 8 - 5 = 3m
        # col 4: 15 - 5 = 10m
        expected_hand = np.array([[10.0, 3.0, 0.0, 3.0, 10.0]], dtype=np.float32)
        np.testing.assert_allclose(hand, expected_hand, atol=1e-5)

    def test_susceptibility_tier_classification(self):
        """Check discrete risk tier mapping according to Phase 1 spec."""
        hand = np.array([0.5, 1.5, 2.0, 3.0, 4.0, 5.5, 8.0], dtype=np.float32)
        tiers = classify_hand_susceptibility(hand)

        # 0.5m  <= 1.5m -> Tier 1 (Flash / Severe)
        # 1.5m  <= 1.5m -> Tier 1
        # 2.0m  <= 3.0m -> Tier 2 (Moderate)
        # 3.0m  <= 3.0m -> Tier 2
        # 4.0m  <= 5.5m -> Tier 3 (Extreme)
        # 5.5m  <= 5.5m -> Tier 3
        # 8.0m  > 5.5m  -> Tier 0 (Safe Upland)
        expected_tiers = np.array([1, 1, 2, 2, 3, 3, 0], dtype=np.uint8)
        np.testing.assert_array_equal(tiers, expected_tiers)
