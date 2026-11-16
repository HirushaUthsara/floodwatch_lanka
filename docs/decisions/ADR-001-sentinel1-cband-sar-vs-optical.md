# ADR-001: Selection of Sentinel-1 C-Band SAR Over Optical Imagery for Flood Ground Truth

## Status
Accepted

## Context
Sri Lanka suffers from severe recurring monsoon flooding across the Kelani and Kalu Ganga river basins. When heavy monsoon events occur (e.g. May 2016 Cyclone Roanu, June 2024 southwest monsoon), cloud cover over the southwest quadrant of Sri Lanka is consistently 90%–100%. Traditional optical Earth Observation satellites (Sentinel-2, Landsat-8/9, PlanetScope, Google Earth) are completely obscured by cumulonimbus storm clouds and thick cloud decks during the critical peak inundation window.

## Decision
We chose **Copernicus Sentinel-1 C-Band Synthetic Aperture Radar (SAR)** (5.405 GHz, $\lambda = 5.55\text{ cm}$) in Interferometric Wide (IW) Ground Range Detected (GRD) mode as our primary satellite ground-truth sensor.

## Rationale & Technical Physics
1. **Cloud & Night Penetration**: Microwave radar signals penetrate rain, cloud cover, and smoke day and night.
2. **Specular Scattering Signature**: Smooth, open water surfaces act as specular reflectors, scattering radar pulses away from the sensor. This results in an exceptionally low backscatter intensity ($\sigma^0 < -16.5\text{ dB}$ in VV polarization) compared to rough land surfaces ($-12\text{ dB}$ to $-6\text{ dB}$).
3. **Public & Keyless**: Sentinel-1 data is freely and openly distributed under the European Union Copernicus program.
4. **Calibrated Physics Pipeline**:
   - Refined Lee speckle filtering (7×7 directional window in linear power domain) achieves >60% variance reduction over homogeneous water while preserving sharp riparian boundaries.
   - Dual-polarization recovery (cross-pol VH $< -24\text{ dB}$) handles Bragg scattering caused by monsoon wind-roughened open water.
   - Multi-temporal backscatter ratioing captures flooded paddy and emergent vegetation double-bounce.

## Consequences
- Ground truth is strictly physically bounded and verifiable even during severe active monsoon storms.
- Processing requires specialized SAR radiometry and terrain slope masking ($> 5^\circ$) to eliminate radar shadow artifacts behind mountain ridges.
