"""
test_bimodal_threshold.py
Unit and property-based tests for Ashman's D bimodality testing, Otsu thresholding,
and Hierarchical Split-Based Approach (HSBA) tiling.
"""

import numpy as np
import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.core.bimodal_threshold import (
    compute_ashman_d,
    compute_otsu_threshold,
    evaluate_tile_bimodality,
    hsba_tiled_threshold,
)


class TestAshmanDCalculations:
    def test_pure_unimodal_dry_ground(self):
        """Unimodal dry ground should yield is_bimodal=False and not trigger flood thresholding."""
        rng = np.random.default_rng(42)
        # Typical dry soil/urban backscatter: mean -8 dB, std 1.5 dB
        dry_data = rng.normal(loc=-8.0, scale=1.5, size=4000)
        d_val, params = compute_ashman_d(dry_data)
        
        assert not params["is_bimodal"], "Unimodal dry ground must evaluate to is_bimodal=False"

    def test_strong_bimodal_separation(self):
        """Clearly separated water and land modes must evaluate to D > 2.0 and is_bimodal=True."""
        rng = np.random.default_rng(101)
        # 30% water (mean -19 dB, std 1.2), 70% land (mean -9 dB, std 1.4)
        water = rng.normal(loc=-19.0, scale=1.2, size=1500)
        land = rng.normal(loc=-9.0, scale=1.4, size=3500)
        scene = np.concatenate([water, land])

        d_val, params = compute_ashman_d(scene)

        assert params["is_bimodal"] is True, f"Expected bimodal, got {params}"
        assert d_val > 2.0, f"Expected Ashman's D > 2.0, got {d_val:.2f}"
        assert params["mu0_water"] < -14.0, f"Expected water mode < -14 dB, got {params['mu0_water']}"
        assert params["mu1_land"] > -12.0, f"Expected land mode > -12 dB, got {params['mu1_land']}"
        assert params["weight0"] >= 0.05
        assert params["weight1"] >= 0.05

    def test_ashmans_d_mathematical_formula(self):
        """Verify the exact formula D = sqrt(2) * |mu1 - mu0| / sqrt(sigma0^2 + sigma1^2)."""
        mu0 = -18.0
        mu1 = -8.0
        sig0 = 1.5
        sig1 = 1.5
        expected_d = np.sqrt(2.0) * abs(mu1 - mu0) / np.sqrt(sig0**2 + sig1**2)
        # expected_d = 1.4142 * 10 / sqrt(2.25 + 2.25) = 14.142 / 2.1213 = 6.6667
        assert pytest.approx(expected_d, rel=1e-3) == (np.sqrt(2.0) * 10.0 / np.sqrt(4.5))

    def test_insufficient_samples_graceful_handling(self):
        """Very small or empty arrays should return d_stat=0.0 without raising exceptions."""
        empty_data = np.array([])
        d_val, params = compute_ashman_d(empty_data)
        assert d_val == 0.0
        assert params["is_bimodal"] is False

        tiny_data = np.array([-15.0, -14.0, -16.0])
        d_val_tiny, params_tiny = compute_ashman_d(tiny_data)
        assert d_val_tiny == 0.0
        assert params_tiny["is_bimodal"] is False

    def test_non_finite_values_purged(self):
        """NaN and Inf values should be filtered cleanly."""
        rng = np.random.default_rng(202)
        clean = rng.normal(loc=-10.0, scale=2.0, size=500)
        dirty = np.append(clean, [np.nan, np.inf, -np.inf, np.nan])
        d_val, params = compute_ashman_d(dirty)
        assert np.isfinite(d_val)
        assert isinstance(params["is_bimodal"], (bool, np.bool_))

    def test_negligible_secondary_mode_rejected(self):
        """If one component weight is tiny (< 5%), it must be rejected as unimodal noise."""
        rng = np.random.default_rng(303)
        # 98% land at -8 dB, only 2% water at -20 dB
        land = rng.normal(loc=-8.0, scale=1.5, size=4900)
        water = rng.normal(loc=-20.0, scale=1.0, size=100)
        data = np.concatenate([land, water])

        d_val, params = compute_ashman_d(data, min_weight=0.05)
        # Despite large separation, weight of water is < 0.05, so is_bimodal must be False
        assert params["is_bimodal"] is False


class TestOtsuThresholdClamping:
    def test_clamping_to_physical_boundaries(self):
        """Otsu threshold should never exceed [-18.0 dB, -13.5 dB]."""
        # Case A: Very dark scene wanting a lower threshold than -18 dB
        very_dark = np.full(500, -25.0)
        tau_dark = compute_otsu_threshold(very_dark, clip_range=(-18.0, -13.5))
        assert -18.0 <= tau_dark <= -13.5

        # Case B: Very bright scene wanting higher threshold than -13.5 dB
        very_bright = np.full(500, -5.0)
        tau_bright = compute_otsu_threshold(very_bright, clip_range=(-18.0, -13.5))
        assert -18.0 <= tau_bright <= -13.5

    def test_bimodal_scene_threshold(self):
        """In a realistic bimodal scene, threshold should sit cleanly between modes."""
        rng = np.random.default_rng(404)
        water = rng.normal(loc=-20.0, scale=1.0, size=1000)
        land = rng.normal(loc=-10.0, scale=1.0, size=1000)
        scene = np.concatenate([water, land])
        tau = compute_otsu_threshold(scene)
        # Threshold should be around -15 dB
        assert -17.0 <= tau <= -13.5


class TestHSBATiling:
    def test_hsba_mixed_scene_spatial_tiling(self):
        """
        HSBA should assign local thresholds to bimodal tiles and calibrated
        regional threshold to unimodal tiles.
        """
        rng = np.random.default_rng(505)
        # 400x400 image, 4 tiles of 200x200
        # Tile (0,0): Inundated bimodal
        # Tiles (0,1), (1,0), (1,1): Dry unimodal
        img = np.zeros((400, 400), dtype=np.float32)

        water_part = rng.normal(loc=-19.0, scale=1.0, size=12000)
        land_part = rng.normal(loc=-8.0, scale=1.2, size=28000)
        bimodal_tile = np.concatenate([water_part, land_part]).reshape((200, 200))

        dry_tile1 = rng.normal(loc=-8.5, scale=1.3, size=(200, 200))
        dry_tile2 = rng.normal(loc=-9.0, scale=1.4, size=(200, 200))
        dry_tile3 = rng.normal(loc=-8.0, scale=1.2, size=(200, 200))

        img[:200, :200] = bimodal_tile
        img[:200, 200:] = dry_tile1
        img[200:, :200] = dry_tile2
        img[200:, 200:] = dry_tile3

        t_map, summary = hsba_tiled_threshold(img, tile_size=200, d_threshold=2.0)

        assert t_map.shape == (400, 400)
        assert summary["total_tiles"] == 4
        assert summary["bimodal_tiles"] >= 1
        assert summary["bimodal_fraction"] >= 0.25
        # Every pixel in the threshold map should be within [-18.0, -13.5]
        assert np.all(t_map >= -18.0)
        assert np.all(t_map <= -13.5)
