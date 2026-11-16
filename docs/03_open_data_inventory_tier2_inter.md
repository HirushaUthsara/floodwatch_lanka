# Open Data Inventory: Tier 2 International Open Data Platforms

**Document Reference**: `docs/03_open_data_inventory_tier2_inter.md`  
**Requirement Addressed**: R2 (Tier 2 International Open-Data Platforms Covering Sri Lanka)  
**Status**: Completed & Verified via Live API Probes  

---

## 1. Overview of Tier 2 International Data Platforms

Tier 2 encompasses multilateral, international development, humanitarian, and open-source geospatial repositories covering Sri Lanka. 

In sharp contrast to national agencies (Tier 1), **Tier 2 international platforms exhibit the highest degrees of machine-readability, standardization, and open licensing**. Organizations such as the World Bank, UN OCHA, the Asian Development Bank, and the OpenStreetMap Foundation provide production-grade REST APIs, standardized administrative boundary P-codes down to the Grama Niladhari level, and automated daily data pipelines under clear Creative Commons (CC-BY 4.0, CC BY-IGO) and Open Database Licenses (ODbL 1.0).

These platforms serve as the indispensable architectural foundation for normalizing, geocoding, and standardizing fragmented national datasets.

---

## 2. Comprehensive Catalog of Tier 2 International Repositories

### 2.1 World Bank Open Data & Microdata Library
* **Publisher**: The World Bank Group.
* **Country Portal**: `https://data.worldbank.org/country/sri-lanka`
* **Direct REST API Endpoint**:  
  `https://api.worldbank.org/v2/country/LKA/indicator/{indicator_code}?format=json`
* **Microdata Library**: `https://microdata.worldbank.org`
* **Licensing**: **Creative Commons Attribution 4.0 International (CC-BY 4.0)**; completely open access.
* **Update Frequency**: Quarterly and Annual (World Development Indicators [WDI] pipeline).
* **Quality Score**: **5 / 5** (Gold-standard machine-readability, persistent REST API, continuous documentation, comprehensive long-term macroeconomic time series).
* **Live Network Probe Verification**:
  - Live probe executed against `https://api.worldbank.org/v2/country/LKA/indicator/SP.POP.TOTL?format=json`.
  - Returned valid JSON payload with 3 recent records: 2021 (22,156,000), 2022 (22,181,000), and 2023 (22,037,000) under last update timestamp 2026-11-11.
  - *Edge Case Handled*: Plain HTTP requests (`http://...`) return an HTTP 302 redirect (Cloudflare edge redirect) to HTTPS; client HTTP scrapers must follow redirects.
* **Key Indicators Cataloged**:
  - `NY.GDP.MKTP.CD` / `NY.GDP.PCAP.CD`: Total GDP (Current US$) and GDP per Capita.
  - `FP.CPI.TOTL.ZG`: Inflation, consumer prices (annual %).
  - `GC.DOD.TOTL.GD.ZS`: Central government debt, total (% of GDP).
  - `SH.STA.STNT.ZS`: Prevalence of stunting, height for age (% of children under 5).
  - `EG.ELC.ACCS.ZS`: Access to electricity (% of population).
* **Microdata Holdings**:
  - Sri Lanka Living Standards Surveys (HIES harmonized).
  - World Bank Enterprise Surveys (WBES) for Sri Lanka (evaluating business climate, corruption, power outage costs).
  - High-Frequency Crisis Impact Phone Surveys (2020–2023).

---

### 2.2 UN OCHA Humanitarian Data Exchange (HDX)
* **Publisher**: United Nations Office for the Coordination of Humanitarian Affairs (OCHA) / Centre for Humanitarian Data.
* **Sri Lanka Country Page**: `https://data.humdata.org/group/lka`
* **CKAN Action API Root**:  
  `https://data.humdata.org/api/3/action/package_search?q=sri+lanka`
* **Common Operational Datasets - Administrative Boundaries (COD-AB)**:  
  `https://data.humdata.org/dataset/cod-ab-lka`
* **Licensing**: **Creative Commons Attribution for Intergovernmental Organisations (CC BY-IGO)**; open for humanitarian and public use.
* **Update Frequency**: Continuous (163 active datasets indexed for Sri Lanka).
* **Quality Score**: **5 / 5** (The definitive geospatial reference for Sri Lanka; provides standardized P-coded administrative polygons).
* **The 4 Administrative Tiers of Sri Lanka (`cod-ab-lka`)**:
  - **Admin 1**: 9 Provinces (Western, Central, Southern, Northern, Eastern, North Western, North Central, Uva, Sabaragamuwa).
  - **Admin 2**: 25 Districts (Colombo, Gampaha, Kalutara, Kandy, Matale, Nuwara Eliya, Galle, Matara, Hambantota, Jaffna, Kilinochchi, Mannar, Vavuniya, Mullaitivu, Batticaloa, Ampara, Trincomalee, Kurunegala, Puttalam, Anuradhapura, Polonnaruwa, Badulla, Monaragala, Ratnapura, Kegalle).
  - **Admin 3**: 339 Divisional Secretariat Divisions (DSDs).
  - **Admin 4**: 14,043 Grama Niladhari Divisions (GNDs)—the lowest official administrative boundary.
* **Available Data Formats**:
  - ESRI File Geodatabase (`.gdb`)
  - Shapefile (`.shp.zip`)
  - GeoJSON
  - Standardized Excel tabular crosswalk (`lka_admin_boundaries.xlsx`, 3.53 MB).
* **Observed Edge Cases & Caveats**:
  - *Admin 4 Phonetic Discrepancies*: The official UN OCHA metadata explicitly warns of 530 Admin 4 (GND) features where identical English names represent distinct administrative units due to conflicting Sinhala transliterations.
  - *Missing English Labels*: 65 Admin 4 features lack English names entirely in legacy census tables, requiring fallback to Sinhala text or strict reliance on the persistent P-code (`adm4_pcode`).

---

### 2.3 UN FAO / FAOSTAT
* **Publisher**: Food and Agriculture Organization of the United Nations (UN FAO).
* **Sri Lanka Profile**: `https://www.fao.org/faostat/en/#country/38`
* **Bulk Data Downloads**: `https://www.fao.org/faostat/en/#data`
* **Access Mechanism**: Bulk CSV zip archives, web data query interface, Python/R clients.
* **Licensing**: **Creative Commons Attribution-NonCommercial-ShareAlike 3.0 IGO (CC BY-NC-SA 3.0 IGO)**.
* **Update Frequency**: Annual (continuous updates covering time series from 1961 to present).
* **Quality Score**: **4 / 5** (Exceptional longitudinal consistency; harmonized agricultural metrics across 6 decades; bulk CSV approach is preferred over legacy REST APIs).
* **Core Domains & Domain Codes**:
  - `QCL` (Crops and Livestock Products): Annual harvest acreages, yields (hg/ha), and production tonnage for paddy rice, tea, rubber, coconuts, sugarcane, maize, and cassava.
  - `FBS` (Food Balance Sheets): Domestic food supply, caloric intake per capita, export/import dependencies, and post-harvest food waste.
  - `RFN` / `RPN` (Fertilizers & Pesticides): Agricultural chemical consumption, nitrogen/phosphate/potash application rates (critical for analyzing the 2021 import shock).
  - `RL` (Land Use): Arable land, permanent crops, forest cover, and irrigated agricultural land.
* **Observed Technical Caveat**:
  - The legacy FAOSTAT REST API (`fenixservices.fao.org/faostat/api/v1/`) frequently suffers from high latency and connection timeouts under load. System pipelines should ingest the bulk zipped CSV files directly from the `#data` portal.

---

### 2.4 Asian Development Bank (ADB) Data Library
* **Publisher**: Asian Development Bank (ADB).
* **Data Library Root**: `https://data.adb.org`
* **Sri Lanka Profile**: `https://www.adb.org/countries/sri-lanka/data`
* **CKAN API Endpoint**:  
  `https://data.adb.org/api/3/action/package_search?q=sri+lanka`
* **Access Mechanism**: CKAN REST API, downloadable Excel (`.xlsx`), CSV, and SDMX feeds.
* **Licensing**: **CC BY 3.0 IGO** / Open Data Commons Attribution License (ODC-By).
* **Update Frequency**: Annual (Key Indicators), Continuous (Project procurement and loan disbursements).
* **Quality Score**: **4 / 5** (High institutional credibility; 30+ year continuous macroeconomic and development metrics; project loan files).
* **Core Datasets**:
  - *Key Indicators Database (KIDB)*: Long-term statistical time series for Sri Lanka covering national accounts, balance of payments, government finance, population, poverty, and Millennium/Sustainable Development Goals (MDGs/SDGs).
  - *ADB Sovereign Project Portfolio*: Loan disbursements, procurement contract awards, project progress ratings, and environmental impact assessments across Sri Lankan road corridors, power transmission expansions, and urban water networks.

---

### 2.5 OpenStreetMap (OSM) / Geofabrik / HOT
* **Publisher**: OpenStreetMap Foundation / Geofabrik GmbH / Humanitarian OpenStreetMap Team (HOT).
* **Geofabrik Regional Portal**: `https://download.geofabrik.de/asia/sri-lanka.html`
* **Direct Daily PBF Endpoint**:  
  `https://download.geofabrik.de/asia/sri-lanka-latest.osm.pbf`
* **HOT Export Tool**: `https://export.hotosm.org`
* **Overpass API Endpoint**: `https://overpass-api.de/api/interpreter`
* **Licensing**: **Open Data Commons Open Database License (ODbL 1.0)**; Attribution required (© OpenStreetMap contributors).
* **Update Frequency**: Real-time (minutely edits by civic mapping community), Daily (Geofabrik PBF extracts).
* **Quality Score**: **5 / 5** (The most complete, fine-grained vector spatial dataset of Sri Lanka in existence; entirely free and open).
* **Live Network Probe Verification**:
  - Live probe against `https://download.geofabrik.de/asia/sri-lanka-latest.osm.pbf` confirmed an HTTP 307 Temporary Redirect to the date-stamped archive (e.g., `sri-lanka-261114.osm.pbf`).
  - Total uncompressed binary size verified at **144,638,707 bytes** (~144.6 MB).
* **Key Spatial Features Cataloged**:
  - *Transportation*: Complete national road network (highways, primary, secondary, tertiary, residential, tracks), railway lines, train stations, level crossings, bus stands, and ferry routes.
  - *Civic Infrastructure*: Building footprints, schools, universities, state hospitals, rural dispensaries, pharmacies, police stations, fuel stations, and religious places of worship.
  - *Hydrology*: River lines, streams, canals, irrigation reservoirs (*wewas*), and coastline geometry.
  - *Power Infrastructure*: High-voltage transmission lines (`power=line`), pylons (`power=tower`), and electrical substations (`power=substation`).

---

### 2.6 WHO Global Health Observatory (GHO)
* **Publisher**: World Health Organization (WHO).
* **Sri Lanka Country Portal**:  
  `https://www.who.int/data/gho/data/countries/country-details/GHO/sri-lanka`
* **OData REST API Root**:  
  `https://ghoapi.azureedge.net/api/`
* **Query Syntax Example**:  
  `https://ghoapi.azureedge.net/api/WHOSIS_000001?$filter=SpatialDim eq 'LKA'`
* **Access Mechanism**: OData-compliant REST API (JSON), downloadable CSV indicators, web query portal.
* **Licensing**: **Open Access / WHO Data Sharing Policy** (reproduction permitted with attribution).
* **Update Frequency**: Annual / Periodic indicator updates.
* **Quality Score**: **4 / 5** (Epidemiologically rigorous; internationally harmonized health metrics; API occasionally throttles, web CSV serves as reliable fallback).
* **Observed Edge Case**:
  - Live probe against `ghoapi.azureedge.net/api/` exhibited an intermittent HTTP 504 Gateway Timeout on Azure Front Door. Applications must implement retry loops with exponential backoff or fall back to the bulk CSV downloads available on the WHO portal.
* **Core Indicators**:
  - Maternal Mortality Ratio (MMR per 100,000 live births).
  - Infant & Under-5 Mortality Rate (IMR/U5MR per 1,000 live births).
  - Non-Communicable Disease (NCD) premature mortality probability (cardiovascular, cancer, diabetes, chronic respiratory).
  - Suicide mortality rate (historically significant in rural Sri Lanka).
  - Health workforce density (physicians, nursing and midwifery personnel per 10,000 population).

---

### 2.7 UNICEF Data Warehouse (Sri Lanka)
* **Publisher**: UNICEF Data and Analytics Division.
* **Sri Lanka Profile**: `https://data.unicef.org/country/lka/`
* **Access Mechanism**: Interactive web country dashboard, structured Excel/CSV downloads, SDMX REST API.
* **Licensing**: **Open Access / Creative Commons Attribution 4.0 International (CC-BY 4.0)**.
* **Update Frequency**: Periodic / Multi-year survey cycles (harmonized with national MICS surveys).
* **Quality Score**: **4 / 5** (High demographic integrity; critical disaggregations by wealth quintile, province, and urban/rural sector).
* **Core Datasets**:
  - *Child Nutrition*: Moderate and severe child wasting (weight-for-height) and stunting (height-for-age), vital for tracking the nutritional fallout of the 2022–2024 economic crisis.
  - *Water, Sanitation, and Hygiene (WASH)*: Percentage of population using safely managed drinking water and basic sanitation facilities.
  - *Multiple Indicator Cluster Surveys (MICS)*: Microdata modules evaluating early childhood education, child labor, and maternal health.

---

## 3. Tier 2 Platform Summary & API Syntax Matrix

| Platform Name | Host Organization | Primary Access URL / API Syntax | Data Formats | License | Quality Score | Observed Edge Case / Protocol Caveat |
|---|---|---|---|---|---|---|
| **World Bank Open Data** | World Bank | `https://api.worldbank.org/v2/country/LKA/indicator/{ID}?format=json` | JSON, XML, CSV | CC-BY 4.0 | 5 | Plain HTTP returns 302 redirect to HTTPS; follow redirects. |
| **UN OCHA HDX** | UN OCHA / FISS | `https://data.humdata.org/api/3/action/package_search?q=sri+lanka` | GeoJSON, SHP, GDB, XLSX | CC BY-IGO | 5 | 530 Admin 4 features have duplicate English names with distinct Sinhala spellings. |
| **FAOSTAT** | UN FAO | `https://www.fao.org/faostat/en/#data` (Country Code: 38) | Bulk CSV (ZIP) | CC BY-NC-SA 3.0 IGO | 4 | Legacy REST API has timeout issues; use bulk CSV archives. |
| **ADB Data Library** | ADB | `https://data.adb.org/api/3/action/package_search?q=sri+lanka` | XLSX, CSV, SDMX | CC BY 3.0 IGO | 4 | SDMX queries require structured statistical XML parsers. |
| **OpenStreetMap** | OSM / Geofabrik | `https://download.geofabrik.de/asia/sri-lanka-latest.osm.pbf` | PBF, SHP, Overpass API | ODbL 1.0 | 5 | Direct URL returns 307 redirect to daily dated 144.6 MB file. |
| **WHO GHO** | WHO | `https://ghoapi.azureedge.net/api/{Indicator}?$filter=SpatialDim eq 'LKA'` | JSON (OData), CSV | Open Access | 4 | Azure gateway 504 timeouts observed; implement retry or CSV fallback. |
| **UNICEF Data** | UNICEF | `https://data.unicef.org/country/lka/` | XLSX, CSV, SDMX | CC-BY 4.0 | 4 | Raw MICS microdata requires dedicated research registration. |
