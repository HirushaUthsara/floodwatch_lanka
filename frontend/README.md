# FloodWatch Lanka: Civic Web Interface (Frontend)

Interactive, high-resolution civic web application for the **FloodWatch Lanka** empirical flood intelligence platform, focused on the **Kelani Ganga** and **Kalu Ganga** river basins in Sri Lanka. Inspired by hyper-transparent civic tech precedents such as **Hisaab** (`adiram.me/?explore=1`) and **Watchdog Sri Lanka**.

## 🚀 Key Features

1. **MapLibre GL JS WebGL Engine**:
   - High-performance, GPU-accelerated WebGL vector and raster map rendering with custom dark-navy civic-tech palette (`#070b14` / `#0a0f1d`).
   - Basemap powered by high-contrast dark tiles with zero API token requirements.

2. **Empirical Physical Evidence Layer Toggles**:
   - **Historical Flood Extents (Sentinel-1 SAR)**: Bitemporal radar ground truth for **June 4, 2024** (Southwest Monsoon peak) and **May 17, 2016** (Cyclone Roanu catastrophic crest) calibrated with Bragg wind recovery and flooded paddy double-bounce detection.
   - **Terrain Drainage Susceptibility (HAND)**: 30m Digital Elevation Model normalized to nearest synthetic stream cells. Sliced into **Tier 1 (< 1.5m extreme risk)** active floodway and **Tier 2 (1.5 - 3.0m moderate risk)** decadal buffer.
   - **Submerged Roads & Transit Corridors**: Geometric overlays of OpenStreetMap network (Tiers 1–3) in EPSG:5235 metric projection. Highlights critical national arteries (Low Level Road B240, A1 Kandy Rd, E01 Welipenna Interchange) and flashing severed bridge chokepoints.
   - **Critical Community Facilities**: Color-coded points for Hospitals/Healthcare (Red), Evacuation Camps / Schools (Emerald), Places of Worship (Amber), and Emergency Stations (Blue).
   - **Grama Niladhari Division Boundaries**: 14,022 UN OCHA HDX administrative boundaries with hover and click cards.

3. **Interactive Controls & First-Responder Tools**:
   - **Flood Event Selector / Time Scrubber**: One-click switching between June 2024 and May 2016, immediately updating map overlays, statistics, and impact delta tables.
   - **Analytics Drawer / Sidebar**: Real-time basin summary (submerged road km, severed bridges, inundated facilities, at-risk population), comparative event delta table, top impacted DSDs, severed arteries watchlist, and facility directory.
   - **Town & GND Search Bar**: Instant autocomplete and camera fly-to for towns and GNDs (Kolonnawa, Kaduwela, Kelaniya, Biyagama, Sedawatte, Wellampitiya, Kotikawatta, Angoda, Hanwella, Welipenna, Horana, etc.).
   - **Trilingual Accessibility**: Full, first-class localization across English (`EN`), Sinhala (`සිං`), and Tamil (`த`).
   - **URL State Sharing**: One-click link sharing encoding active event, basin, and language into URL query parameters (`?basin=kelani&event=june_2024&lang=en`).

4. **Zero-Backend Serverless Architecture**:
   - Bundled into pure static assets (`frontend/dist/`) ready for instant edge deployment to Cloudflare Pages, GitHub Pages, or local `python -m http.server`.
   - Zero database servers, zero API gateway fees, sub-1MB wire transfer budget.

---

## 🛠️ Quickstart

### Development Mode:
```bash
npm install
npm run dev
```

### Production Build:
```bash
npm run build
```

### Static Server Run (Zero-Backend Test):
```bash
cd dist
python -m http.server 8080
# Open http://localhost:8080
```
