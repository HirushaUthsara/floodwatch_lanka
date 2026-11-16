export type Language = 'en' | 'si' | 'ta';

export type AppMode = 'live' | 'archive';

export type FloodEvent = 'june_2024' | 'may_2016';

export type BasinId = 'all' | 'kelani' | 'kalu';

export type CameraPreset = 
  | 'island'
  | 'kelani'
  | 'kalu'
  | 'delta'
  | 'tactical_overhead'
  | 'perspective_3d'
  | 'delta_focus'
  | 'highland_focus';

export interface FloodTooltipInfo {
  x: number;
  y: number;
  stageName: string;
  waterDepthM: number;
  areaSqKm: number;
  riskLevel: string;
  basin: string;
  affectedRoadKm: number;
  affectedBridges: number;
}

export type BasemapId = 'satellite' | 'dark' | 'terrain';

export interface LayerVisibility {
  basemap: BasemapId;
  terrain3d: boolean;
  hillshade: boolean;
  liveRadar: boolean;
  floodSar: boolean;
  handSusceptibility: boolean;
  handTier: 'all' | 'tier1' | 'tier2';
  severedRoads: boolean;
  roadTier1: boolean;
  roadTier2: boolean;
  roadTier3: boolean;
  severedBridgesOnly: boolean;
  criticalFacilities: boolean;
  facilityCategory: 'all' | 'healthcare' | 'shelter_education' | 'community_worship' | 'emergency';
  gndBoundaries: boolean;
  liveGauges: boolean;
  orbitGroundTrack: boolean;
}

export interface RiverGaugeStation {
  station_id: string;
  name?: string;
  station_name: string;
  name_si?: string;
  station_name_si?: string;
  name_ta?: string;
  station_name_ta?: string;
  river: string;
  basin: string;
  location: string;
  coords: [number, number];
  coordinates?: [number, number];
  current_stage_m: number;
  current_stage_ft?: number;
  alert_level_m: number;
  minor_flood_m: number;
  major_flood_m: number;
  critical_crest_m: number;
  rate_of_rise_cm_hr: number;
  rate_of_change_m_hr?: number;
  trend: string;
  status: string;
  status_code?: string;
  status_label?: string;
  status_color: string;
  marker_color?: string;
  tidal_lock_risk?: string;
  hydrograph_24h: any[];
}

export interface OrbitTrackerInfo {
  satellite: string;
  mission_agency: string;
  constellation_status: string;
  current_orbit_number: number;
  pass_type: string;
  relative_track: number;
  radar_mode: string;
  swath_width_km: number;
  next_overpass_utc: string;
  next_overpass_local_sl: string;
  countdown_seconds_initial: number;
  cdse_stac_endpoint: string;
}

export interface WeatherTelemetry {
  generated_at: string;
  provider: string;
  synoptic_situation: string;
  monsoon_phase: string;
  satellite_radar_composite: {
    cloud_top_temperature_c: number;
    convective_available_potential_energy_j_kg: number;
    radar_reflectivity_dbz: number;
    estimated_rain_rate_mm_hr: number;
  };
  key_catchment_stations: Array<{
    station: string;
    coords: [number, number];
    rainfall_24h_mm: number;
    rainfall_1h_mm: number;
    condition: string;
    alert: string;
  }>;
}

export interface GNDProperties {
  pcode: string;
  name_en: string;
  name_si: string;
  name_ta: string;
  dsd_name: string;
  district: string;
  basin: string;
  population: number;
  roads_submerged_km_june2024: number;
  roads_submerged_km_may2016: number;
  facilities_inundated_june2024: number;
  facilities_inundated_may2016: number;
  risk_level: 'Critical' | 'High' | 'Moderate';
  center: [number, number];
}

export interface RoadProperties {
  name: string;
  name_si?: string;
  name_ta?: string;
  tier: number;
  tier_label?: string;
  is_bridge: boolean;
  severed_length_km: number;
  water_depth_est_m?: number;
  district?: string;
  status?: string;
  hazard_level?: string;
}

export interface FacilityProperties {
  name: string;
  name_si?: string;
  name_ta?: string;
  category: 'healthcare' | 'shelter_education' | 'community_worship' | 'emergency';
  status_june2024: string;
  status_may2016: string;
  inundated_june2024: boolean;
  inundated_may2016: boolean;
  capacity?: string;
  address?: string;
  coords?: [number, number];
}

export interface ZonalStatsSummary {
  metadata: {
    generated_at: string;
    dataset_version: string;
    pilot_basins: string[];
    calculation_crs: string;
    data_sources: string[];
  };
  basin_aggregates: {
    [key: string]: {
      basin_name: string;
      basin_name_si: string;
      basin_name_ta: string;
      basin_area_sqkm: number;
      districts: string[];
      june_2024: {
        inundated_sqkm: number;
        severed_roads_total_km: number;
        severed_tier1_primary_km: number;
        severed_tier2_secondary_km: number;
        severed_tier3_local_km: number;
        severed_bridges_count: number;
        inundated_facilities_count: number;
        affected_population_estimate: number;
      };
      may_2016: {
        inundated_sqkm: number;
        severed_roads_total_km: number;
        severed_tier1_primary_km: number;
        severed_tier2_secondary_km: number;
        severed_tier3_local_km: number;
        severed_bridges_count: number;
        inundated_facilities_count: number;
        affected_population_estimate: number;
      };
    };
  };
  top_impacted_dsds: Array<{
    dsd_name: string;
    district: string;
    basin: string;
    june_2024_submerged_road_km: number;
    may_2016_submerged_road_km: number;
    june_2024_inundated_facilities: number;
    critical_arteries: string[];
    vulnerability_score: string;
  }>;
}

export type SelectedEntity = 
  | { type: 'gnd'; data: GNDProperties }
  | { type: 'road'; data: RoadProperties }
  | { type: 'facility'; data: FacilityProperties }
  | { type: 'gauge'; data: RiverGaugeStation }
  | { type: 'flood'; data: any }
  | null;
