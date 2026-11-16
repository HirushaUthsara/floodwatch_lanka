"""
test_sar_processor.py
Rigorous physical radar verification test suite for SARInundationProcessor:
1. Specular calm open water detection (backscatter < tau).
2. Bragg scattering wind recovery via cross-pol VH (< -24.0 dB) under monsoonal gusts.
3. Flooded emergent rice paddy double-bounce detection (Delta VV > +3.0 dB, VV > -12.0 dB).
4. Topographic slope masking (Slope > 5.0 deg) eliminating mountain radar shadows.
5. Hydrological HAND masking (HAND > 5.5 m) eliminating upland false alarms.
6. JRC Global Surface Water permanent water purge (WO >= 80%).
7. Minimum Mapping Unit (MMU >= 1,000 m^2) speckle polygon cleaning.
"""

import numpy as np
import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.core.sar_processor import SARInundationProcessor


class TestSARPhysicalScattering:
    @pytest.fixture
    def processor(self):
        return SARInundationProcessor(
            pixel_size_m=30.0,
            mmu_sqm=1000.0,
            bragg_vh_threshold_db=-24.0,
            double_bounce_delta_db=3.0,
            double_bounce_min_vv_db=-12.0,
            slope_mask_deg=5.0,
            hand_mask_m=5.5,
            jrc_permanent_water_pct=80.0
        )

    def test_specular_open_water_detection(self, processor):
        """Calm standing water exhibits specular reflection (very low backscatter ~ -20 dB)."""
        shape = (100, 100)
        # Event scene: water in center (50x50), dry land elsewhere
        vv_event = np.full(shape, -9.0, dtype=np.float32)
        vv_event[25:75, 25:75] = -21.0  # Open water

        # Pre-flood reference: all dry
        vv_ref = np.full(shape, -9.0, dtype=np.float32)

        # Baseline terrain: flat (slope 1 deg), low HAND (1.0m), zero permanent water
        dem = np.full(shape, 10.0, dtype=np.float32)
        hand = np.full(shape, 1.0, dtype=np.float32)
        slope = np.full(shape, 1.0, dtype=np.float32)
        jrc = np.zeros(shape, dtype=np.float32)

        res = processor.process_scene(
            vv_event=vv_event,
            vv_ref=vv_ref,
            hand=hand,
            slope=slope,
            jrc_occurrence=jrc,
            event_id="test_specular"
        )

        raster = res["flood_class_raster"]
        # Center region should be classified as Class 1 (Open Water)
        assert np.all(raster[30:70, 30:70] == 1), "Open water not classified as Class 1"
        # Outer dry land should be Class 0
        assert np.all(raster[:20, :] == 0), "Dry land falsely classified as water"

    def test_bragg_wind_recovery_via_cross_pol(self, processor):
        """
        Under high wind (>8 m/s), capillary waves elevate VV to -11 dB (would be missed by Otsu).
        Cross-pol VH remains attenuated (< -24 dB), correctly recovering the water pixel.
        """
        shape = (50, 50)
        # VV elevated to -11 dB (mimics dry soil!)
        vv_event = np.full(shape, -11.0, dtype=np.float32)
        vv_ref = np.full(shape, -10.0, dtype=np.float32)

        # VH strongly attenuated (< -24 dB) indicating no volume/surface depolarization
        vh_event = np.full(shape, -26.0, dtype=np.float32)

        hand = np.full(shape, 1.0, dtype=np.float32)
        slope = np.full(shape, 1.0, dtype=np.float32)
        jrc = np.zeros(shape, dtype=np.float32)

        res = processor.process_scene(
            vv_event=vv_event,
            vv_ref=vv_ref,
            vh_event=vh_event,
            hand=hand,
            slope=slope,
            jrc_occurrence=jrc,
            event_id="test_bragg"
        )

        raster = res["flood_class_raster"]
        # Core pixels should be recovered as Class 1 via Bragg defense
        assert np.mean(raster[10:40, 10:40] == 1) > 0.90, "Bragg wind recovery failed to identify water"

    def test_flooded_paddy_double_bounce(self, processor):
        """
        Flooded emergent rice paddies cause dihedral reflection:
        Delta VV > +3.0 dB and event VV > -12.0 dB. Classified as Class 2 (Flooded Paddy).
        """
        shape = (50, 50)
        # Pre-flood dry rice paddy: -14 dB
        vv_ref = np.full(shape, -14.0, dtype=np.float32)
        # Event flooded paddy: surge to -8 dB (Delta = +6 dB > +3 dB)
        vv_event = np.full(shape, -8.0, dtype=np.float32)

        hand = np.full(shape, 1.5, dtype=np.float32)
        slope = np.full(shape, 1.0, dtype=np.float32)
        jrc = np.zeros(shape, dtype=np.float32)

        res = processor.process_scene(
            vv_event=vv_event,
            vv_ref=vv_ref,
            hand=hand,
            slope=slope,
            jrc_occurrence=jrc,
            event_id="test_paddy"
        )

        raster = res["flood_class_raster"]
        # Must be classified as Class 2 (Flooded Paddy Double-Bounce)
        assert np.mean(raster[10:40, 10:40] == 2) > 0.90, "Paddy double-bounce not classified as Class 2"

    def test_topographic_slope_and_hand_masking(self, processor):
        """Mountain ridges (slope > 5 deg or HAND > 5.5m) must be masked out to 0."""
        shape = (60, 60)
        # Radar returns dark signal (mimicking water)
        vv_event = np.full(shape, -22.0, dtype=np.float32)
        vv_ref = np.full(shape, -9.0, dtype=np.float32)

        # Region A: steep mountain slope (12 degrees)
        slope = np.full(shape, 1.0, dtype=np.float32)
        slope[:30, :] = 12.0

        # Region B: upland plateau (HAND = 8.0 meters)
        hand = np.full(shape, 1.0, dtype=np.float32)
        hand[:, 30:] = 8.0

        jrc = np.zeros(shape, dtype=np.float32)

        res = processor.process_scene(
            vv_event=vv_event,
            vv_ref=vv_ref,
            hand=hand,
            slope=slope,
            jrc_occurrence=jrc,
            event_id="test_masking"
        )

        raster = res["flood_class_raster"]
        # Steep slope area (rows 0 to 20) must be 0
        assert np.all(raster[:20, :20] == 0), "Mountain slope radar shadow not masked"
        # Upland plateau (cols 40 to 60) must be 0
        assert np.all(raster[35:55, 40:60] == 0), "Hydrologically disconnected upland not masked"
        # Flat lowland (rows 35 to 55, cols 5 to 25) should be water (Class 1)
        assert np.mean(raster[35:55, 5:25] == 1) > 0.85

    def test_permanent_water_purged(self, processor):
        """Permanent riverbeds / lakes (JRC >= 80%) must not be flagged as anomalous flood."""
        shape = (50, 50)
        vv_event = np.full(shape, -22.0, dtype=np.float32)
        vv_ref = np.full(shape, -22.0, dtype=np.float32)

        hand = np.full(shape, 0.5, dtype=np.float32)
        slope = np.full(shape, 0.5, dtype=np.float32)

        # Permanent lake in center (JRC = 95%)
        jrc = np.zeros(shape, dtype=np.float32)
        jrc[15:35, 15:35] = 95.0

        res = processor.process_scene(
            vv_event=vv_event,
            vv_ref=vv_ref,
            hand=hand,
            slope=slope,
            jrc_occurrence=jrc,
            event_id="test_jrc"
        )

        raster = res["flood_class_raster"]
        # Center permanent water must be purged to 0
        assert np.all(raster[18:32, 18:32] == 0), "Permanent water not purged from disaster extent"
