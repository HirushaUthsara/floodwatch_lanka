# Civic Tech Architecture Blueprint: Building Sri Lanka's Open Data Engine

**Document Reference**: `docs/06_civic_tech_architecture_blueprint.md`  
**Architectural Model**: Inspired by *Hisaab* (`adiram.me/?explore=1`), *Watchdog Sri Lanka*, and *PublicFinance.lk*  
**Status**: Production Blueprint Specification  

---

## 1. System Vision & The Hisaab Precedent

The benchmark civic project **Hisaab** (`https://adiram.me/?explore=1`) demonstrated that aggregating and geo-referencing fragmented public data fundamentally shifts the balance of civic accountability. By tracking public work allocations, contractors, budgets, and physical completion statuses down to localized postal codes and interactive map interfaces, Hisaab empowered citizens to audit tax spending in their own neighborhoods.

This architectural blueprint scales that philosophy into an island-wide, multi-sector **Civic Data & Geospatial Intelligence Platform for Sri Lanka**. The platform is designed to ingest fragmented national records (Tier 1), harmonize them against international open spatial registries (Tier 2), and enrich them with planetary Earth Observation satellite data (Tier 3), exposing the unified data through public REST/GraphQL APIs and responsive civic dashboards.

---

## 2. End-to-End System Architecture

The platform is structured into five loosely coupled, highly resilient architectural tiers:

```
+===================================================================================================+
|                                SRI LANKA CIVIC DATA PLATFORM ARCHITECTURE                         |
+===================================================================================================+
|                                                                                                   |
|  [ LAYER 1: MULTI-MODAL INGESTION & SCRAPING ENGINE ]                                             |
|  ┌─────────────────────┐   ┌─────────────────────┐   ┌─────────────────────┐   ┌────────────────┐ |
|  │ Headless Scrapers   │   │ PDF / Table Parser  │   │ STAC / Cloud Engine │   │ Public APIs    │ |
|  │ Playwright / Python │   │ pdfplumber/Camelot  │   │ Sentinel-1/2, ERA5  │   │ WB, HDX, OSM   │ |
|  └──────────┬──────────┘   └──────────┬──────────┘   └──────────┬──────────┘   └───────┬────────┘ |
|             │                         │                         │                      │          |
|             └─────────────────────────┼─────────────────────────┼──────────────────────┘          |
|                                       ▼                                                           |
|  [ LAYER 2: NORMALIZATION, GEOCODING & SPATIAL CROSSWALK ]                                        |
|  ┌──────────────────────────────────────────────────────────────────────────────────────────────┐ |
|  │ - Geocoding Engine: UN OCHA COD-AB P-Codes (Admin 1-4) + OSM Nominatim / Pelias              │ |
|  │ - Trilingual Lexicon: Sinhala / Tamil / English Fuzzy Transliteration Resolver               │ |
|  │ - Geodetic Transformer: Kandawala (EPSG:5235) / SLD99 (EPSG:5234) ──► WGS84 (EPSG:4326)     │ |
|  └────────────────────────────────────┬─────────────────────────────────────────────────────────┘ |
|                                       ▼                                                           |
|  [ LAYER 3: UNIFIED SPATIOTEMPORAL STORAGE & ANALYTICS ]                                          |
|  ┌──────────────────────────────────┐ ┌──────────────────────────────────┐ ┌───────────────────┐ |
|  │ PostgreSQL 16 + PostGIS 3.4      │ │ ClickHouse / DuckDB-Wasm         │ │ MinIO / S3 Storage│ |
|  │ (Normalized Entities, Geometries)│ │ (Fast Analytical Timeseries Aggs)│ │ (Raw PDFs, COGs)  │ |
|  └──────────────────────────────────┘ └──────────────────────────────────┘ └───────────────────┘ |
|                                       │                                                           |
|                                       ▼                                                           |
|  [ LAYER 4: PUBLIC API & SERVING GATEWAY ]                                                        |
|  ┌──────────────────────────────────┐ ┌──────────────────────────────────┐ ┌───────────────────┐ |
|  │ FastAPI REST Endpoints (JSON)    │ │ OGC Vector Tiles / STAC Proxy    │ │ GraphQL Federation│ |
|  │ (/api/v1/agriculture, /energy)   │ │ (MapLibre MVT, PMTiles Server)   │ │ (Cross-Domain Joins)│
|  └──────────────────────────────────┘ └──────────────────────────────────┘ └───────────────────┘ |
|                                       │                                                           |
|                                       ▼                                                           |
|  [ LAYER 5: CITIZEN DASHBOARD & CIVIC TOOLS UI ]                                                  |
|  ┌──────────────────────────────────────────────────────────────────────────────────────────────┐ |
|  │ Responsive Next.js / React Web App + MapLibre GL JS + Tailwind CSS                            │ |
|  │ - Hisaab-Style Multi-Sector Interactive Map Explorer (Filter by Province/District/GND)       │ |
|  │ - Citizen Action Centers: Food Price Tracker, Hospital Drug Finder, Flood Warning Radar      │ |
|  └──────────────────────────────────────────────────────────────────────────────────────────────┘ |
+===================================================================================================+
```

---

## 3. Layer Specifications

### Layer 1: Ingestion & Scraping Engine
Because government agencies do not provide official API gateways, the ingestion layer operates continuous, event-driven, and scheduled headless data harvesters:
1. **Government Portal Watchers**: Python `Playwright` workers monitor publication directories on `harti.gov.lk`, `ceb.lk`, `dmc.gov.lk`, and `documents.gov.lk`. New PDF uploads trigger hash verification (SHA-256) to prevent duplicate parsing.
2. **Automated PDF Table Extraction**:
   - For structured text PDFs (e.g., HARTI price bulletins, CEB daily dispatch summaries), the pipeline uses `pdfplumber` and `Camelot` with stream/lattice table detectors.
   - For scanned bitmap PDFs (e.g., older government gazettes, municipal balance sheets), the pipeline routes pages through `Tesseract OCR` and `PaddleOCR` trained on Sinhala, Tamil, and English scripts.
3. **Cloud Geospatial Connectors**: Scheduled workers query the Microsoft Planetary Computer STAC API and Copernicus Data Space Ecosystem (CDSE) for new Sentinel-1 and Sentinel-2 acquisitions over Sri Lanka (bounding box: $[79.5, 5.8, 81.9, 9.9]$).

### Layer 2: Normalization, Geocoding & Spatial Crosswalk
This layer eliminates semantic ambiguity and coordinate discrepancies:
1. **Administrative Boundary Crosswalk (COD-AB P-Codes)**: Every harvested record is tagged with its official UN OCHA P-Code:
   - Province (`adm1_pcode`, e.g., `LK1` Western)
   - District (`adm2_pcode`, e.g., `LK11` Colombo)
   - Divisional Secretariat (`adm3_pcode`, e.g., `LK1103` Thimbirigasyaya)
   - Grama Niladhari Division (`adm4_pcode`, e.g., `LK1103015` Havelock Town)
2. **Trilingual Fuzzy Entity Matcher**: Solves the "530 duplicate name / inconsistent transliteration" challenge identified in the HDX COD-AB survey. Uses Jaro-Winkler string similarity and phonetic Soundex algorithms to match colloquial village names across Sinhala, Tamil, and English.
3. **Geodetic Coordinate Transformation**: Automatically detects EPSG:5235 (Kandawala) or EPSG:5234 (SLD99) projections in imported survey shapefiles and reprojects geometries to WGS 84 (EPSG:4326 / EPSG:3857) via a calibrated 7-parameter Helmert transformation pipeline, eliminating 200–300 meter spatial shifts.

### Layer 3: Unified Storage & Analytical Engine
- **PostgreSQL 16 + PostGIS 3.4**: Serves as the relational ground-truth datastore. Holds spatial polygons (districts, river basins, road geometries, building footprints) and relational entities (commodity prices, hospital records, power dispatches).
- **ClickHouse / DuckDB-Wasm**: Columnar analytics engine optimized for fast temporal aggregations over millions of records (e.g., computing 40-year rainfall trends from CHIRPS or half-hourly electricity generation curves).
- **S3 / MinIO Object Storage**: Stores raw downloaded PDF bulletins, Cloud-Optimized GeoTIFFs (COGs), and pre-generated PMTiles vector archives.

### Layer 4: Public API & Serving Gateway
The platform adheres strictly to open access standards:
- **FastAPI Core REST Gateway**: Exposes clean, OpenAPI-documented JSON endpoints for each sector (e.g., `GET /api/v1/agriculture/prices/latest`, `GET /api/v1/energy/dispatch/daily`).
- **Dynamic Vector Tile Server**: Serves fast, lightweight Mapbox Vector Tiles (MVT) via `martin` or PMTiles, allowing client browsers to render hundreds of thousands of spatial features smoothly.
- **Open STAC Proxy**: Exposes a localized STAC endpoint cataloging analyzed satellite products (e.g., derived Sentinel-1 flood masks and Sentinel-2 crop NDVI maps).

### Layer 5: Citizen Dashboard & Developer UI (The Hisaab Experience)
- **Interactive Multi-Sector Map Explorer**: A responsive web frontend built with Next.js, Tailwind CSS, and MapLibre GL JS. Users can toggle layers across sectors:
  - *Agriculture*: Farmgate vs. Colombo retail price spreads by market center.
  - *Energy*: Real-time grid fuel mix and district solar hosting capacity.
  - *Disaster*: Live river gauge heights and active flood inundation polygons.
  - *Wildlife*: Verified elephant conflict incident heatmaps and electric fence statuses.
- **Mobile-First Accessibility**: Optimized for low-bandwidth 3G mobile devices across Sri Lanka, supporting Sinhala, Tamil, and English language switching.

---

## 4. Pipeline Specification: Automated PDF Extraction (HARTI Price Bulletins)

Below is the concrete Python extraction specification used to liberate static HARTI commodity price tables into machine-readable JSON/CSV records:

```python
"""
harti_price_extractor.py
Automated extraction pipeline for HARTI Food Commodities Bulletins.
Ingests multi-page static PDF bulletins, parses tabular market prices,
normalizes crop entities, and outputs structured JSON/CSV records.
"""

import pdfplumber
import re
import json
from datetime import datetime
from typing import List, Dict, Any

def extract_harti_prices(pdf_path: str) -> List[Dict[str, Any]]:
    extracted_records = []
    
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            tables = page.extract_tables({
                "vertical_strategy": "lines",
                "horizontal_strategy": "lines",
                "snap_tolerance": 3,
                "join_tolerance": 3,
            })
            
            for table in tables:
                if not table or len(table) < 2:
                    continue
                
                # Header detection: Look for standard HARTI column headers
                headers = [str(col).strip().replace("\n", " ") for col in table[0]]
                if "Commodity" not in headers[0] and "Item" not in headers[0]:
                    continue
                
                for row in table[1:]:
                    if not row or not row[0]:
                        continue
                    
                    commodity_name = row[0].strip()
                    # Clean numeric price cells
                    def parse_price(val):
                        if not val:
                            return None
                        cleaned = re.sub(r"[^\d.]", "", str(val))
                        return float(cleaned) if cleaned else None
                    
                    # Schema mapping across dedicated economic centres
                    record = {
                        "commodity": commodity_name,
                        "unit": "LKR/kg",
                        "pettah_wholesale": parse_price(row[1]) if len(row) > 1 else None,
                        "dambulla_wholesale": parse_price(row[2]) if len(row) > 2 else None,
                        "colombo_retail": parse_price(row[3]) if len(row) > 3 else None,
                        "page": page_num,
                        "extracted_at": datetime.utcnow().isoformat() + "Z"
                    }
                    extracted_records.append(record)
                    
    return extracted_records

if __name__ == "__main__":
    # Example execution pipeline
    sample_data = extract_harti_prices("sample_bulletin.pdf")
    print(f"Extracted {len(sample_data)} commodity price records.")
```

---

## 5. User Journeys

### Citizen User Journey (Smallholder Farmer in Anuradhapura)
1. **Access**: Farmer opens the platform on a low-cost Android phone over a 3G mobile browser.
2. **Localization**: Selects Sinhala language and sets their location to Anuradhapura District.
3. **Price Discovery**: Views a simple dashboard showing current wholesale tomato prices at Dambulla DEC (LKR 25/kg) vs. Pettah wholesale (LKR 95/kg) vs. Colombo retail (LKR 220/kg).
4. **Forward Signal**: Checks the Sentinel-2 vegetation health and cultivation acreage tracker for Anuradhapura, which alerts that tomato cultivation is 40% higher than last Yala season, warning of an impending market glut in 3 weeks.
5. **Action**: The farmer coordinates with their local Agrarian Service Centre to divert harvest to a solar-drying processing cooperative rather than dumping produce at rock-bottom prices.

### Developer User Journey (Civic Technologist / Researcher)
1. **API Discovery**: Visits `api.civicdata.lk/docs` and reads OpenAPI-compliant Swagger documentation.
2. **Programmatic Query**: Executes a Python query requesting historical 15-minute CEB generation mixes cross-referenced with ERA5 solar irradiance data:
   ```bash
   curl -X GET "https://api.civicdata.lk/v1/energy/generation?start=2024-01-01&end=2024-06-30&format=json"
   ```
3. **Spatial Analysis**: Downloads the PMTiles vector package containing UN OCHA P-coded Grama Niladhari boundary polygons intersected with Sentinel-1 monsoon flood inundation masks.
4. **Civic Innovation**: Builds a localized Telegram alerting bot notifying rural Grama Niladhari communities when upstream river water levels exceed flood thresholds.
