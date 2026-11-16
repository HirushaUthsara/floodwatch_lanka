"""
bimodal_threshold.py
Gaussian Mixture Model (GMM) and Otsu Thresholding with Ashman's D Bimodality Gating.

Theoretical Foundation & Operational Role:
- When standing floodwaters occupy < 2% of an area, global Otsu thresholding splits
  a purely unimodal distribution of dry terrain, falsely classifying darker soils
  and asphalt runways as floodwater.
- Hierarchical Split-Based Approach (HSBA) segments the scene into sub-tiles (e.g. 200x200 px).
- For each sub-tile, a 2-component Gaussian Mixture Model (GMM) is fitted:
    p(y) = pi_0 * N(mu_0, sigma_0^2) + pi_1 * N(mu_1, sigma_1^2)
- Ashman's D-parameter measures mode separation:
    D = sqrt(2) * |mu_1 - mu_0| / sqrt(sigma_0^2 + sigma_1^2)
- Decision Gate:
    True bimodality requires D > 2.0 AND min(pi_0, pi_1) >= 0.05.
    If valid, local Otsu threshold is computed and clamped to [-18.0 dB, -13.5 dB].
    If unimodal (dry ground), thresholding is rejected on this tile to eliminate false alarms,
    and a regional/fallback threshold (e.g. -15.5 dB) or IDW interpolation is used.
"""

from typing import Any, Dict, Optional, Tuple, Union
import numpy as np
from skimage.filters import threshold_otsu
from sklearn.mixture import GaussianMixture


def compute_ashman_d(
    data: np.ndarray,
    min_weight: float = 0.05,
    max_samples: int = 4000,
    random_state: int = 42
) -> Tuple[float, Dict[str, float]]:
    """
    Fit a 2-component spherical Gaussian Mixture Model and compute Ashman's D.

    Parameters
    ----------
    data : np.ndarray
        1D or 2D array of SAR backscatter values in decibels (dB).
    min_weight : float, default=0.05
        Minimum component weight required for true bimodality. If either component
        has weight < min_weight, the tile is classified as unimodal.
    max_samples : int, default=4000
        Maximum sample size for fast Expectation-Maximization fitting.
    random_state : int, default=42
        Seed for reproducible GMM initialization.

    Returns
    -------
    d_stat : float
        Ashman's D parameter. Returns 0.0 if unimodal, insufficient data, or fitting fails.
    params : dict
        Fitted mixture parameters: mu0, mu1, sigma0, sigma1, weight0, weight1, d_stat, is_bimodal.
    """
    flat = data[np.isfinite(data)].astype(np.float64)
    if flat.size < 80:
        return 0.0, {
            "d_stat": 0.0,
            "is_bimodal": False,
            "reason": "insufficient_finite_samples"
        }

    # Filter out extreme outliers outside plausible C-band terrestrial range [-35 dB, +10 dB]
    valid = flat[(flat >= -35.0) & (flat <= 10.0)]
    if valid.size < 80:
        return 0.0, {
            "d_stat": 0.0,
            "is_bimodal": False,
            "reason": "insufficient_valid_range_samples"
        }

    # Subsample if necessary for fast EM convergence
    if valid.size > max_samples:
        rng = np.random.default_rng(random_state)
        samples = rng.choice(valid, size=max_samples, replace=False).reshape(-1, 1)
    else:
        samples = valid.reshape(-1, 1)

    try:
        gmm = GaussianMixture(
            n_components=2,
            covariance_type="spherical",
            random_state=random_state,
            max_iter=100,
            tol=1e-3
        )
        gmm.fit(samples)

        means = gmm.means_.flatten()
        weights = gmm.weights_.flatten()
        # Spherical covariance returns 1D array of variances
        covs = gmm.covariances_.flatten()
        sigmas = np.sqrt(np.maximum(covs, 1e-6))

        # Sort so index 0 is lower mode (potential water), index 1 is higher mode (land)
        order = np.argsort(means)
        mu0, mu1 = float(means[order[0]]), float(means[order[1]])
        sig0, sig1 = float(sigmas[order[0]]), float(sigmas[order[1]])
        w0, w1 = float(weights[order[0]]), float(weights[order[1]])

        denom = np.sqrt(sig0 ** 2 + sig1 ** 2)
        if denom < 1e-6:
            d_stat = 0.0
        else:
            d_stat = float(np.sqrt(2.0) * np.abs(mu1 - mu0) / denom)

        # Bimodality criteria:
        # 1. D > 2.0 (clean separation between modes)
        # 2. Both component weights >= min_weight (avoid single mode with outlier cluster)
        # 3. Lower mode mu0 <= -13.0 dB (physically consistent with standing water backscatter)
        is_bimodal = (
            (d_stat >= 2.0) and
            (w0 >= min_weight) and
            (w1 >= min_weight) and
            (mu0 <= -13.0) and
            ((mu1 - mu0) >= 3.0)
        )

        params = {
            "d_stat": d_stat,
            "mu0_water": mu0,
            "mu1_land": mu1,
            "sigma0": sig0,
            "sigma1": sig1,
            "weight0": w0,
            "weight1": w1,
            "is_bimodal": is_bimodal,
            "sample_count": int(samples.size)
        }
        return d_stat, params

    except Exception as e:
        return 0.0, {
            "d_stat": 0.0,
            "is_bimodal": False,
            "reason": f"gmm_exception_{str(e)}"
        }


def compute_otsu_threshold(
    data: np.ndarray,
    clip_range: Tuple[float, float] = (-18.0, -13.5)
) -> float:
    """
    Compute Otsu threshold on backscatter decibel values with physical clamping.

    Parameters
    ----------
    data : np.ndarray
        Array of backscatter values in dB.
    clip_range : tuple of (float, float), default=(-18.0, -13.5)
        Plausible physical backscatter boundary for C-band SAR water delineation.

    Returns
    -------
    threshold : float
        Clamped optimal water threshold in dB.
    """
    flat = data[np.isfinite(data)]
    # Keep plausible range
    valid = flat[(flat >= -30.0) & (flat <= -5.0)]
    if valid.size < 20:
        return -15.5  # Standard empirical C-band fallback threshold

    try:
        tau = float(threshold_otsu(valid))
    except Exception:
        tau = -15.5

    return float(np.clip(tau, clip_range[0], clip_range[1]))


def evaluate_tile_bimodality(
    tile_db: np.ndarray,
    d_threshold: float = 2.0,
    clip_range: Tuple[float, float] = (-18.0, -13.5),
    fallback_tau: float = -15.5
) -> Dict[str, Union[float, bool]]:
    """
    Evaluate a single spatial sub-tile for bimodal water-land distribution.

    Returns
    -------
    dict containing:
        d_stat: float
        is_bimodal: bool
        threshold: float (Otsu threshold if bimodal, fallback_tau if unimodal)
    """
    d_val, params = compute_ashman_d(tile_db)
    if params.get("is_bimodal", False) and d_val >= d_threshold:
        tau = compute_otsu_threshold(tile_db, clip_range=clip_range)
        return {
            "d_stat": d_val,
            "is_bimodal": True,
            "threshold": tau,
            "params": params
        }
    else:
        return {
            "d_stat": d_val,
            "is_bimodal": False,
            "threshold": fallback_tau,
            "params": params
        }


def hsba_tiled_threshold(
    img_db: np.ndarray,
    tile_size: int = 200,
    d_threshold: float = 2.0,
    clip_range: Tuple[float, float] = (-18.0, -13.5),
    fallback_tau: float = -15.5
) -> Tuple[np.ndarray, Dict[str, Union[int, float, list]]]:
    """
    Hierarchical Split-Based Approach (HSBA) for tiled SAR thresholding.

    Divides a SAR scene into tile_size x tile_size blocks. Only blocks exhibiting
    Ashman's D >= 2.0 (and valid water fraction) contribute to local thresholding.
    Unimodal dry tiles inherit the calibrated regional threshold, completely
    preventing false positive flood alerts across dry plains and mountain ridges.

    Parameters
    ----------
    img_db : np.ndarray
        2D array of SAR backscatter in decibels.
    tile_size : int, default=200
        Square dimension of each sub-tile in pixels.
    d_threshold : float, default=2.0
        Ashman's D threshold for bimodality gating.
    clip_range : tuple of (float, float), default=(-18.0, -13.5)
        Allowed range for local thresholds.
    fallback_tau : float, default=-15.5
        Baseline threshold when no local bimodality is found.

    Returns
    -------
    threshold_map : np.ndarray
        2D array of the same shape as img_db with spatially varying thresholds.
    stats : dict
        Summary statistics of the tiling process (total_tiles, bimodal_tiles, etc.).
    """
    h, w = img_db.shape
    threshold_map = np.full((h, w), fallback_tau, dtype=np.float32)

    n_rows = int(np.ceil(h / tile_size))
    n_cols = int(np.ceil(w / tile_size))

    tile_records = []
    bimodal_count = 0
    valid_thresholds = []

    for r in range(n_rows):
        r_start = r * tile_size
        r_end = min(r_start + tile_size, h)
        for c in range(n_cols):
            c_start = c * tile_size
            c_end = min(c_start + tile_size, w)

            tile = img_db[r_start:r_end, c_start:c_end]
            eval_res = evaluate_tile_bimodality(
                tile,
                d_threshold=d_threshold,
                clip_range=clip_range,
                fallback_tau=fallback_tau
            )

            is_bi = eval_res["is_bimodal"]
            tau = eval_res["threshold"]

            tile_records.append({
                "row": r,
                "col": c,
                "r_start": r_start,
                "r_end": r_end,
                "c_start": c_start,
                "c_end": c_end,
                "is_bimodal": is_bi,
                "d_stat": eval_res["d_stat"],
                "tau": tau
            })

            if is_bi:
                bimodal_count += 1
                valid_thresholds.append(tau)

    # Determine regional calibrated threshold from all bimodal tiles
    if valid_thresholds:
        regional_calibrated_tau = float(np.median(valid_thresholds))
    else:
        regional_calibrated_tau = fallback_tau

    # Populate threshold map
    for rec in tile_records:
        r_s, r_e = rec["r_start"], rec["r_end"]
        c_s, c_e = rec["c_start"], rec["c_end"]
        if rec["is_bimodal"]:
            threshold_map[r_s:r_e, c_s:c_e] = rec["tau"]
        else:
            threshold_map[r_s:r_e, c_s:c_e] = regional_calibrated_tau

    summary = {
        "total_tiles": len(tile_records),
        "bimodal_tiles": bimodal_count,
        "bimodal_fraction": float(bimodal_count / max(1, len(tile_records))),
        "regional_calibrated_tau": regional_calibrated_tau,
        "fallback_tau": fallback_tau,
        "mean_bimodal_tau": float(np.mean(valid_thresholds)) if valid_thresholds else fallback_tau
    }

    return threshold_map, summary


if __name__ == "__main__":
    print("[Testing bimodal_threshold.py]")
    rng = np.random.default_rng(123)

    # Test 1: Pure Unimodal Dry Ground (N(-8 dB, 2.5 dB^2))
    # Should evaluate to D < 2.0 (is_bimodal = False) -> NO FALSE ALARM
    dry_ground = rng.normal(loc=-8.0, scale=1.5, size=(200, 200))
    d_dry, dry_params = compute_ashman_d(dry_ground)
    print(f"  Test 1 (Dry Ground):      D={d_dry:.2f}, is_bimodal={dry_params['is_bimodal']}")
    assert not dry_params["is_bimodal"], "Dry ground must evaluate to is_bimodal=False!"

    # Test 2: Bimodal Inundated Floodplain (30% water at -18 dB, 70% land at -8 dB)
    # Should evaluate to D > 2.0 (is_bimodal = True)
    water_part = rng.normal(loc=-18.0, scale=1.2, size=12000)
    land_part = rng.normal(loc=-8.0, scale=1.5, size=28000)
    flooded_scene = np.concatenate([water_part, land_part]).reshape((200, 200))
    d_flood, flood_params = compute_ashman_d(flooded_scene)
    print(f"  Test 2 (Flooded Scene):   D={d_flood:.2f}, is_bimodal={flood_params['is_bimodal']}")
    assert flood_params["is_bimodal"], "Flooded scene must evaluate to is_bimodal=True!"
    assert d_flood > 2.0, f"Expected D > 2.0, got {d_flood:.2f}"

    # Test 3: HSBA Tiled Thresholding
    combined_img = np.zeros((400, 400), dtype=np.float32)
    # Top-left is flooded, others dry
    combined_img[:200, :200] = flooded_scene
    combined_img[:200, 200:] = dry_ground
    combined_img[200:, :] = rng.normal(loc=-9.0, scale=1.4, size=(200, 400))
    
    t_map, t_stats = hsba_tiled_threshold(combined_img, tile_size=200)
    print(f"  Test 3 (HSBA Tiling):     Total Tiles: {t_stats['total_tiles']}, Bimodal: {t_stats['bimodal_tiles']}")
    assert t_stats["bimodal_tiles"] >= 1, "At least 1 tile must be bimodal!"
    print("  Status: ALL BIMODALITY TESTS PASSED")
