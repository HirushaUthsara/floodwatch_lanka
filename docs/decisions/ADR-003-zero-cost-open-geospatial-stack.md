# ADR-003: Zero-Cost, Keyless Open Geospatial Architecture

## Status
Accepted

## Context
Civic tech projects in developing nations frequently fail post-launch due to unsustainable API billing tiers (Mapbox GL monthly active user fees, Google Maps Platform tile billing, paid weather APIs, proprietary GIS servers). To ensure FloodWatch Lanka survives indefinitely as a public good, the infrastructure must operate on completely open, public, keyless services with zero recurring API costs.

## Decision
We engineered the entire platform using open, keyless geospatial endpoints and open data:
1. **Basemap Imagery**: Esri World Imagery (ArcGIS public raster tiles, sub-meter global orthophoto composite).
2. **3D Elevation Mesh**: AWS Terrain Tiles / Mapzen Terrarium DEM (open public S3 elevation tiles, 30m resolution).
3. **Weather Radar**: RainViewer Free Open Radar API (real-time Doppler precipitation sweeps).
4. **Precipitation Telemetry**: Open-Meteo API (non-commercial open access numerical weather prediction and surface observation archive).
5. **Road & Infrastructure Vectors**: OpenStreetMap (OSM) via Geofabrik / Overpass API.
6. **Administrative Boundaries**: UN OCHA HDX (Humanitarian Data Exchange) Sri Lanka Common Operational Datasets.

## Consequences
- Zero financial barrier to entry or deployment.
- Anyone can clone the repository, run `npm install` and `npm run dev` or `python -m http.server`, and have a fully functioning crisis operations center without entering credit card details or generating API tokens.
