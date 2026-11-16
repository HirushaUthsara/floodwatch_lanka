# Open Data Inventory: Tier 3 Earth Observation, Satellite & Technical Data Sources

**Document Reference**: `docs/04_open_data_inventory_tier3_eo_tech.md`  
**Requirement Addressed**: R2 (Tier 3 Earth Observation, Satellite, and Technical Data Sources)  
**Status**: Completed & Verified with STAC & GEE Endpoints  

---

## 1. Technical Context & Sri Lanka's Physical Geography

Sri Lanka occupies an island area of 65,610 km² in the northern Indian Ocean (latitudes 5°55' to 9°50'N, longitudes 79°42' to 81°53'E). The island's terrain features a central mountainous plateau rising to 2,524 meters (Pidurutalagala, Adam's Peak, Knuckles Range) encircled by extensive coastal plains. The island is governed by a bimodal monsoon regime:
- **South-West Monsoon (Yala / May to September)**: Generates heavy orographic rainfall (>2,500 mm annually) across the "Wet Zone" (Western, Sabaragamuwa, Southern, and parts of Central provinces), triggering recurrent riverine floods in the Kelani, Kalu, Gin, Nilwala, and Attanagalu Oya basins, and severe landslides in Rathnapura, Kegalle, and Nuwara Eliya.
- **North-East Monsoon (Maha / December to February)**: Deposits rainfall across the northern and eastern plains ("Dry Zone"), replenishing the ancient cascade tank (*wewa*) systems and major irrigation reservoirs that sustain national paddy cultivation.
- **Inter-monsoonal Seasons (March–April & October–November)**: Convective thunderstorms and tropical depressions in the Bay of Bengal, frequently causing urban flash floods in Colombo and Gampaha.

While national line agencies often withhold or delay data distribution in static PDFs, **global Earth observation constellations, atmospheric reanalyses, and maritime telemetry networks continuously scan Sri Lanka**. Because these platforms provide open, standardized, analysis-ready data at zero marginal cost, they constitute an immense unlocked lever for civic intelligence and public policy.

---

## 2. Category A: Copernicus Sentinel Constellations (ESA / European Commission)

### 2.1 Sentinel-1 SAR (Synthetic Aperture Radar)
* **Sensor & Mode**: C-band Synthetic Aperture Radar (5.405 GHz), dual-polarization (VV + VH in Interferometric Wide / IW mode).
* **Spatial Resolution**: 10 meters (IW Ground Range Detected - GRD).
* **Temporal Revisit**: 12 days per satellite (Sentinel-1A operational; Sentinel-1C launched late 2024 to restore 6-day constellation revisit).
* **Data Publisher**: European Space Agency (ESA) under the European Union Copernicus Programme.
* **Licensing**: **Copernicus Open Access Policy** (Full, free, and open access; CC-BY 4.0 equivalent).
* **Key Civic Utility for Sri Lanka**:
  - **Cloud-Penetrating Monsoon Flood Inundation**: Optical satellites face >85% cloud occlusion during monsoon flood peaks. Sentinel-1 microwave radar penetrates thick monsoon cloud decks and heavy precipitation, detecting specular reflection from open water surfaces to provide near-real-time flood extent maps in the Kelani and Kalu basins.
* **Access Mechanisms & Endpoints**:
  - *CDSE STAC API*: `https://stac.dataspace.copernicus.eu/v1/collections/SENTINEL-1`
  - *Microsoft Planetary Computer*: `https://planetarycomputer.microsoft.com/api/stac/v1`, collection `sentinel-1-grd` and radiometrically terrain-corrected `sentinel-1-rtc`
  - *Google Earth Engine (GEE)*: ImageCollection ID `COPERNICUS/S1_GRD` (pre-processed to backscatter coefficient $\sigma^0$ in dB)
  - *AWS Open Data*: `s3://sentinel-s1-l1c/` and Element 84 open SAR archives.
* **Observed Edge Cases & Mitigations**:
  - *Mountain Radar Layover/Shadow*: In steep terrain (Knuckles, Adam's Peak), radar shadows produce false low-backscatter values mimicking water. **Mitigation**: Apply a Copernicus DEM 30m slope mask, discarding pixels with slopes $>5^\circ$.
  - *Smooth Dry Surfaces*: Flat asphalt runways (Katunayake Airport) and dry sands mimic calm water. **Mitigation**: Mask out permanent infrastructure using OpenStreetMap road/runway vectors.

---

### 2.2 Sentinel-2 MSI (MultiSpectral Instrument)
* **Sensor & Spectral Bands**: 13 bands spanning Visible (Blue 490nm, Green 560nm, Red 665nm), Red Edge (705nm, 740nm, 783nm), Near-Infrared (NIR 842nm, Narrow NIR 865nm), and Shortwave Infrared (SWIR 1610nm, 2190nm).
* **Spatial Resolution**: 10m (B2, B3, B4, B8); 20m (B5, B6, B7, B8A, B11, B12); 60m (B1, B9, B10).
* **Temporal Revisit**: 5-day constellation revisit at equator (Sentinel-2A, 2B, and 2C).
* **Data Publisher**: ESA / European Commission.
* **Licensing**: Copernicus Open Access Policy.
* **Key Civic Utility for Sri Lanka**:
  - **Agricultural Phenology & Yield Forecasting**: Derivation of Normalized Difference Vegetation Index (NDVI), Normalized Difference Red Edge (NDRE), and Modified NDWI (MNDWI) to track paddy growth cycles across Maha and Yala seasons and monitor water storage in 14,000+ Dry Zone cascade irrigation tanks.
  - **Forest Encroachment**: Detects canopy loss and illegal clearing along Sinharaja rainforest buffer zones.
* **Access Mechanisms & Endpoints**:
  - *CDSE STAC API*: `https://stac.dataspace.copernicus.eu/v1/collections/SENTINEL-2`
  - *Microsoft Planetary Computer*: Collection `sentinel-2-l2a` (Cloud-Optimized GeoTIFFs)
  - *Google Earth Engine*: `COPERNICUS/S2_SR_HARMONIZED` (Atmospherically corrected surface reflectance)
  - *AWS Open Data*: `s3://sentinel-cogs` (Element 84 Earth Search STAC: `https://earth-search.aws.element84.com/v1`)
* **Calibration & Quality**: Atmospherically corrected using Sen2Cor; includes a 20m Scene Classification Layer (SCL) to automate cloud, cirrus, and shadow masking.

---

### 2.3 Sentinel-5P TROPOMI (Tropospheric Monitoring Instrument)
* **Sensor**: Hyperspectral spectrometer scanning Ultraviolet, Visible, NIR, and SWIR (270–2385 nm).
* **Spatial Resolution**: 3.5 km × 5.5 km at nadir.
* **Temporal Revisit**: Daily global coverage (13:30 local solar time ascending node).
* **Data Publisher**: ESA / Netherlands Space Office (NSO) / Copernicus.
* **Licensing**: Copernicus Open Access Policy.
* **Key Civic Utility for Sri Lanka**:
  - **Urban Congestion & Industrial Emissions**: Monitors tropospheric columns of Nitrogen Dioxide ($NO_2$), Sulfur Dioxide ($SO_2$), Carbon Monoxide ($CO$), Methane ($CH_4$), Formaldehyde ($HCHO$), and Aerosol Index (AI). Maps emissions from the 900MW Lakvijaya coal plant (Norochcholai), vehicular congestion over Colombo, and bunker fuel emissions along the southern shipping corridor.
* **Access Mechanisms & Endpoints**:
  - *Google Earth Engine*:
    - $NO_2$: `COPERNICUS/S5P/OFFL/L3_NO2` / `COPERNICUS/S5P/NRTI/L3_NO2`
    - $SO_2$: `COPERNICUS/S5P/OFFL/L3_SO2`
    - $CO$: `COPERNICUS/S5P/OFFL/L3_CO`
    - Aerosol Index: `COPERNICUS/S5P/OFFL/L3_AER_AI`
  - *Microsoft Planetary Computer*: `sentinel-5p-l2-netcdf`
* **Quality Filtering**: Screen via the `qa_value` quality flag ($qa\_value > 0.75$ recommended for $NO_2$ to eliminate cloud-contaminated noise).

---

### 2.4 Sentinel-3 OLCI & SLSTR
* **Sensors**: Ocean and Land Colour Instrument (OLCI, 21 bands, 300m) and Sea and Land Surface Temperature Radiometer (SLSTR, 500m optical, 1 km thermal).
* **Temporal Revisit**: <2 days revisit.
* **Key Civic Utility**: Coastal water quality, turbidity, chlorophyll-a concentration, and thermal discharge monitoring along the Colombo Port City, Negombo Lagoon, and Gulf of Mannar coastlines.
* **Endpoints**: CDSE STAC (`SENTINEL-3`), GEE (`COPERNICUS/S3/OLCI`).

---

## 3. Category B: NASA & USGS Earth Observation Missions

### 3.1 Landsat 8 & Landsat 9 (OLI/TIRS & OLI-2/TIRS-2)
* **Sensor Payload**: Operational Land Imager (OLI) and Thermal Infrared Sensor (TIRS).
* **Spatial Resolution**: 30m multispectral; 15m panchromatic; 100m thermal resampled to 30m.
* **Temporal Revisit**: 8 days combined (Landsat 8 and 9 offset on 16-day repeat orbits).
* **Data Publisher**: United States Geological Survey (USGS) and NASA.
* **Licensing**: **Public Domain** (USGS Open Data Policy).
* **Key Civic Utility for Sri Lanka**:
  - **50-Year Longitudinal LULC Analysis**: Continuous historical archive dating back to Landsat 1 (1972), enabling multi-decadal studies of urban sprawl in the Western Province, coastal erosion, wetland reclamation, and deforestation in wet-zone reserves.
* **Access Mechanisms & Endpoints**:
  - *USGS Landsat STAC API*: `https://landsatlook.usgs.gov/stac-server` (`landsat-c2l2-sr` surface reflectance, `landsat-c2l2-st` surface temperature)
  - *Microsoft Planetary Computer*: Collection `landsat-c2-l2`
  - *Google Earth Engine*: `LANDSAT/LC09/C02/T1_L2` and `LANDSAT/LC08/C02/T1_L2`
  - *AWS Open Data*: `s3://usgs-landsat` (direct Cloud-Optimized GeoTIFFs).

---

### 3.2 MODIS (Terra & Aqua - MOD/MYD)
* **Sensors**: Moderate Resolution Imaging Spectroradiometer on NASA Terra (morning) and Aqua (afternoon).
* **Spatial Resolution**: 250m (Bands 1-2 Red/NIR), 500m (Bands 3-7), 1000m (thermal).
* **Temporal Revisit**: Daily to twice-daily (unbroken time series since 2000).
* **Licensing**: Public Domain.
* **Key Civic Products & GEE Endpoints**:
  - `MODIS/061/MOD13Q1`: 250m 16-day NDVI/EVI vegetation composites.
  - `MODIS/061/MOD14A1`: Daily 1 km thermal anomalies and active fire mask.
  - `MODIS/061/MOD11A1`: Daily 1 km Land Surface Temperature (LST).

---

### 3.3 VIIRS (Visible Infrared Imaging Radiometer Suite)
* **Platform**: Suomi-NPP, NOAA-20, NOAA-21.
* **Sensor Capabilities**: Optical/infrared radiometer featuring high-sensitivity Day-Night Band (DNB) for nocturnal low-light measurements.
* **Licensing**: Public Domain (NASA/NOAA).
* **Key Civic Utility for Sri Lanka**:
  1. **Active Forest Fires / Slash-and-Burn (*Chena*)**: 375m active thermal fire detections available within ~3 hours via NASA FIRMS, crucial for spotting illegal forest clearances in national parks (Wilpattu, Wasgamuwa).
  2. **Economic Contraction & Power Blackout Tracking**: NASA Black Marble (`VNP46A1` / `VNP46A2`) captures nocturnal luminosity at 500m. During the 2022 economic crisis, VIIRS DNB data documented island-wide nocturnal luminosity declines of up to 40% during scheduled 13-hour rolling power cuts.
* **Access Mechanisms & Endpoints**:
  - *NASA FIRMS API*: `https://firms.modaps.eosdis.nasa.gov/api/` (Active fire GeoJSON/CSV)
  - *Google Earth Engine*: `NOAA/VIIRS/DNB/MONTHLY_V1/VCMCFG` (Nighttime lights) and `FIRMS` (Active fires).

---

### 3.4 Digital Elevation Models (DEM): Copernicus DEM, NASADEM, SRTM, AW3D30
* **Elevation Baseline for Sri Lanka**: Hydrological watershed routing, landslide hazard modelling (NBRO), and coastal flood inundation.
* **Cataloged Elevation Datasets**:
  - *Copernicus DEM (GLO-30)*: 30m Digital Surface Model from TanDEM-X radar interferometry. Vertical accuracy $<2$m in flat plains. Endpoints: Planetary Computer (`cop-dem-glo-30`), CDSE STAC, AWS `s3://copernicus-dem-30m/`.
  - *NASADEM Global 1 arc-second*: 30m DEM reprocessed from SRTM with ICESat laser altimetry void-filling. GEE: `NASA/NASADEM_HGT/001`; Planetary Computer: `nasadem`.
  - *SRTM GL1*: 30m global radar DEM baseline (Feb 2000). GEE: `USGS/SRTMGL1_003`.
  - *JAXA AW3D30*: 30m optical stereo DSM with exceptional steep-slope fidelity in Sri Lanka's Central Highlands. GEE: `JAXA/ALOS/AW3D30/V3_2`.
* **Licensing**: Open access (Public Domain / Copernicus Open License).

---

## 4. Category C: Precipitation, Climate & Atmospheric Reanalyses

### 4.1 CHIRPS (Climate Hazards Group InfraRed Precipitation with Station Data)
* **Description**: Blends 0.05° resolution satellite cold cloud duration thermal infrared observations with in-situ rain gauge station records into a quasi-global gridded rainfall timeseries (1981–present).
* **Spatial Resolution**: 0.05° (~5.3 km grid).
* **Temporal Revisit**: Daily, 5-day (pentad), dekadal (10-day), and monthly.
* **Publisher**: Climate Hazards Center (CHC) at UC Santa Barbara / USGS.
* **Licensing**: **Public Domain / Open Access**.
* **Key Civic Utility for Sri Lanka**:
  - **Benchmark for Agricultural Drought & Monsoon Failure**: Calculates the Standardized Precipitation Index (SPI) across all 25 districts at localized ~5.3 km resolution, bypassing the sparse and proprietary Department of Meteorology rain gauge network.
* **Access Mechanisms & Endpoints**:
  - *Direct HTTP / FTP*: `https://data.chc.ucsb.edu/products/CHIRPS-2.0/`
  - *Google Earth Engine*: `UCSB-CHG/CHIRPS/DAILY` and `UCSB-CHG/CHIRPS/PENTAD`
  - *AWS Open Data*: `s3://chirps/`

---

### 4.2 ECMWF ERA5 & ERA5-Land Atmospheric Reanalysis
* **Description**: State-of-the-art fifth-generation atmospheric reanalysis assimilating millions of global ground, radiosonde, aircraft, and satellite observations into a physical 4D-Var model.
* **Spatial Resolution**: ERA5 at 0.25° (~31 km); ERA5-Land at 0.1° (~9 km land grid, ~10.5 km at Sri Lanka's latitude ~7°N).
* **Temporal Cadence**: Hourly from 1950 to within ~5 days of real time (ERA5T).
* **Publisher**: ECMWF under Copernicus Climate Change Service (C3S).
* **Licensing**: **Creative Commons Attribution 4.0 International (CC-BY 4.0)**.
* **Key Civic Utility for Sri Lanka**:
  - **Renewable Solar & Wind Resource Mapping**: Hourly Surface Solar Radiation Downwards (SSRD, $J/m^2$ or $W/m^2$) and 100m wind speed vectors ($u, v$). Enables independent modeling of solar PV capacity factors and wind yields in Mannar and Kalpitiya.
  - **Catchment Hydrology**: Hourly runoff, evapotranspiration, and soil moisture across 4 depth layers.
* **Access Mechanisms & Endpoints**:
  - *C3S Climate Data Store (CDS) API*: `https://cds.climate.copernicus.eu/api` (queried via Python `cdsapi`)
  - *Microsoft Planetary Computer*: Collection `era5-pds` (Zarr format)
  - *AWS Open Data*: `s3://ecmwf-era5` (hourly Zarr arrays)
  - *Google Earth Engine*: `ECMWF/ERA5_LAND/HOURLY` and `ECMWF/ERA5/HOURLY`.

---

### 4.3 GPM IMERG (Global Precipitation Measurement)
* **Description**: Multi-satellite precipitation retrieval combining passive microwave sensors from an international satellite constellation with geostationary infrared observations.
* **Spatial Resolution**: 0.1° × 0.1° (~10 km).
* **Temporal Cadence**: Half-hourly (30 minutes).
* **Latency Modes**: Early Run (~4h lag, disaster ops), Late Run (~14h lag, crop water accounting), Final Run (~3.5 months, research benchmark).
* **Publisher**: NASA GSFC and JAXA.
* **Licensing**: Public Domain.
* **Key Civic Utility for Sri Lanka**:
  - **Rapid Flash Flood Warning**: Captures intense convective storm cells and cyclone rainbands over the Kelani and Kalu river basins hours before flood waters inundate low-lying urban areas.
* **Endpoints**: GEE `NASA/GPM_L3/IMERG_V07`, NASA GES DISC STAC `https://cmr.earthdata.nasa.gov/stac/GES_DISC`.

---

### 4.4 Copernicus Climate Change Service (C3S) Seasonal Forecasts
* **Description**: Multi-model ensemble seasonal forecasts (ECMWF SEAS5, UK Met Office, Météo-France, DWD) predicting probabilistic temperature and rainfall anomalies out to 6 months.
* **Endpoints**: C3S CDS API (`seasonal-monthly-single-levels`). Free CC-BY 4.0. Critical for the Department of Agriculture to anticipate seasonal monsoon deficits.

---

## 5. Category D: Ocean, Coastal & Maritime Data

### 5.1 CMEMS (Copernicus Marine Environment Monitoring Service)
* **Publisher**: Mercator Ocean International / European Commission.
* **Licensing**: **Copernicus Marine Open Licence** (Free for commercial and non-commercial use, CC-BY 4.0 equivalent).
* **Key Civic Utility for Sri Lanka**:
  - **Fisheries Management & Storm Surge Warnings**: Sri Lanka's 2.5 million coastal fishing community members depend on upwelling zones and wave swell predictions. CMEMS provides 1/12° (~8 km) sea surface height (SSH), temperature (SST), ocean current vectors ($u, v$), significant wave heights ($VHM0$), and chlorophyll-a concentrations.
* **Access Mechanisms & Endpoints**:
  - *Copernicus Marine Data Store*: `https://marine.copernicus.eu/`
  - *Python CLI*: `copernicusmarine` client (`copernicusmarine subset ...`)
  - *Core Products*: `GLOBAL_ANALYSISFORECAST_PHY_001_024` (physics) and `GLOBAL_ANALYSISFORECAST_WAV_001_027` (waves).

---

### 5.2 NOAA Coral Reef Watch (CRW) & Optimum Interpolation SST (OISST)
* **Description**: Satellite-derived sea surface temperature anomalies and thermal stress metrics designed to detect marine heatwaves that induce coral bleaching.
* **Spatial Resolution**: 5 km daily (CRW); 0.25° daily (OISST v2.1).
* **Publisher**: NOAA Coral Reef Watch / NOAA CoastWatch.
* **Licensing**: Public Domain.
* **Key Civic Utility**: Monitors thermal stress on vulnerable coral ecosystems: Pigeon Island National Park (Trincomalee), Bar Reef Marine Sanctuary (Kalpitiya), and Hikkaduwa Coral Reef. Tracks Degree Heating Weeks (DHW) and Bleaching Alert Levels 1 and 2.
* **Endpoints**: NOAA CoastWatch ERDDAP `https://coastwatch.pfeg.noaa.gov/erddap/`, GEE `NOAA/CDR/OISST/V2_1`.

---

### 5.3 Global Maritime Tracking & AIS Data (Global Fishing Watch & Spire)
* **Geopolitical & Ecological Context**:
  Sri Lanka straddles the busiest East-West container shipping corridor in the world, with deep-draft vessels passing within 6–10 nautical miles off Dondra Head. This generates acute risks:
  1. *Maritime Disasters*: Exemplified by the *MV X-Press Pearl* chemical fire (May 2021) and *MT New Diamond* tanker fire (Sept 2020).
  2. *Vessel-Whale Collisions*: The southern shipping lane directly bisects the foraging habitat of northern Indian Ocean blue whales (*Balaenoptera musculus indica*).
  3. *IUU Bottom Trawling*: Cross-border fishing conflicts in the Palk Strait between Tamil Nadu and Northern Sri Lanka.
* **Cataloged AIS Sources**:
  - *Global Fishing Watch (GFW)*: Gridded apparent fishing effort (hours), vessel presence, and carrier encounters at 0.01° and 0.1° resolution. Endpoints: GFW Data Download Portal (`https://globalfishingwatch.org/data-download/`), GFW REST API v3 (`https://gateway.api.globalfishingwatch.org/v3/`), Google BigQuery public dataset (`global-fishing-watch:global_footprint_of_fisheries`). License: CC BY-SA 4.0.
  - *AISHub / OpenAIS*: Crowd-sourced network of coastal AIS antenna stations providing NMEA/JSON telemetry streams.

---

## 6. Category E: Cloud Geospatial Compute Platforms & Analysis-Ready Standards

Local analysts in Sri Lanka face computational constraints: limited local server infrastructure, high hardware costs, and low broadband bandwidth for downloading multi-gigabyte raster files. Modern **Cloud-Native Geospatial Architectures** eliminate these barriers by executing algorithms directly against cloud object stores:

```
+---------------------------------------------------------------------------------------------------+
|                            CLOUD-NATIVE GEOSPATIAL COMPUTE STACK                                  |
+---------------------------------------------------------------------------------------------------+
| 1. Google Earth Engine (GEE): Petabyte catalog, server-side reduction, free for research/civic    |
| 2. Microsoft Planetary Computer: STAC API, Cloud-Optimized GeoTIFFs (COGs), Zarr arrays in Azure   |
| 3. AWS Registry of Open Data: Direct S3 streaming (s3://sentinel-cogs, s3://usgs-landsat)        |
+---------------------------------------------------------------------------------------------------+
```

### 6.1 Google Earth Engine (GEE)
* **Architecture**: Planetary-scale geospatial analysis platform running across Google data centers.
* **Endpoints**: Web Code Editor (`https://code.earthengine.google.com/`), Python API (`earthengine-api`).
* **Licensing / Cost**: Completely free of charge for non-commercial, civic, and academic research.

### 6.2 Microsoft Planetary Computer
* **Architecture**: SpatioTemporal Asset Catalog (STAC) API querying Cloud-Optimized GeoTIFFs (COGs) and Zarr files in Azure Blob Storage.
* **Endpoints**: STAC API Root `https://planetarycomputer.microsoft.com/api/stac/v1`, Web Explorer `https://planetarycomputer.microsoft.com/explore`.
* **Licensing / Cost**: Free, unauthenticated open data access via open STAC clients (`pystac-client`, `odc-stac`).

### 6.3 AWS Registry of Open Data (RODA)
* **Architecture**: Open datasets in Amazon S3 buckets with free public egress.
* **Key Buckets**: `s3://sentinel-cogs`, `s3://usgs-landsat`, `s3://ecmwf-era5`, `s3://chirps/`, `s3://copernicus-dem-30m/`, and Overture Maps Foundation worldwide building footprints (`s3://overturemaps-us-west-2/release/`).

---

## 7. Master Tier 3 Technical Parameter Matrix

| Platform / Dataset | Primary Sensor / Model | Spatial Resolution | Temporal Revisit | Primary Access Mechanism / GEE ID | License | Quality Score |
|---|---|---|---|---|---|---|
| **Sentinel-1 SAR** | C-band Radar (IW mode) | 10 meters | 12 days (6d const.) | CDSE STAC / GEE `COPERNICUS/S1_GRD` | CC-BY 4.0 equiv | 5 |
| **Sentinel-2 MSI** | 13-Band Optical/SWIR | 10m / 20m / 60m | 5 days | Planetary Computer / GEE `COPERNICUS/S2_SR_HARMONIZED` | CC-BY 4.0 equiv | 5 |
| **Sentinel-5P TROPOMI** | Hyperspectral ($NO_2, SO_2$) | 3.5 × 5.5 km | Daily | GEE `COPERNICUS/S5P/OFFL/L3_NO2` | CC-BY 4.0 equiv | 4 |
| **Landsat 8/9 C2 L2** | OLI/TIRS (30m + Thermal) | 30 meters | 8–16 days | USGS STAC / GEE `LANDSAT/LC09/C02/T1_L2` | Public Domain | 5 |
| **VIIRS Nightlights & Fire** | DNB Radiometer (375m/500m) | 375m (Fire), 500m (Lights) | Daily | NASA FIRMS API / GEE `NOAA/VIIRS/DNB/...` | Public Domain | 5 |
| **Copernicus DEM 30m** | TanDEM-X Radar Interferometry | 30 meters | Static Baseline | Planetary Computer `cop-dem-glo-30` / AWS S3 | Open Access | 5 |
| **CHIRPS Rainfall** | Infrared Satellite + Gauge | 0.05° (~5.3 km) | Daily / Pentad | UCSB CHC FTP / GEE `UCSB-CHG/CHIRPS/DAILY` | Public Domain | 5 |
| **ECMWF ERA5 / Land** | Atmospheric Reanalysis 4D-Var| 0.1° / 0.25° (~9–31 km) | Hourly | C3S CDS API / Planetary Computer `era5-pds` | CC-BY 4.0 | 5 |
| **GPM IMERG V07** | Microwave Constellation + IR | 0.1° (~10 km) | Half-hourly (30 min) | NASA GES DISC / GEE `NASA/GPM_L3/IMERG_V07` | Public Domain | 4 |
| **CMEMS Ocean Physics**| Global Hydrodynamic Model | 1/12° (~8 km) | Daily / Hourly | Copernicus Marine CLI `copernicusmarine` | CC-BY 4.0 equiv | 4 |
| **NOAA Coral Reef Watch**| Advanced Clear-Sky SST | 5 km | Daily | NOAA ERDDAP / GEE `NOAA/CDR/OISST/V2_1` | Public Domain | 4 |
| **Global Fishing Watch** | AIS Satellite/Terrestrial | 0.01° / 0.1° Grids | Daily / Event | GFW REST API v3 / BigQuery Public Tables | CC BY-SA 4.0 | 4 |
| **MS Planetary Computer**| Cloud Geospatial STAC API | Analysis Ready (COGs) | Continuous | REST STAC `api.planetarycomputer.microsoft.com` | Open Access | 5 |
| **Google Earth Engine** | Multi-Petabyte Cloud Archive | Multi-resolution | Continuous | Python API `earthengine-api` / Web Code Editor | Free for Civic | 5 |
