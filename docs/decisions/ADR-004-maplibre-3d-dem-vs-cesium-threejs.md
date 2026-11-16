# ADR-004: Selection of MapLibre GL JS with 3D Terrain Mesh Over Cesium.js and Raw Three.js

## Status
Accepted

## Context
Rendering a photorealistic "God's Eye" perspective of Sri Lanka required 3D terrain elevation draping, smooth camera pitch and bearing controls, high-density vector layer rendering (thousands of road segments, administrative polygons, and animated river gauge pins), and high framerate performance on consumer devices and mobile browsers.

## Decision
We selected **MapLibre GL JS v4+** with native raster-dem 3D terrain mesh support (`setTerrain({ source: 'terrain-dem', exaggeration: 1.8 })`) and dynamic hillshading.

## Rationale
1. **Lightweight & High Performance**: MapLibre GL JS bundle size is ~1 MB compared to Cesium.js (>15 MB minified).
2. **Native GIS Standards**: MapLibre natively renders standard Mapbox Vector Tiles (MVT), GeoJSON, raster tiles, and WebGL shader layers without custom geospatial coordinate projection math.
3. **Hardware Acceleration**: Automatically handles terrain level-of-detail (LOD) meshing, tile culling, and camera frustum clipping.
4. **Rich Ecosystem**: Enables instant layer filtering, opacity transitions, and event listeners for interactive popups.

## Consequences
- Requires careful handling of raster source `maxzoom` (e.g. setting `maxzoom: 18` on Esri satellite imagery to prevent out-of-bounds tile requests).
- Requires attaching a `ResizeObserver` to call `map.resize()` when layout drawers change dimensions.
