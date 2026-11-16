"""
test_speckle_filter.py
Comprehensive numerical accuracy and property-based test suite for Refined Lee speckle filter.
Verifies:
1. Linear power domain processing and non-negativity guarantees.
2. Exactness of dB <-> linear conversions.
3. Variance reduction > 15-20x in homogeneous speckle regions.
4. Edge preservation across sharp water-land boundaries.
5. Exception handling on invalid dimensions and even window sizes.
"""

import math
import numpy as np
import pytest
import sys
import os

# Add src to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.core.speckle_filter import (
    linear_to_db,
    db_to_linear,
    refined_lee_filter,
    filter_sar_scene,
    verify_variance_reduction
)


class TestLinearDBConversions:
    def test_linear_to_db_known_values(self):
        """Test standard power values map to exact decibels."""
        lin = np.array([1.0, 0.1, 0.01, 0.001], dtype=np.float64)
        expected_db = np.array([0.0, -10.0, -20.0, -30.0], dtype=np.float64)
        calculated_db = linear_to_db(lin)
        np.testing.assert_allclose(calculated_db, expected_db, atol=1e-5)

    def test_db_to_linear_known_values(self):
        """Test decibels map back to exact linear power."""
        db = np.array([0.0, -10.0, -20.0, -30.0], dtype=np.float64)
        expected_lin = np.array([1.0, 0.1, 0.01, 0.001], dtype=np.float64)
        calculated_lin = db_to_linear(db)
        np.testing.assert_allclose(calculated_lin, expected_lin, atol=1e-5)

    def test_invertibility_cycle(self):
        """Verify round-trip fidelity between linear and dB."""
        rng = np.random.default_rng(42)
        orig_lin = rng.uniform(0.0001, 1.5, size=(100, 100))
        roundtrip = db_to_linear(linear_to_db(orig_lin))
        np.testing.assert_allclose(roundtrip, orig_lin, rtol=1e-6)

    def test_eps_floor_prevents_singularities(self):
        """Zero and negative numbers must not yield NaN or -Inf."""
        bad_input = np.array([-1.0, 0.0, -1e-12], dtype=np.float64)
        db = linear_to_db(bad_input, eps=1e-7)
        assert np.all(np.isfinite(db)), "Non-finite output detected in linear_to_db"
        np.testing.assert_allclose(db, -70.0, atol=1e-4)


class TestRefinedLeeFilter:
    def test_invalid_dimensions(self):
        """Filter must reject 1D or 3D arrays with ValueError."""
        with pytest.raises(ValueError, match="Expected 2D array"):
            refined_lee_filter(np.ones((10,)))
        with pytest.raises(ValueError, match="Expected 2D array"):
            refined_lee_filter(np.ones((5, 5, 5)))

    def test_even_window_size_rejected(self):
        """Even window size must raise ValueError."""
        with pytest.raises(ValueError, match="Window size must be an odd integer"):
            refined_lee_filter(np.ones((10, 10)), size=6)

    def test_non_negativity_preservation(self):
        """All filtered values must be strictly >= min_linear."""
        rng = np.random.default_rng(42)
        noisy = rng.exponential(scale=0.01, size=(50, 50))
        noisy[0, 0] = -5.0  # corrupted entry
        filtered = refined_lee_filter(noisy, size=7, min_linear=1e-7)
        assert np.all(filtered >= 1e-7), "Filtered linear intensity contains values below min_linear"
        assert np.all(np.isfinite(filtered)), "Filtered array contains NaN or Inf"

    def test_homogeneous_variance_reduction(self):
        """
        In a homogeneous region, 7x7 Refined Lee filter must reduce speckle
        variance by > 15x (typically > 20x for N_looks=5).
        """
        rng = np.random.default_rng(123)
        # Synthetic 5-look speckle on constant ground truth reflectivity X = 0.05
        # Multiplicative speckle S ~ Gamma(shape=5, scale=1/5) has mean=1, var=1/5=0.2
        shape_k = 5.0
        ground_truth = 0.05
        speckle = rng.gamma(shape=shape_k, scale=1.0 / shape_k, size=(200, 200))
        noisy_sar = ground_truth * speckle

        var_raw = float(np.var(noisy_sar))
        filtered = refined_lee_filter(noisy_sar, size=7, n_looks=5.0)

        # Ignore border pixels influenced by padding
        core = filtered[15:-15, 15:-15]
        var_filtered = float(np.var(core))
        reduction_factor = var_raw / (var_filtered + 1e-9)

        assert reduction_factor > 15.0, (
            f"Expected variance reduction > 15x, got {reduction_factor:.2f}x "
            f"(raw={var_raw:.6f}, filtered={var_filtered:.6f})"
        )

        # Mean intensity must be preserved within 3%
        mean_filtered = float(np.mean(core))
        assert abs(mean_filtered - ground_truth) / ground_truth < 0.03, (
            f"Ground truth mean not conserved: truth={ground_truth}, filtered={mean_filtered}"
        )

    def test_sharp_edge_preservation(self):
        """
        Across a sharp contrast boundary (e.g. water 0.005 vs land 0.10),
        the filter must not blur the step into an over-smoothed ramp.
        """
        grid = np.zeros((100, 100), dtype=np.float64)
        # Left half is calm water (linear 0.005 ~= -23 dB)
        # Right half is agricultural land (linear 0.08 ~= -11 dB)
        grid[:, :50] = 0.005
        grid[:, 50:] = 0.080

        # Add 5-look multiplicative speckle
        rng = np.random.default_rng(999)
        speckle = rng.gamma(shape=5.0, scale=0.2, size=(100, 100))
        noisy = grid * speckle

        filtered = refined_lee_filter(noisy, size=7, n_looks=5.0)

        # Water core (columns 10 to 40) should have mean close to 0.005
        water_mean = np.mean(filtered[20:80, 10:40])
        # Land core (columns 60 to 90) should have mean close to 0.080
        land_mean = np.mean(filtered[20:80, 60:90])

        assert water_mean < 0.015, f"Water region over-blurred with land: {water_mean:.4f}"
        assert land_mean > 0.065, f"Land region degraded: {land_mean:.4f}"

        # Transition gradient across boundary: step between col 48 and col 52 should be steep
        step_diff = np.mean(filtered[20:80, 52]) - np.mean(filtered[20:80, 48])
        assert step_diff > 0.03, f"Edge slope too shallow (blurred): step_diff={step_diff:.4f}"

    def test_filter_sar_scene_helper(self):
        """Verify helper returns consistent linear and dB representations."""
        arr = np.full((30, 30), 0.01)
        lin_out, db_out = filter_sar_scene(arr, is_db=False, size=7)
        np.testing.assert_allclose(db_out, linear_to_db(lin_out), atol=1e-5)

        # Test starting from dB input
        arr_db = np.full((30, 30), -20.0)
        lin_out2, db_out2 = filter_sar_scene(arr_db, is_db=True, size=7)
        assert np.all(db_out2 < -18.0)
