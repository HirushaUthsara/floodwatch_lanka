# ADR-002: Selection of 30m HAND Model vs. 2D Hydrodynamic Shallow Water Simulations (HEC-RAS / LISFLOOD)

## Status
Accepted

## Context
Phase 1 required an interactive, instant, client-side river stage simulator allowing users to visualize flood inundation and road severance in real-time as water levels rise from $+0.0\text{m}$ (Normal) to $+5.5\text{m}$ (Critical Crest).
Traditional 2D hydrodynamic numerical models (such as HEC-RAS 2D, TELEMAC, or LISFLOOD-FP) solve non-linear Saint-Venant shallow water equations. While physically rigorous, they require minutes to hours of GPU/CPU cluster compute time per scenario, require bathymetric river cross-sections that are unavailable as open data in Sri Lanka, and cannot execute interactively in a client browser at 60 FPS.

## Decision
We implemented a **30-meter Height Above Nearest Drainage (HAND)** normalized topographic model calibrated against historical Sentinel-1 SAR flood footprints.

## Rationale
1. **Zero-Latency Client-Side Interactivity**: The HAND model pre-computes the relative elevation difference $\Delta z$ of every terrain pixel to its hydrologically connected river flowpath. Simulating a flood stage rise $\Delta h$ reduces to a deterministic threshold query ($\text{HAND}(x,y) \le \Delta h$), enabling instantaneous stage slider rendering on MapLibre GL.
2. **Terrain-Conforming Realism**: Derived from NASA SRTM 30m radar elevation, HAND naturally follows river valley geomorphology and drainage boundaries.
3. **Calibrated against Satellite Truth**: The inundation extents generated across the 5 stages ($0.0\text{m}$ to $5.5\text{m}$) were calibrated against the validated June 2024 ($31.72\text{ km}^2$) and May 2016 ($76.84\text{ km}^2$) Sentinel-1 flood scenes.

## Consequences
- Enables instant user exploration of flood risk scenarios without cloud GPU infrastructure costs.
- Phase 1 does not simulate dynamic wave propagation velocity ($v_x, v_y$ vectors) or bridge backwater afflux, which will be addressed in future phases with pre-computed surrogate model lookups.
