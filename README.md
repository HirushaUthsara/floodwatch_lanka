# FloodWatch Lanka | ශ්‍රී ලංකා ගංවතුර විමසුම

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Tests: 120/120 Passing](https://img.shields.io/badge/Tests-120%2F120%20Passing-brightgreen.svg)](#automated-testing--verification)
[![TypeScript: Strict](https://img.shields.io/badge/TypeScript-Strict%20Clean-blue.svg)](frontend/)
[![Satellite: Sentinel--1 SAR](https://img.shields.io/badge/Satellite-Copernicus%20Sentinel--1%20SAR-orange.svg)](docs/decisions/ADR-001-sentinel1-cband-sar-vs-optical.md)
[![Elevation: 30m SRTM DEM](https://img.shields.io/badge/Elevation-30m%20SRTM%20DEM-emerald.svg)](docs/decisions/ADR-002-30m-hand-model-vs-2d-shallow-water-equations.md)
[![Zero-Cost: Keyless Endpoints](https://img.shields.io/badge/Zero--Cost-Keyless%20Open%20Data-purple.svg)](docs/decisions/ADR-003-zero-cost-open-geospatial-stack.md)

**FloodWatch Lanka** is an open-source civic tech platform providing a **photorealistic "God's Eye" 3D crisis operations center** for real-time flood monitoring, satellite radar intelligence, and terrain inundation modeling across the **Kelani Ganga** and **Kalu Ganga** river basins in Sri Lanka.

Inspired by *Hisaab* (`adiram.me/?explore=1`), FloodWatch Lanka bridges the critical gap between raw hydrometric bulletins, all-weather spaceborne radar, and citizen evacuation safety—operating on a **100% open, zero-cost, keyless geospatial stack**.

---

## 🌟 Key Features

### 1. Photorealistic "God's Eye" 3D Satellite Terrain
* **Sub-Meter Satellite Orthophotos**: High-resolution optical satellite textures via Esri World Imagery with seamless oversampling up to zoom level 20.
* **True 3D Elevation Mesh**: AWS Terrarium 30m Digital Elevation Model (SRTM spaceborne radar) rendered at $1.8\times$ elevation exaggeration.
* **Dynamic Hillshading**: Highlighting river valleys, mountain ridges, and alluvial chokepoints with directional solar relief.
* **Fluid Viewport Synchronization**: Native browser `ResizeObserver` bound to MapLibre WebGL canvas for zero-distortion transitions during drawer toggling and window resizing.

### 2. Living Water Dynamics & Inundation Animation
* **GPU-Accelerated Wave Sheen**: A continuous sinusoidal animation loop modulating water surface sheen opacity ($0.25$ to $0.50$) and edge wave contour pulses ($0.60$ to $1.0$).
* **Multi-Layer Depth Rendering**: Deep cobalt river channels (`#005f73`), translucent cyan surface sheens (`#0a9396`), and crisp meniscus contour boundaries (`#e0fbfc`).

### 3. Real-Time Hydrometric Telemetry & Catchment Coupler
* **11 Department of Irrigation Stations**: Monitoring Nagalagam Street (Colombo Modara), Hanwella, Glencourse (Avissawella), Holombuwa, Kitulgala, Deraniyagala, Ratnapura, Ellagawa, Putupaula, Magura, and Kalutara.
* **Visual Vertical River Depth Gauge Meters**: Staff-gauge graduation markings, threshold indicators (Alert, Minor Flood, Major Flood), flow status badges, rate of rise (cm/h), and animated 24-hour hydrographs.
* **Physical Rainfall Coupling**: Live Open-Meteo precipitation directly drives upper-catchment swelling and physical wave routing delays (0h at Kitulgala to 12h at Nagalagam Street).

### 4. Real-Time Weather Radar & Sentinel-1 Satellite Orbit HUD
* **Live Doppler Weather Radar**: 10-minute real-time precipitation sweeps from RainViewer API across Sri Lanka's airspace.
* **Sentinel-1 Orbit Ephemeris**: Live countdown timer to the next Copernicus C-band radar imaging pass over Sri Lanka (Track 19 morning descending and Track 27 evening ascending).
* **Swath Deconfliction**: Faint dashed orbital ground tracks ($0.05$ opacity) preventing confusion between satellite footprints and floodwaters.

### 5. Dynamic 30m HAND Stage Simulator & Road Severance
* **Zero-Latency Inundation**: Interactive slider from $+0.0\text{m}$ (Normal) to $+5.5\text{m}$ (Critical Crest) predicting water expanse.
* **Geodetic Road & Bridge Severance**: Calculated in **EPSG:5235 (Sri Lanka SLD99)**, evaluating highway closures (A1 Kandy Rd, B214 Low Level Rd) and key bridge crossings (New Kelani, Sedawatte, Kaduwela, Hanwella).

### 6. Novel Visitor Experience & 1-Click Town Jump Chips
* **Live Basin Status Banner**: High-contrast, plain-language situation summary at the top of the analytics drawer.
* **First-Time Visitor Guide**: Interactive 3-step modal walkthrough explaining live gauges, satellite layers, and the stage simulator.
* **Quick Town Jump Chips**: 1-click camera flight to `[ 📍 Colombo ]`, `[ 📍 Sedawatte ]`, `[ 📍 Hanwella ]`, `[ 📍 Avissawella ]`, `[ 📍 Kalutara ]`, and `[ 📍 Ratnapura ]`.
* **Trilingual Accessibility**: Fully localized across English (EN), Sinhala (සි), and Tamil (த).

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    subgraph Data_Sources ["Open Data & Telemetry Sources"]
        S1["Copernicus Sentinel-1<br/>C-Band SAR GRD"]
        DEM["NASA SRTM 30m<br/>Terrarium DEM Tiles"]
        ESRI["Esri World Imagery<br/>Sub-meter Orthophotos"]
        RAIN["RainViewer API<br/>Live Weather Radar"]
        METEO["Open-Meteo API<br/>Catchment Rainfall"]
        IRR["Department of Irrigation<br/>Surveyed Gauge Thresholds"]
        OSM["OpenStreetMap (OSM)<br/>Roads & Bridges Graph"]
    end

    subgraph Core_Engine ["Backend Processing Pipeline (Python)"]
        LEE["Refined Lee Speckle Filter<br/>7x7 Directional Window"]
        ASH["Ashman's D Bimodal Test<br/>& Otsu Threshold Clamping"]
        HAND["30m HAND Model<br/>Drainage Normalization"]
        SEV["EPSG:5235 Geodetic Engine<br/>Road & Bridge Severance"]
        HYDRO["Hydrodynamic Coupler<br/>Rainfall & Crest Delay"]
    end

    subgraph Operations_Center ["God's Eye Crisis Operations Center (Frontend)"]
        WEBGL["MapLibre GL JS 3D Engine<br/>1.8x DEM Mesh & Hillshading"]
        SHIMMER["GPU Water Dynamics<br/>Sinusoidal Sheen & Waves"]
        GAUGES["Vertical Staff Gauges<br/>Liquid Column & 24h Hydrograph"]
        RESIZE["Native ResizeObserver<br/>Fluid Viewport Adaptation"]
        SIM["Dynamic River Stage Slider<br/>0.0m to +5.5m Simulation"]
    end

    S1 --> LEE --> ASH --> HAND
    DEM --> HAND
    OSM --> SEV
    HAND --> SEV
    METEO --> HYDRO
    IRR --> HYDRO
    
    ESRI --> WEBGL
    DEM --> WEBGL
    RAIN --> WEBGL
    HAND --> WEBGL
    SEV --> WEBGL
    HYDRO --> GAUGES
    SHIMMER --> WEBGL
    RESIZE --> WEBGL
    SIM --> WEBGL
```

---

## 📂 Repository Structure

```
floodwatch_lanka/
├── data/
│   ├── live/                # Live river gauges, weather, and dynamic stage GeoJSONs
│   ├── processed/           # Historical Sentinel-1 flood extents (June 2024, May 2016)
│   └── output/              # Zonal statistics and severance summaries
├── docs/
│   ├── architecture/        # Detailed architecture and geodetic specs
│   ├── decisions/           # Architecture Decision Records (ADR-001 to ADR-006)
│   ├── journey/             # Technical Journey and Engineering Know-How narrative
│   └── presentation/        # Project Plan presentation slides and PPTX
├── frontend/
│   ├── public/data/         # Static GeoJSON and telemetry assets
│   ├── src/
│   │   ├── components/      # MapComponent, AnalyticsDrawer, LiveGaugeCard, GuideModal
│   │   ├── types/           # Strict TypeScript schemas
│   │   └── App.tsx          # Root application and data normalization layer
│   ├── dist/                # Production-ready compiled SPA bundle
│   └── package.json         # React 18, Vite 6, Tailwind, MapLibre GL
├── scripts/                 # Ingestion utilities and live telemetry daemons
├── src/
│   ├── core/                # SAR speckle filtering, Otsu thresholding, HAND calculator
│   ├── ingestion/           # Live river gauges, weather feeds, and orbit tracker
│   └── exposure/            # Geodetic road severance and bridge hazard classification
├── tests/                   # 120 automated test suites (pytest)
├── requirements.txt         # Core Python dependencies
├── LICENSE                  # MIT License
└── README.md                # Project documentation
```

---

## 🛠️ Quickstart Guide

### Prerequisites
* **Node.js** v18+ and **npm**
* **Python** 3.10+ (with `pip`)
* **Git**

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/floodwatch_lanka.git
cd floodwatch_lanka
```

### 2. Run the Static Crisis Center (Zero Build Time)
The compiled production bundle is pre-built in `frontend/dist/`. You can serve it immediately:
```bash
cd frontend
python -m http.server 8085 --directory dist
```
Open **[http://localhost:8085](http://localhost:8085)** in your browser.

### 3. Frontend Development
```bash
cd frontend
npm install
npm run dev
```

### 4. Backend & Telemetry Ingestion
```bash
# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\Activate

# Install dependencies
pip install -r requirements.txt

# Run telemetry ingestion
python src/ingestion/live_river_gauges.py
python src/ingestion/live_weather_feed.py
python src/ingestion/orbit_tracker.py
```

---

## 🧪 Automated Testing & Verification

The platform includes **120 automated test suites** covering SAR physics, geodetic precision, numerical stability, live feeds, and bundle integrity:

```bash
# Run the complete test suite
python -m pytest tests/ -v
```

### Test Coverage Highlights
* **Refined Lee Speckle Filter**: >60% variance suppression on homogeneous water surfaces while preserving sharp riparian boundaries (`test_speckle_filter.py`).
* **Ashman's D Bimodal Separation**: Mathematical validation of bimodal distribution separation ($D \ge 2.0$) and dry-ground false-positive rejection (`test_bimodal_threshold.py`).
* **Radar Physical Scattering**: Specular open-water backscatter, Bragg wind recovery via cross-pol VH ($< -24\text{ dB}$), and flooded paddy double-bounce (`test_sar_processor.py`).
* **SLD99 Geodetic Invariance**: Evaluated in EPSG:5235 for sub-meter road severance accuracy (`test_exposure_engine.py`).
* **Live Feed Integrity**: Telemetry monotonicity, unit conversion fidelity (meters $\leftrightarrow$ feet), and 24h hydrograph continuity (`test_qa_live_core.py`).

---

## 📜 Architecture Decision Records (ADRs)

Key architectural choices are formally documented under [docs/decisions/](docs/decisions/):
* **[ADR-001: Sentinel-1 C-Band SAR Over Optical Imagery](docs/decisions/ADR-001-sentinel1-cband-sar-vs-optical.md)**
* **[ADR-002: 30m HAND Topography vs. 2D Hydrodynamic Solvers](docs/decisions/ADR-002-30m-hand-model-vs-2d-shallow-water-equations.md)**
* **[ADR-003: Zero-Cost, Keyless Open Geospatial Stack](docs/decisions/ADR-003-zero-cost-open-geospatial-stack.md)**
* **[ADR-004: MapLibre GL 3D Terrain vs. Cesium.js](docs/decisions/ADR-004-maplibre-3d-dem-vs-cesium-threejs.md)**
* **[ADR-005: Physical Catchment Coupling with Open-Meteo](docs/decisions/ADR-005-real-time-hydrograph-coupling-with-open-meteo.md)**
* **[ADR-006: WebGL Viewport Synchronization & GPU Water Shimmer](docs/decisions/ADR-006-resizeobserver-and-gpu-water-shimmer.md)**

For the full narrative of inception, discovery, debugging breakthroughs, and operational lessons, read **[The Technical Journey & Know-How Log](docs/journey/technical_journey_and_know_how.md)**.

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:
1. Fork the repository and create your feature branch: `git checkout -b feature/amazing-feature`.
2. Ensure all tests pass: `python -m pytest tests/` and `cd frontend && npm run build`.
3. Commit your changes using conventional commit messages: `git commit -m 'feat(radar): add new polarimetric ratio filter'`.
4. Push to the branch and open a Pull Request.

---

## 📄 License & Civic Commitment

Distributed under the **MIT License**. See `LICENSE` for details.

FloodWatch Lanka is dedicated to the resilient communities of the Kelani and Kalu river basins, emergency first-responders, and open-source civic technologists across Sri Lanka.
