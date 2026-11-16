# ADR-005: Physical Hydrograph Modeling via Real-Time Catchment Precipitation Coupling

## Status
Accepted

## Context
Sri Lanka's Department of Irrigation (ID) does not provide a public machine-readable real-time WebSocket or REST API for hydrometric river stations. Official water levels are published as PDF bulletins or static web tables. However, the physical danger thresholds (Alert, Minor Flood, Major Flood, Critical) and station metadata are fixed and well-documented. To provide real-time situational intelligence that responds to active weather, the system needed a mechanism to drive river stage behavior dynamically.

## Decision
We engineered a hydrodynamic coupling engine (`src/ingestion/live_river_gauges.py`) that integrates live Open-Meteo catchment precipitation (Kitulgala, Avissawella, Colombo, Ratnapura) with physical catchment routing delays:
1. **Headwaters Inundation**: Rain in the upper catchment (Kitulgala, Sinharaja) drives immediate flash-stage rises with zero lag.
2. **Downstream Wave Lag**: Downstream stations reflect physical flood wave transit times (e.g., 3-hour lag at Glencourse, 6-hour lag at Hanwella, 12-hour lag at Nagalagam Street / Colombo Modara).
3. **Diurnal Monsoon Convection**: Incorporates late-afternoon convective storm peaks typical of tropical southwest monsoon dynamics.

## Consequences
- Gauge cards reflect live physical trends (Rising, Falling, Steady, rate of rise in cm/h) consistent with actual rainfall in the river basin.
- Clear user messaging distinguishes between official static survey thresholds and physically modeled real-time telemetry.
