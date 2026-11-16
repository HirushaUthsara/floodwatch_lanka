# ADR-006: WebGL Viewport Synchronization via ResizeObserver & GPU-Accelerated Water Shimmer

## Status
Accepted

## Context
Two distinct visual and rendering challenges emerged during initial deployment:
1. **Canvas Clipping & Distortion**: When the crisis analytics drawer collapsed or expanded, the MapLibre WebGL canvas maintained its initial pixel buffer dimensions, resulting in stretched imagery or clipped margins.
2. **Static Water Appearance**: Inundation polygons and river channels appeared flat and artificial, diminishing visual immersion and making it difficult for users to distinguish active floodwaters from static ground features.

## Decision
1. **Native ResizeObserver**: In `MapComponent.tsx`, attached a native browser `ResizeObserver` to the map container element, scheduling `map.resize()` calls within `window.requestAnimationFrame`.
2. **GPU Water Dynamics**: Implemented a lightweight sinusoidal `requestAnimationFrame` loop that continuously modulates:
   - Water surface sheen fill opacity ($0.25$ to $0.50$ with a period of $\sim 3.5\text{s}$).
   - Water edge contour line opacity ($0.60$ to $1.0$) and blur ($0.6$ to $1.0$).
3. **Clean Lifecycle Cleanup**: The animation and resize observer are cleanly detached and cancelled on unmount to prevent memory leaks.

## Consequences
- Fluid, zero-artifact transitions when toggling between side-by-side analytics and full-screen "God's Eye" satellite mode.
- Realistic, shimmering, living water effect across all active flood and river layers without external shader library dependencies.
