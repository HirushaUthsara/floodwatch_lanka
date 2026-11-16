# Multi-Sector Problem Space Mapping: Sri Lanka Civic Data Ecosystem

**Document Reference**: `docs/01_multi_sector_problem_mapping.md`  
**Requirement Addressed**: R1 (Multi-Sector Problem Space Mapping)  
**Target Coverage**: 8 Priority National Sectors  
**Status**: Completed & Verified  

---

## 1. Introduction & Analytical Framework

Sri Lanka's public governance and economic systems are severely hindered by structural data fragmentation. While the state apparatus generates vast quantities of operational, financial, and physical measurements, these records are systematically siloed within departmental files, published as static PDF documents, or withheld behind administrative barriers. 

To evaluate how data fragmentation impedes national development, this document applies a uniform four-part analytical framework across each of the 8 national sectors:
1. **Mandated Institutional Landscape**: The statutory bodies, state-owned enterprises (SOEs), and regulatory authorities governing the domain.
2. **Core Operational Bottlenecks**: The structural, infrastructural, and economic failure points characterizing daily domain operations.
3. **Multi-Stakeholder Impact Analysis**: Specific, documented decision-making impairments experienced by four key stakeholder classes:
   - *Citizens & Communities*
   - *Businesses, SMEs & Exporters*
   - *Academic Researchers, Economists & Modellers*
   - *State Regulators & Policy Planners*
4. **Civic Tech Precedents & Analogues**: Proven civic-tech implementations and benchmark platforms (e.g., *Hisaab*, *Watchdog Elixir*, *PublicFinance.lk*) demonstrating how transparent data aggregation resolves the bottleneck.

---

## 2. Sector 1: Energy and Electricity Grid

```
+---------------------------------------------------------------------------------------------------+
|                                 SECTOR 1: ENERGY & ELECTRICITY GRID                               |
+---------------------------------------------------------------------------------------------------+
| Mandates: CEB (Generation, Transmission, Distribution), LECO, PUCSL (Regulator), SLSEA (Renewables)|
| Chokepoints: Merit Order Opacity, Rooftop Solar Curtailment, Transmission Congestion, Tariff Shock|
| Data Silos: gendata.pucsl.gov.lk (no API), CEB SCADA (closed), LTGEP (Static PDF), Substation GIS|
+---------------------------------------------------------------------------------------------------+
```

### 2.1 Mandated Institutional Landscape
- **Ceylon Electricity Board (CEB)**: A vertically integrated statutory corporation established under the CEB Act No. 17 of 1969, controlling the entire transmission grid, ~70% of generation capacity (including major hydro and the 900 MW Lakvijaya coal plant), and four distribution divisions.
- **Lanka Electricity Company (LECO)**: A semi-private distribution utility operating along the urban coastal belt from Negombo to Galle.
- **Public Utilities Commission of Sri Lanka (PUCSL)**: The statutory economic, technical, and safety regulator established under Act No. 35 of 2002.
- **Sri Lanka Sustainable Energy Authority (SLSEA)**: Charged with renewable energy resource development and achieving the national 70% renewable target by 2030.

### 2.2 Core Operational Bottlenecks
1. **Merit Order Dispatch Opacity & Emergency Thermal Purchasing**: Although grid regulations stipulate least-cost economic dispatch, the CEB System Control Centre operates under opaque dispatch constraints. Expensive privately contracted Independent Power Producer (IPP) thermal oil plants (HFO/auto-diesel) and emergency power contracts are frequently dispatched "out-of-merit" over cheaper hydro or renewable options, inflating the national generation cost without independent public oversight.
2. **Distributed Rooftop Solar PV Curtailment**: Non-Conventional Renewable Energy (NCRE)—primarily distributed rooftop solar—has expanded rapidly to exceed 800 MW. During low-demand midday periods (weekends and public holidays), the national grid operator faces minimum thermal loading and system inertia limits. To maintain grid frequency, grid controllers order manual or remote feeder curtailments of distributed solar, turning off clean generation without automated compensation formulas or transparent criteria.
3. **Transmission Grid Congestion & Evacuation Choke Points**: The 220 kV and 132 kV national transmission backbones experience severe regional evacuation constraints. High-potential wind zones (Mannar Basin) and major hydro cascades (Mahaweli and Laxapana) suffer from transmission bottlenecks, preventing full clean energy utilization in the Colombo load center and maintaining overall transmission and distribution (T&D) losses at 8–9%.
4. **Tariff Volatility & Billing Calculation Opacity**: Under IMF-mandated fiscal consolidation, CEB retail tariffs increased by 66% in February 2023, followed by contentious, disputed tariff revisions. Consumers receive monthly bills based on complex tiered block tariffs without Time-of-Use (ToU) options for households, while net-metering prosumers endure months-long reconciliation delays for exported kilowatt-hours.

### 2.3 Decision-Making Impediments from Data Fragmentation
- **Citizens & Prosumers**: Homeowners are unable to evaluate the true financial payback period of rooftop solar and battery energy storage systems (BESS) due to unpredictable tariff adjustments and complete lack of public visibility into local low-voltage transformer hosting capacity.
- **Businesses & Industrial Exporters**: High industrial electricity tariffs ($0.12–$0.15/kWh) disadvantage Sri Lankan apparel and manufacturing exporters relative to regional competitors (Vietnam, Bangladesh). Crucially, the absence of open, audited hourly grid carbon intensity data prevents exporters from verifying Scope 2 carbon footprints under the EU Carbon Border Adjustment Mechanism (CBAM).
- **Researchers & Energy Modellers**: CEB publishes its Long Term Generation Expansion Plans (LTGEP) as static 400-page PDF documents on a two-year lag. Granular 15-minute system dispatch logs, substation heat rates, and marginal unit costs are withheld from university engineering departments.
- **Policy Planners**: Regulatory decisions by the PUCSL are hampered by data asymmetry with the CEB. Without automated SCADA telemetry access, regulators cannot independently evaluate CEB tariff filings or ensure fair compensation for domestic renewables.

### 2.4 Concrete Precedents & Civic Tech Analogue
- *PUCSL Generation Portal* (`gendata.pucsl.gov.lk`): Displays 15-minute dispatch graphs, proving the data exists digitally, but lacks downloadable historical APIs or machine-readable exports.
- *Civic Tech Benchmark*: An **Open Energy Atlas** (inspired by *Hisaab*) that ingests CEB generation summaries, computes hourly carbon intensity and marginal generation cost, and maps feeder-level solar hosting capacity across all 25 districts.

---

## 3. Sector 2: Agriculture and Food Security

```
+---------------------------------------------------------------------------------------------------+
|                              SECTOR 2: AGRICULTURE & FOOD SECURITY                                |
+---------------------------------------------------------------------------------------------------+
| Mandates: DOA, HARTI (Price Monitoring), PMB (Paddy), Agrarian Development, NIPHM (Post-Harvest)  |
| Chokepoints: 30-40% Post-Harvest Losses, 400-600% Farmgate-Retail Price Spread, Agrochemical Shock|
| Data Silos: HARTI Commodity Bulletins (Static PDF), Agrarian Sowing Targets, Tank Water Depths    |
+---------------------------------------------------------------------------------------------------+
```

### 3.1 Mandated Institutional Landscape
- **Department of Agriculture (DOA)**: Formulates agricultural research, seed distribution, and farmer extension services.
- **Hector Kobbekaduwa Agrarian Research and Training Institute (HARTI)**: Operates the national Agricultural Market Information System (AMIS), gathering daily and weekly wholesale and retail commodity prices.
- **Paddy Marketing Board (PMB)**: Administers state paddy buffer stocks and guaranteed minimum price procurement programs.
- **Department of Agrarian Development**: Oversees 560+ Agrarian Service Centres (ASCs), farmer registrations, and ~14,000 minor irrigation tanks.
- **National Institute of Post-Harvest Management (NIPHM)**: Researches crop loss mitigation and post-harvest technology.

### 3.2 Core Operational Bottlenecks
1. **Severe Post-Harvest Supply Chain Losses (30% to 40%)**: Between 30% and 40% of all perishable fruits and vegetables harvested in Sri Lanka are destroyed before reaching the end consumer. Primary drivers include the universal use of unventilated polypropylene sacks (*gunny bags*) instead of rigid plastic crates (resisted by transport middlemen due to backhaul freight costs), complete absence of cold chain logistics, and rough multi-tiered transport on unconditioned lorries.
2. **Extreme Farmgate-to-Retail Price Spreads**: Farmers delivering vegetables to Dedicated Economic Centres (DECs) such as Dambulla, Meegoda, Keppetipola, and Norochcholai often receive single-digit rupee prices per kilogram during harvest peaks (e.g., LKR 10–20/kg for tomatoes or cabbage), while Colombo supermarket and retail consumers pay LKR 150–250/kg—a markup of 400% to 600% captured by transport cartels and commission agents.
3. **Agrochemical Recovery Shock & Soil Degradation**: The sudden April 2021 ban on synthetic fertilizers and agrochemicals decimated domestic paddy production by ~35-40% and severely crippled tea estates. While synthetic inputs have resumed, domestic soils suffer from unbalanced nutrient profiles, and national digital soil fertility maps remain unavailable to smallholders.
4. **The Bimodal Monsoonal Cobweb Cycle**: Production revolves around the **Maha** (Northeast Monsoon, Sept–March; ~70% of paddy) and **Yala** (Southwest Monsoon, May–Aug; ~30% of paddy) cycles. Lacking spatial coordination across Agrarian Service Centres, farmers make planting decisions based entirely on prevailing spot prices, triggering recurrent boom-and-bust cycles (e.g., simultaneous overplanting of big onions or carrots leading to massive market dumping, followed by acute shortages).

### 3.3 Decision-Making Impediments from Data Fragmentation
- **Smallholder Farmers**: Suffer from severe market information asymmetry. Smallholders sell crops to village collectors (*mudalalis*) at predatory prices because they lack real-time DEC wholesale price intelligence.
- **Urban Consumers**: Suffer extreme food inflation shocks (food inflation exceeded 90% YoY in late 2022); consumers cannot verify whether price spikes reflect genuine harvest shortages or speculative cartel hoarding.
- **Food Processors & Exporters**: Cannot reliably forecast supply volumes or enter forward purchase agreements because national crop acreage and phenology tracking are not published dynamically.
- **Trade Policymakers**: Import licensing, Special Commodity Levies (SCL), and PMB buffer stock purchases are made reactively using delayed paper reports. Often, imported onions or potatoes arrive at Colombo port right as domestic harvests hit markets, crashing farmer incomes.

### 3.4 Concrete Precedents & Civic Tech Analogue
- *HARTI Weekly Food Commodities Bulletin*: Authoritative market pricing, but locked inside multi-column static PDF tables released weekly with no open JSON/CSV endpoints.
- *Civic Tech Benchmark*: An **Agrarian Market Intelligence Platform** (analogous to *Hisaab*) pairing automated HARTI PDF scraping with Sentinel-2 satellite crop vegetation tracking (NDVI) and cascade tank storage levels, providing forward price and yield forecasts.

---

## 4. Sector 3: Logistics and Ports

```
+---------------------------------------------------------------------------------------------------+
|                                  SECTOR 3: LOGISTICS & PORTS                                      |
+---------------------------------------------------------------------------------------------------+
| Mandates: SLPA (Port Landlord), Terminals (JCT, SAGT, CICT, CWIT), SLC (ASYCUDA), 30+ OGAs, SLR    |
| Chokepoints: 7-10+ Day Container Dwell Times, Delayed OneTRADE Single Window, <2% Rail Freight   |
| Data Silos: ASYCUDA World (siloed), SLPA Terminal Operating Systems, OGA Paper Clearances         |
+---------------------------------------------------------------------------------------------------+
```

### 4.1 Mandated Institutional Landscape
- **Sri Lanka Ports Authority (SLPA)**: Landlord and port authority managing Colombo, Galle, Trincomalee, and Kankesanthurai ports.
- **Colombo Port Container Terminals**: Comprises state-owned Jaya Container Terminal (JCT), South Asia Gateway Terminals (SAGT), Colombo International Container Terminals (CICT - deep-water), and the newly developing Colombo West International Terminal (CWIT).
- **Sri Lanka Customs (SLC)**: Governs border clearances, trade taxes, and anti-smuggling via ASYCUDA World.
- **Other Government Agencies (OGAs)**: More than 30 trade-related regulatory bodies, including the Sri Lanka Standards Institution (SLSI), National Plant Quarantine Service, Animal Quarantine, and Import & Export Control Department.
- **Sri Lanka Railways (SLR)**: Custodian of rail lines and freight spurs connecting the port to inland industrial zones.

### 4.2 Core Operational Bottlenecks
1. **Transshipment Vulnerability vs. Regional Hubs**: Colombo Port handles over 7.7 million TEUs annually, with over 80% representing transshipment container boxes, predominantly serving Indian transshipment cargo. The operationalization of competing deep-water transshipment hubs in South India (such as Vizhinjam Port in Kerala) threatens Colombo's transshipment margins unless hinterland and terminal efficiencies improve.
2. **Prolonged Landside Container Dwell Times (7 to 10+ Days)**: While Colombo's marine-side container crane moves per hour are among the fastest in South Asia, landside import/export containers experience median dwell times between 7 and 10+ days. This delay imposes crippling demurrage and storage penalties on Sri Lankan businesses.
3. **Fragmented Border Agency Clearances & OneTRADE Delays**: Customs operates ASYCUDA World, but the WTO Trade Facilitation Agreement (TFA) Article 10.4 National Single Window ("OneTRADE") has experienced multi-year delays. Clearing agents must physically transport paper document sets across disparate OGA offices for manual stamps, approvals, and physical sampling.
4. **Hinterland Rail Freight Chokepoint (<2% Modal Share)**: Over 98% of container traffic moving into and out of the Port of Colombo is handled by road trucking, causing severe gridlock along the Peliyagoda-Kelani Bridge arterial corridor. Despite dual-track broad-gauge rail spurs entering the port container terminals, rail freight accounts for less than 2% of container movements due to lack of scheduled freight train paths and lack of modern intermodal transfer equipment.

### 4.3 Decision-Making Impediments from Data Fragmentation
- **Importers & Exporters**: Incur millions of dollars in container demurrage and detention fees due to total lack of end-to-end container milestone tracking across border agencies.
- **Freight Trucking Operators**: Suffer massive fuel waste and turnaround delays due to unscheduled port gate arrivals; the absence of a unified Port Appointment System (PAS) leads to severe queuing along Colombo harbor roads.
- **Trade Economists**: Inability to calculate granular Logistics Performance Index (LPI) sub-metrics because agency-by-agency clearance duration statistics are withheld.
- **National Transport Planners**: Cannot optimize freight modal shifts because rail freight capacity and road container drayage flows are not co-registered.

### 4.4 Concrete Precedents & Civic Tech Analogue
- *OneTRADE / Trade Information Portal*: National trade facilitation initiatives, currently limited to static regulatory documentation.
- *Civic Tech Benchmark*: An **Open Port & Dwell Tracker** tracking daily vessel turnaround at Colombo anchorage, gate queue latencies, and container clearance milestone metrics, creating public accountability for trade facilitation.

---

## 5. Sector 4: Economic and Fiscal Data

```
+---------------------------------------------------------------------------------------------------+
|                               SECTOR 4: ECONOMIC & FISCAL DATA                                    |
+---------------------------------------------------------------------------------------------------+
| Mandates: Ministry of Finance, CBSL, DCS (National Accounts/CCPI), IRD (RAMIS), NPC (e-GP)        |
| Chokepoints: Sovereign Debt Restructuring Opacity, RAMIS Interoperability Gaps, Procurement Leakage|
| Data Silos: CBSL Data Library (No API), Gazette Tenders (PDF), Budget Speeches vs Actual Outlays   |
+---------------------------------------------------------------------------------------------------+
```

### 5.1 Mandated Institutional Landscape
- **Ministry of Finance, Economic Stabilization and National Policies**: Fiscal policy, national budget formulation, Treasury operations, and external resource management.
- **Central Bank of Sri Lanka (CBSL)**: Governed by the Central Bank of Sri Lanka Act No. 16 of 2023, responsible for domestic price stability, financial system health, and macroeconomic statistics.
- **Department of Census and Statistics (DCS)**: Produces the Colombo Consumer Price Index (CCPI), National Consumer Price Index (NCPI), GDP National Accounts, and household expenditure surveys.
- **Inland Revenue Department (IRD)**: Direct and indirect tax collection, administrator of the Revenue Administration Management Information System (RAMIS).
- **National Procurement Commission (NPC) & Auditor General's Department**: Oversight of public procurement integrity and state audit reporting.

### 5.2 Core Operational Bottlenecks
1. **Sovereign Debt Restructuring Complexity**: Following the historic April 2022 default on foreign debt (> $83 billion in public debt), restructuring agreements across bilateral creditors (Paris Club, China Exim Bank), commercial International Sovereign Bond (ISB) holders, and Domestic Debt Optimization (DDO) have been conducted with limited public access to underlying financial models, macro-fiscal assumptions, and debt sustainability thresholds.
2. **Tax Revenue Administration & RAMIS Synchronization Gaps**: Sri Lanka's tax-to-GDP ratio dropped to a historic low of ~8% in 2021 before recovering toward 11% under IMF targets. While billions of rupees were spent developing the IRD's RAMIS platform, the system suffers from poor real-time synchronization with external databases (Department of Motor Traffic vehicle ownership, commercial bank accounts, land title registries), hindering comprehensive tax compliance despite mandatory Taxpayer Identification Number (TIN) drives.
3. **Absence of Universal e-GP Mandate & Procurement Leakage**: While the national electronic government procurement system (`Promise.lk`) was developed, universal e-procurement is not legally mandated across all state-owned enterprises (CEB, CPC, SriLankan Airlines) and municipal bodies. High-value tenders, emergency waivers, and unsolicited public-private partnerships (PPPs) are published across disparate gazette PDFs, creating breeding grounds for procurement irregularities.
4. **The Budget Promises Fulfillment Deficit**: National budget speeches announce hundreds of targeted fiscal allocations, social programs, and capital investments annually. However, historical analyses demonstrate that less than 30% of major budget promises are tracked as fulfilled on time, with funds diverted or lost in bureaucratic delays.

### 5.3 Decision-Making Impediments from Data Fragmentation
- **Citizens**: Lack basic transparency regarding public debt burdens, expenditure allocations in their home electorates, and the true cost of state-owned enterprise subsidies.
- **Commercial Investors & Credit Rating Agencies**: Subjected to erratic fiscal policy shifts and sudden tax code amendments, depressing foreign direct investment (FDI).
- **Economic Researchers**: CBSL and DCS publish extensive reports, but granular line-item government expenditure microdata across sub-departments and divisional secretariats is impossible to access via structured APIs.
- **Parliamentary Oversight Committees (COPA / COPE)**: Face multi-month information delays when investigating financial irregularities in state corporations.

### 5.4 Concrete Precedents & Civic Tech Analogue
- *PublicFinance.lk & Budget Promises Dashboard* (Verité Research): Benchmark civic platforms that track government debt, verify fiscal promises, and visualize state expenditure.
- *Civic Tech Benchmark*: **Hisaab** (`adiram.me/?explore=1`)—a platform that maps public works, allocated funds, contractors, and progress statuses down to geolocated pinpoints, bringing municipal fiscal accountability to citizens.

---

## 6. Sector 5: Environment and Weather

```
+---------------------------------------------------------------------------------------------------+
|                                SECTOR 5: ENVIRONMENT & WEATHER                                    |
+---------------------------------------------------------------------------------------------------+
| Mandates: Dept of Meteorology (DoM), DMC (Disaster Coordination), NBRO (Landslides), Irrigation  |
| Chokepoints: Monsoonal Flooding, 330+ Rain Gauges Disconnected from Public API, Air Sensor Voids  |
| Data Silos: DMC SitReps (Static PDF), Irrigation River Stage Ledgers, Paywalled Weather Records   |
+---------------------------------------------------------------------------------------------------+
```

### 6.1 Mandated Institutional Landscape
- **Department of Meteorology (DoM)**: National weather forecasts, cyclone tracking, and meteorological observation networks.
- **Disaster Management Centre (DMC)**: National emergency coordination, disaster operations center, public alerts, and emergency hotline 117.
- **National Building Research Organisation (NBRO)**: Landslide hazard zonation, automated rain gauge networks, and early warning landslide alerts.
- **Irrigation Department & Mahaweli Authority**: Hydrometric river gauging, reservoir storage monitoring, and flood control structures.
- **Central Environmental Authority (CEA)**: Environmental impact assessments (EIA) and industrial pollution surveillance.

### 6.2 Core Operational Bottlenecks
1. **Recurrent Monsoonal Floods & Deadly Landslides**: Sri Lanka's bimodal monsoon regime produces severe recurrent flooding across five major river basins (Kelani, Kalu, Gin, Nilwala, Attanagalu Oya) and lethal landslides across steep highland districts (Kegalle, Ratnapura, Badulla, Nuwara Eliya, Kalutara).
2. **Fragmented Early Warning & Institutional Turf Wars**: Hydrometric river water levels sit with the Irrigation Department; landslide rainfall thresholds sit with the NBRO; synoptic atmospheric forecasts sit with the DoM; and public disaster coordination sits with the DMC. Instead of an automated, interoperable geospatial warning feed, the DMC manually aggregates these inputs into daily static PDF "Situation Reports", releasing them hours after storm events have escalated.
3. **Ambient Air Quality Sensor Voids**: Sri Lanka experiences periodic hazardous air quality spikes (PM2.5 exceeding 150 µg/m³) caused by transboundary winter smog plumes from the Indo-Gangetic Plain coupled with urban vehicular emissions. However, state ambient air monitoring stations in Colombo and Kandy suffer frequent maintenance outages and lack open real-time data feeds, leaving citizens dependent on the single US Embassy monitor.
4. **Deforestation & Watershed Encroachment**: Crucial wet-zone rainforest catchments (Sinharaja buffer zones, Peak Wilderness) face illegal mini-hydro diversions, gem mining, and agricultural encroachment. Spatial monitoring is conducted via infrequent multi-year surveys rather than dynamic satellite tracking.

### 6.3 Decision-Making Impediments from Data Fragmentation
- **Vulnerable Citizens**: Families living along the Kelani riverbank or steep highland slopes receive broad, district-level warnings, lacking street-level inundation projections or dynamic evacuation route maps.
- **Disaster First Responders (Armed Forces / Red Cross)**: Spend vital hours manually verifying telephone distress calls and Facebook posts rather than coordinating rescues from a unified geospatial common operating picture.
- **Urban Planners & Property Insurers**: Inability to price flood risks or enforce building zone regulations due to lack of open, high-resolution 1:10,000 flood hazard vectors.
- **Meteorological Researchers**: The Department of Meteorology charges commercial fees for historical daily rain gauge records, hindering university climate change modeling.

### 6.4 Concrete Precedents & Civic Tech Analogue
- *DMC Situation Reports & NBRO Bulletins*: Authoritative situational data, currently trapped in static PDF reports.
- *OpenStreetMap Sri Lanka Disaster Mappings*: Civic volunteers rapidly map flooded bridges, road closures, and relief centers during disasters.
- *Civic Tech Benchmark*: A **Real-Time Disaster & Inundation Atlas** (inspired by *Hisaab*) pairing live Irrigation Department river gauges and NBRO rain gauges with Copernicus Sentinel-1 SAR satellite radar flood masks.

---

## 7. Sector 6: Transportation

```
+---------------------------------------------------------------------------------------------------+
|                                     SECTOR 6: TRANSPORTATION                                      |
+---------------------------------------------------------------------------------------------------+
| Mandates: SLR (Rail), NTC (Interprovincial Buses), SLTB, 9 Provincial RPTAs, DMT (Vehicles), RDA  |
| Chokepoints: 20,000 Private Buses Racing for Cash, Mechanical Rail Signalling, Western Gridlock   |
| Data Silos: Zero GTFS Feeds, hoarded bus GPS trackers, abandoned National Fuel Pass QR registries|
+---------------------------------------------------------------------------------------------------+
```

### 7.1 Mandated Institutional Landscape
- **Sri Lanka Railways (SLR)**: National state rail operator managing 1,500+ km of broad-gauge track and commuter networks.
- **National Transport Commission (NTC)**: Regulatory authority for interprovincial private omnibus operations.
- **Sri Lanka Transport Board (SLTB)**: State bus corporation operating island-wide depot networks.
- **Provincial Road Passenger Transport Authorities (PRPTAs)**: 9 independent provincial authorities regulating ~20,000 intra-provincial private buses.
- **Department of Motor Traffic (DMT)**: Custodian of national vehicle registrations and driving licenses.
- **Road Development Authority (RDA)**: National highway and expressway infrastructure.

### 7.2 Core Operational Bottlenecks
1. **The Fragmented Private Bus Regime & "Bus Racing"**: Public transit accounts for >60% of motorized trips, but the bus sector is split between the state SLTB and ~20,000 private bus operators. Private buses operate under individual, fragmented route permits without revenue pooling. Crew incomes depend directly on ticket sales collected per trip, incentivizing aggressive, deadly "bus racing" along urban corridors to capture passengers at upcoming stops.
2. **Absence of GTFS & Open Public Transit Feeds**: Neither SLR, SLTB, nor NTC provides open General Transit Feed Specification (GTFS) or GTFS Real-Time (GTFS-RT) feeds. Transit navigation platforms (Google Maps, Apple Maps) display inaccurate static estimates, preventing seamless multimodal journey planning.
3. **Vintage Rail Infrastructure & Chronic Service Disruptions**: SLR relies on century-old British mechanical tablet signalling systems on single-track lines. Track defects, locomotive failures, and signal malfunctions are ubiquitous, with commuters having zero official access to live train tracking.
4. **Western Province Traffic Congestion (LKR 400B+ Annual Loss)**: More than 250,000 vehicles converge daily into Colombo, driving peak-hour arterial speeds below 12 km/h. Studies by the University of Moratuwa calculate annual economic losses in wasted fuel and lost productivity exceeding LKR 400 billion.
5. **The Abandoned National Fuel Pass (QR) Legacy**: During the 2022 fuel crisis, the National Fuel Pass successfully registered 6+ million vehicles against DMT database records to administer weekly fuel quotas via QR codes. Once the crisis subsided, this digital registry was dismantled rather than transformed into a national digital transport and mobility management platform.

### 7.3 Decision-Making Impediments from Data Fragmentation
- **Daily Commuters**: Millions of citizens lose hours waiting at bus stops and railway stations without visibility into arrival times, cancellations, or seat occupancy.
- **Private Bus Operators**: Suffer low fleet utilization and erratic dispatch intervals during off-peak hours, increasing operating costs.
- **Urban Transport Planners**: Lack unified origin-destination (O-D) travel matrices, causing capital investments to favor expensive highways over high-capacity bus rapid transit (BRT) or rail electrification.
- **Freight Shippers**: Inability to book rail container freight slots online forces heavy cargo onto roads.

### 7.4 Concrete Precedents & Civic Tech Analogue
- *RDMNS (Railway Department Mechanical & Navigation System)*: A volunteer civic group using crowdsourcing across Facebook and mobile apps to track live train locations.
- *Civic Tech Benchmark*: A **Unified National Transit Feed Platform** aggregating NTC and SLTB schedules, operational bus GPS feeds (currently confined to NTC monitoring rooms), and crowdsourced train tracking into open GTFS-RT APIs.

---

## 8. Sector 7: Healthcare

```
+---------------------------------------------------------------------------------------------------+
|                                       SECTOR 7: HEALTHCARE                                        |
+---------------------------------------------------------------------------------------------------+
| Mandates: Ministry of Health (MoH), MSD (Logistics), NMRA (Regulatory), SPC/SPMC, Epid Unit       |
| Chokepoints: >150 Vital Drug Stock-Outs, 2021 NMRA Database Loss, Fatal Counterfeit IVIG Scandal  |
| Data Silos: Swastha MSMIS (closed to public/donors), WER (PDF tables), Paper Clinic Stock Cards  |
+---------------------------------------------------------------------------------------------------+
```

### 8.1 Mandated Institutional Landscape
- **Ministry of Health (MoH)**: Governs national public healthcare, tertiary hospitals, and clinical policy.
- **Medical Supplies Division (MSD)**: Central procurement, inventory holding, and island-wide distribution of pharmaceuticals, consumables, and surgical equipment.
- **National Medicines Regulatory Authority (NMRA)**: Drug registration, safety inspection, licensing, and pricing ceilings.
- **State Pharmaceuticals Corporation (SPC) & State Pharmaceuticals Manufacturing Corporation (SPMC)**: State medicine importation and domestic production.
- **Epidemiology Unit & National Dengue Control Unit (NDCU)**: Disease surveillance and vector control.

### 8.2 Core Operational Bottlenecks
1. **Severe Essential Medicine Stock-Outs**: The 2022–2024 foreign exchange liquidity crisis caused a systemic collapse in hospital pharmaceutical inventories. Over 150 vital medicines (including anesthetics, insulin, anti-rabies vaccines, chemotherapy reagents, and surgical sutures) faced simultaneous stock-outs across state hospitals.
2. **NMRA Digital Database Collapse & Corrupt Emergency Waivers**: In mid-2021, the NMRA's drug registration database hosted on the Lanka Government Cloud was mysteriously wiped. Taking advantage of the missing digital audit trail, corrupt officials issued unregulated emergency "Waivers of Registration" (WOR), culminating in the procurement of lethal counterfeit intravenous immunoglobulin (IVIG) and contaminated eye drops.
3. **Closed Supply Chain Inventory (Swastha / MSMIS)**: The Ministry of Health operates **Swastha** (Medical Supplies Management Information System - MSMIS), which tracks pharmaceutical batches from central MSD stores to regional hospitals. However, this system is strictly walled off from clinicians in peripheral wards, medical researchers, and international donors. Stock-outs are hidden from public view until desperate patients are given handwritten prescription slips to purchase drugs from private pharmacies.
4. **Dengue Surveillance Reporting Lag**: Dengue fever causes cyclical epidemic waves. The Epidemiology Unit publishes case statistics in the *Weekly Epidemiological Report* (WER). However, localized, GIS-mapped breeding cluster data is not made available dynamically at the Public Health Inspector (PHI) division level, preventing timely community source reduction.

### 8.3 Decision-Making Impediments from Data Fragmentation
- **Patients & Families**: Arrive at hospitals only to discover lifesaving drugs are missing; family members must visit dozens of private pharmacies late at night or pay predatory prices.
- **Hospital Doctors**: Must improvise high-risk clinical alternatives without knowing whether replacement drugs are in stock at nearby medical depots.
- **International Medical Donors & Diaspora**: Lack transparent hospital-level inventory data, leading to misallocated donations (e.g., shipping vitamins when surgical anesthetics are urgently needed).
- **Epidemiologists**: Inability to deploy predictive vector models due to the absence of open spatial microdata linking rainfall, vector indices, and daily hospital admissions.

### 8.4 Concrete Precedents & Civic Tech Analogue
- *Watchdog Sri Lanka — Elixir Platform* (`elixir.watchdog.team`): An exceptional civic tech platform developed during the 2022 crisis that crowdsourced verified drug shortages across 80+ state hospitals and matched them directly with international donors.
- *Civic Tech Benchmark*: A **Public Hospital Drug & Inventory Transparency Portal** exposing live Swastha stock levels for essential medications, surgical consumables, and ICU bed vacancies.

---

## 9. Sector 8: Human-Wildlife Conflict (Human-Elephant Conflict)

```
+---------------------------------------------------------------------------------------------------+
|                         SECTOR 8: HUMAN-WILDLIFE CONFLICT (HEC)                                   |
+---------------------------------------------------------------------------------------------------+
| Mandates: Dept of Wildlife Conservation (DWC), Forest Dept, CCR, Sri Lanka Railways, MoW          |
| Chokepoints: >400 Elephants & 150-170 Humans Killed/Yr, 4,500km Unmonitored Fences, Train Collisions|
| Data Silos: DWC Incident Books (Paper ledgers), Misaligned Fence Vectors, Unshared Railway Tracks |
+---------------------------------------------------------------------------------------------------+
```

### 8.1 Mandated Institutional Landscape
- **Department of Wildlife Conservation (DWC)**: Protected areas, national parks, wildlife rangers, and electric fence construction.
- **Department of Forest Conservation**: Manages reserved and conservation forests.
- **Centre for Conservation and Research (CCR)**: Leading scientific research organization led by Dr. Prithiviraj Fernando, pioneering GPS elephant telemetry and community fencing models.
- **Sri Lanka Railways (SLR)**: Key operational stakeholder regarding train-elephant collisions on dry-zone tracks.
- **Ministry of Wildlife and Forest Resources Conservation & District Secretariats**.

### 8.2 Core Operational Bottlenecks
1. **World’s Highest Elephant Mortality Rate**: Sri Lanka experiences the most intense Human-Elephant Conflict in the world. Annual mortalities consistently exceed **400 Asian elephants and 150–170 human lives**, along with thousands of destroyed homes and ruined harvests.
2. **The Administrative Boundary Fallacy**: Rigorous GPS-collaring research conducted by the CCR proves that **70% of wild elephant range in Sri Lanka lies outside DWC-protected national parks**, completely overlapping with human settlement and agricultural zones. Despite this scientific reality, the DWC has constructed >4,500 km of linear electric fences along arbitrary administrative boundaries rather than ecological home ranges. This traps elephant herds inside human farmlands or cuts them off from traditional water tanks.
3. **Zero Electric Fence Telemetry & Maintenance Collapse**: Fences are built with zero electronic monitoring. Broken posts, fallen tree branches, or battery drain cause fence sections to lose electrical voltage undetected, allowing elephants to walk straight into paddy tracts.
4. **Horrific Retaliatory Killing Methods**: Desperate rural smallholders resort to brutal lethal measures:
   - *Hakka Patas* (explosive bait jaw bombs hidden in pumpkins or fodder, blowing off elephant mandibles and condemning animals to weeks of slow starvation).
   - Illegal tapping of 230V AC domestic grid power directly into barbed wire fences, electrocuting elephants and villagers alike.
   - Gunshot traps, poisoned waterholes, and wire snares.
5. **Nighttime Railway Collisions on Dry-Zone Corridors**: High-speed night mail and fuel trains on the Maho–Batticaloa, Trincomalee, and Northern lines repeatedly plow into elephant herds crossing tracks in total darkness, killing entire families of elephants and causing train derailments. Enforcement of locomotive speed limits and deployment of trackside acoustic/optical sensors remain paralyzed by inter-departmental inertia.
6. **Compensation Processing Delays & Paper Ledger Silos**: The DWC provides financial compensation for loss of life, injury, and crop damage. However, claims require complex paper certification from Grama Niladharis, police, and medical officers, taking months to process. Detailed incident records remain buried in paper ledgers at regional wildlife offices.

### 8.3 Decision-Making Impediments from Data Fragmentation
- **Rural Farming Families**: Live in nightly terror during harvest seasons, lacking any early-warning mechanism when elephant herds approach village boundaries.
- **Wildlife Rangers**: Deployed reactively to pacify angry crowds after an incident occurs, rather than utilizing spatial movement data to guide herds away from farmlands.
- **Train Drivers**: Navigate dark forest curves with zero real-time alerts indicating elephant presence on railway tracks.
- **Conservation Policymakers**: Continue to waste billions of rupees constructing ineffective linear administrative fences, ignoring scientific recommendations for seasonal community agricultural fencing.

### 8.4 Concrete Precedents & Civic Tech Analogue
- *CCR Community Fencing Model*: Dr. Fernando’s empirical research proves that village-managed seasonal agricultural fences protect 100% of crops without displacing elephants.
- *Civic Tech Benchmark*: A **National HEC Early Warning Atlas** (inspired by *Hisaab*) mapping real-time electric fence voltage telemetry, railway collision risk hot spots, verified incident logs, and DWC compensation claim timelines.

---

## 10. Summary Matrix Across All 8 Sectors

| Sector | Primary Bottleneck | Primary Data Silo | Key Metric / Consequence | Civic Tech Solution |
|---|---|---|---|---|
| **Energy & Grid** | Merit order opacity & solar curtailment | CEB SCADA & PUCSL Portal (No API) | >800 MW rooftop solar curtailed off-peak | Open Grid & Solar Hosting Atlas |
| **Agriculture** | 30-40% post-harvest spoilage & price spreads | HARTI Food Bulletins (Static PDF) | Farmgate-retail markup of 400-600% | Agrarian Price & Acreage Map |
| **Logistics** | 7-10+ day container dwell & <2% rail freight | ASYCUDA vs OGA Paper Clearances | Massive demurrage penalties on trade | Open Port & Dwell Tracker |
| **Economy** | Debt restructuring opacity & procurement leaks | IRD RAMIS, Gazette Tenders (PDF) | <30% budget promises fulfilled on time | Hisaab-style Public Works Tracker |
| **Environment** | Fragmented disaster warnings across 4 agencies | DMC Situation Reports (Static PDF) | Delayed flood evacuations & landslide deaths | Integrated Early Warning GIS API |
| **Transportation** | Split bus regime & zero open transit data | Proprietary GPS logs & zero GTFS | LKR 400B+ annual congestion losses | National Transit Information Platform |
| **Healthcare** | >150 vital drug stock-outs & supply chain opacity | Swastha MSMIS (Closed to public) | Counterfeit medicine scandals (IVIG) | Public Hospital Drug Stock Tracker |
| **Wildlife (HEC)** | 4,500 km unmonitored fences & night train crashes | DWC Incident Paper Ledgers | >400 elephants & 150-170 humans killed/yr | Predictive HEC Alert & Telemetry Hub |
