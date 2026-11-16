import React, { useState } from 'react';
import { 
  Language, 
  AppMode,
  FloodEvent, 
  BasinId, 
  ZonalStatsSummary, 
  GNDProperties, 
  RoadProperties, 
  FacilityProperties, 
  RiverGaugeStation,
  WeatherTelemetry,
  SelectedEntity 
} from '../types';
import { translations } from '../i18n/translations';
import { 
  BarChart3, 
  AlertTriangle, 
  Route, 
  Building2, 
  Users, 
  Waves, 
  X, 
  MapPin, 
  Radio,
  CloudRain,
  TrendingUp,
  TrendingDown,
  Gauge,
  Hospital,
  Home,
  ShieldAlert
} from 'lucide-react';
import { LiveGaugeCard } from './LiveGaugeCard';

interface AnalyticsDrawerProps {
  language: Language;
  appMode: AppMode;
  floodEvent: FloodEvent;
  basin: BasinId;
  currentStage: number;
  zonalStats: ZonalStatsSummary | null;
  selectedEntity: SelectedEntity;
  onClearSelectedEntity: () => void;
  onSelectGND: (gnd: GNDProperties) => void;
  onSelectRoad: (road: RoadProperties) => void;
  onSelectFacility: (facility: FacilityProperties) => void;
  onSelectGauge: (gauge: RiverGaugeStation) => void;
  roadsList: RoadProperties[];
  facilitiesList: FacilityProperties[];
  gndList: GNDProperties[];
  riverGauges: RiverGaugeStation[];
  weatherFeed: WeatherTelemetry | null;
  onClose?: () => void;
}

export const AnalyticsDrawer: React.FC<AnalyticsDrawerProps> = ({
  language,
  appMode,
  floodEvent,
  basin,
  currentStage,
  zonalStats,
  selectedEntity,
  onClearSelectedEntity,
  onSelectGND,
  onSelectRoad,
  onSelectFacility,
  onSelectGauge,
  roadsList,
  facilitiesList,
  gndList,
  riverGauges,
  weatherFeed,
  onClose,
}) => {
  const t = translations[language];
  const [activeTab, setActiveTab] = useState<'overview' | 'gauges' | 'roads' | 'weather'>('overview');

  const isJune = floodEvent === 'june_2024';

  const getLocalizedName = (item: any) => {
    if (language === 'si' && item.name_si) return item.name_si;
    if (language === 'ta' && item.name_ta) return item.name_ta;
    return item.name_en || item.name || item.station_name || '';
  };

  return (
    <div className="w-full md:w-96 lg:w-[410px] h-full bg-slate-950/85 backdrop-blur-2xl border border-white/15 rounded-3xl shadow-[0_25px_60px_rgba(0,0,0,0.9)] flex flex-col z-20 select-none overflow-hidden text-white">
      {/* Drawer Header */}
      <div className="p-3.5 border-b border-white/10 flex items-center justify-between shrink-0">
        <div className="flex items-center space-x-2">
          <BarChart3 size={18} className="text-cyan-400" />
          <h2 className="font-bold text-sm tracking-tight text-white">
            {t.analyticsTitle}
          </h2>
        </div>

        {/* Navigation Tabs */}
        <div className="flex items-center space-x-1">
          <div className="flex items-center bg-white/5 border border-white/10 rounded-full p-0.5 text-xs">
            <button
              onClick={() => setActiveTab('overview')}
              className={`px-2 py-0.5 rounded-full transition-colors font-medium text-[11px] ${
                activeTab === 'overview' ? 'bg-white/20 text-white font-bold' : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Overview
            </button>
            <button
              onClick={() => setActiveTab('gauges')}
              className={`px-2 py-0.5 rounded-full transition-colors font-medium text-[11px] flex items-center space-x-1 ${
                activeTab === 'gauges' ? 'bg-cyan-500/30 text-cyan-300 font-bold' : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <Radio size={10} className="text-cyan-300" />
              <span>Gauges</span>
            </button>
            <button
              onClick={() => setActiveTab('roads')}
              className={`px-2 py-0.5 rounded-full transition-colors font-medium text-[11px] ${
                activeTab === 'roads' ? 'bg-rose-500/30 text-rose-300 font-bold' : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Roads
            </button>
            <button
              onClick={() => setActiveTab('weather')}
              className={`px-2 py-0.5 rounded-full transition-colors font-medium text-[11px] flex items-center space-x-1 ${
                activeTab === 'weather' ? 'bg-indigo-500/30 text-indigo-300 font-bold' : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <CloudRain size={10} />
              <span>Rain</span>
            </button>
          </div>

          {onClose && (
            <button
              onClick={onClose}
              className="p-1 rounded-full text-slate-400 hover:text-white hover:bg-white/10 transition-colors"
              aria-label="Close Analytics Sheet"
            >
              <X size={15} />
            </button>
          )}
        </div>
      </div>

      {/* Live Basin Status Banner */}
      <div className="mx-3 mt-3 p-3 rounded-2xl border bg-gradient-to-r from-slate-900 to-amber-950/40 border-amber-500/50 shadow-lg flex items-start space-x-2.5">
        <div className="p-1.5 rounded-xl bg-amber-500/20 text-amber-400 mt-0.5 shrink-0">
          <AlertTriangle size={15} className="animate-pulse" />
        </div>
        <div className="text-[11px] leading-snug">
          <div className="flex items-center space-x-1.5 font-bold text-amber-300 tracking-wide uppercase">
            <span>Kelani & Kalu Basins</span>
            <span className="text-[9px] px-1.5 py-0.2 rounded-full bg-amber-900/80 text-amber-200 border border-amber-700 font-mono">
              MODERATE RISK
            </span>
          </div>
          <div className="text-slate-300 mt-0.5 font-normal">
            Kelani River elevated near Hanwella (Minor Flood). Colombo Lowline clear.
          </div>
        </div>
      </div>

      {/* Selected Entity Card */}
      {selectedEntity && (
        <div className="m-3">
          {selectedEntity.type === 'gauge' ? (
            <LiveGaugeCard
              language={language}
              gauge={selectedEntity.data}
              onClose={onClearSelectedEntity}
            />
          ) : (
            <div className="p-3 bg-navy-900/90 border border-sky-500/50 rounded-xl shadow-xl shrink-0 animate-in fade-in">
              <div className="flex items-start justify-between">
                <div className="flex items-center space-x-2">
                  <span className="p-1.5 rounded-lg bg-sky-500/20 text-sky-400">
                    {selectedEntity.type === 'gnd' && <MapPin size={16} />}
                    {selectedEntity.type === 'road' && <Route size={16} />}
                    {selectedEntity.type === 'facility' && <Building2 size={16} />}
                  </span>
                  <div>
                    <span className="text-[10px] font-semibold tracking-wider uppercase text-sky-400">
                      {selectedEntity.type.toUpperCase()}
                    </span>
                    <h4 className="text-xs font-bold text-white leading-tight">
                      {getLocalizedName(selectedEntity.data)}
                    </h4>
                  </div>
                </div>
                <button
                  onClick={onClearSelectedEntity}
                  className="p-1 rounded text-slate-400 hover:text-white"
                >
                  <X size={14} />
                </button>
              </div>

              {selectedEntity.type === 'road' && (
                <div className="mt-2 text-xs text-slate-300 space-y-1">
                  <div className="flex justify-between">
                    <span className="text-slate-400">{t.length}:</span>
                    <span className="font-bold text-rose-400 font-mono">{selectedEntity.data.severed_length_km} km</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">{t.status}:</span>
                    <span className="text-rose-300 font-semibold">{selectedEntity.data.status}</span>
                  </div>
                </div>
              )}

              {selectedEntity.type === 'facility' && (
                <div className="mt-2 text-xs text-slate-300 space-y-1">
                  <div className="flex justify-between">
                    <span className="text-slate-400">{t.category}:</span>
                    <span className="capitalize text-slate-200">{selectedEntity.data.category.replace('_', ' ')}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">{t.status}:</span>
                    <span className="text-emerald-300 font-semibold">{selectedEntity.data.status_june2024}</span>
                  </div>
                  <div className="text-[11px] text-slate-400">{selectedEntity.data.address}</div>
                </div>
              )}

              {selectedEntity.type === 'gnd' && (
                <div className="mt-2 text-xs text-slate-300 space-y-1">
                  <div className="flex justify-between">
                    <span className="text-slate-400">{t.district}:</span>
                    <span>{selectedEntity.data.dsd_name} DSD • {selectedEntity.data.district}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">{t.submergedRoads}:</span>
                    <span className="font-bold text-rose-400">{selectedEntity.data.roads_submerged_km_june2024} km</span>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Main Drawer Scrollable Content */}
      <div className="flex-1 overflow-y-auto p-3.5 space-y-3.5">
        {/* TAB 1: OVERVIEW */}
        {activeTab === 'overview' && (
          <>
            {/* Live Operational Status Banner */}
            <div className="bg-gradient-to-r from-rose-950/70 via-navy-900 to-navy-950 border border-rose-800/60 rounded-xl p-3 shadow-lg">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <span className="relative flex h-2.5 w-2.5">
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-rose-400 opacity-75"></span>
                    <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-rose-500"></span>
                  </span>
                  <span className="font-bold text-xs text-rose-300 uppercase tracking-wider">
                    {appMode === 'live' ? 'Live Telemetry Active' : 'Historical Benchmark'}
                  </span>
                </div>
                <span className="text-[10px] font-mono text-slate-400">
                  {new Date().toLocaleTimeString()}
                </span>
              </div>
              <div className="mt-1 text-xs text-slate-300">
                {appMode === 'live'
                  ? 'Monitoring 11 river gauges across Kelani & Kalu basins with 30m HAND stage simulation.'
                  : 'Viewing validated historical Sentinel-1 radar footprints for disaster verification.'}
              </div>
            </div>

            {/* Quick KPI Metric Cards */}
            <div className="grid grid-cols-2 gap-2">
              <div className="bg-navy-900/90 border border-navy-800 rounded-xl p-2.5 shadow-lg">
                <span className="text-[10px] text-slate-400 block">{t.submergedRoads}</span>
                <div className="flex items-baseline space-x-1 mt-0.5">
                  <span className="text-xl font-bold font-mono text-rose-400">
                    {appMode === 'live' ? (currentStage === 0 ? '0.00' : (currentStage === 1 ? '0.44' : (currentStage === 2 ? '1.83' : (currentStage === 3 ? '5.12' : '8.35')))) : '184.6'}
                  </span>
                  <span className="text-[10px] text-slate-400">km</span>
                </div>
              </div>

              <div className="bg-navy-900/90 border border-navy-800 rounded-xl p-2.5 shadow-lg">
                <span className="text-[10px] text-slate-400 block">{t.severedBridges}</span>
                <div className="flex items-baseline space-x-1 mt-0.5">
                  <span className="text-xl font-bold font-mono text-amber-400">
                    {appMode === 'live' ? (currentStage === 0 ? '0' : (currentStage === 1 ? '0' : (currentStage === 2 ? '1' : (currentStage === 3 ? '3' : '4')))) : '27'}
                  </span>
                  <span className="text-[10px] text-slate-400">bridges</span>
                </div>
              </div>

              <div className="bg-navy-900/90 border border-navy-800 rounded-xl p-2.5 shadow-lg">
                <span className="text-[10px] text-slate-400 block">Active Alert Gauges</span>
                <div className="flex items-baseline space-x-1 mt-0.5">
                  <span className="text-xl font-bold font-mono text-cyan-300">
                    {riverGauges.filter((g) => {
                      const s = g.status || g.status_label || '';
                      return s.includes('Alert') || s.includes('Flood') || s.includes('Critical');
                    }).length}
                  </span>
                  <span className="text-[10px] text-slate-400">/ 11 stations</span>
                </div>
              </div>

              <div className="bg-navy-900/90 border border-navy-800 rounded-xl p-2.5 shadow-lg">
                <span className="text-[10px] text-slate-400 block">Peak 24h Rain</span>
                <div className="flex items-baseline space-x-1 mt-0.5">
                  <span className="text-xl font-bold font-mono text-indigo-300">112.0</span>
                  <span className="text-[10px] text-slate-400">mm (Sinharaja)</span>
                </div>
              </div>
            </div>

            {/* Top Impacted DSDs */}
            {zonalStats?.top_impacted_dsds && (
              <div className="space-y-1.5">
                <h4 className="text-xs font-bold text-white tracking-tight flex items-center space-x-1.5">
                  <AlertTriangle size={13} className="text-amber-400" />
                  <span>{t.topDSDs}</span>
                </h4>

                <div className="space-y-1">
                  {zonalStats.top_impacted_dsds.slice(0, 4).map((dsd, idx) => (
                    <div
                      key={idx}
                      className="bg-navy-900/70 border border-navy-800 rounded-xl p-2 flex items-center justify-between text-xs"
                    >
                      <div>
                        <div className="font-semibold text-white">{dsd.dsd_name}</div>
                        <div className="text-[10px] text-slate-400">{dsd.district}</div>
                      </div>
                      <div className="text-right">
                        <span className="font-bold font-mono text-rose-400 text-xs">
                          {dsd.june_2024_submerged_road_km} km
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </>
        )}

        {/* TAB 2: LIVE RIVER GAUGES */}
        {activeTab === 'gauges' && (
          <div className="space-y-2">
            <div className="flex items-center justify-between pb-1 border-b border-navy-800">
              <h4 className="text-xs font-bold text-white flex items-center space-x-1.5">
                <Radio size={14} className="text-cyan-400 animate-pulse" />
                <span>{t.gaugesTitle}</span>
              </h4>
              <span className="text-[10px] font-mono text-cyan-400">{riverGauges.length} Active</span>
            </div>

            <div className="space-y-1.5">
              {riverGauges.map((gauge) => {
                const s = gauge.status || gauge.status_label || '';
                const isAlert = s.includes('Alert') || s.includes('Flood') || s.includes('Critical');
                return (
                  <button
                    key={gauge.station_id}
                    onClick={() => onSelectGauge(gauge)}
                    className="w-full text-left bg-navy-900/80 hover:bg-navy-850 border border-navy-800 hover:border-cyan-500/50 rounded-xl p-2.5 transition-all group"
                  >
                    <div className="flex items-center justify-between">
                      <div>
                        <div className="text-xs font-bold text-white group-hover:text-cyan-300 transition-colors">
                          {getLocalizedName(gauge)}
                        </div>
                        <div className="text-[10px] text-slate-400">
                          {gauge.river} • {gauge.location}
                        </div>
                      </div>

                      <div className="text-right">
                        <div className="flex items-baseline space-x-1 justify-end">
                          <span className="text-sm font-black font-mono text-white">
                            {gauge.current_stage_m.toFixed(2)}
                          </span>
                          <span className="text-[10px] text-slate-400">m</span>
                        </div>
                        <span className={`text-[9px] font-bold px-1.5 py-0.2 rounded-full inline-block ${
                          isAlert
                            ? 'bg-rose-950 text-rose-300 border border-rose-800'
                            : 'bg-emerald-950 text-emerald-300 border border-emerald-800'
                        }`}>
                          {gauge.status}
                        </span>
                      </div>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>
        )}

        {/* TAB 3: SEVERED ARTERIES */}
        {activeTab === 'roads' && (
          <div className="space-y-1.5">
            <h4 className="text-xs font-bold text-white flex items-center space-x-1.5 pb-1">
              <Route size={14} className="text-rose-400" />
              <span>{t.severedRoadsWatchlist}</span>
            </h4>

            {roadsList.map((road, idx) => (
              <button
                key={idx}
                onClick={() => onSelectRoad(road)}
                className="w-full text-left bg-navy-900/80 hover:bg-navy-850 border border-navy-800 hover:border-sky-500/50 rounded-xl p-2 transition-all"
              >
                <div className="flex items-center justify-between text-xs">
                  <div>
                    <div className="font-semibold text-white">{getLocalizedName(road)}</div>
                    <div className="text-[10px] text-slate-400">{road.district}</div>
                  </div>
                  <div className="text-right">
                    <span className="font-bold font-mono text-rose-400 text-xs">
                      {road.severed_length_km} km
                    </span>
                  </div>
                </div>
              </button>
            ))}
          </div>
        )}

        {/* TAB 4: WEATHER TELEMETRY */}
        {activeTab === 'weather' && weatherFeed && (
          <div className="space-y-2">
            <div className="bg-navy-900/80 border border-navy-800 rounded-xl p-2.5 text-xs">
              <span className="text-[10px] text-slate-400 block mb-0.5">Synoptic Situation</span>
              <div className="font-semibold text-white">{weatherFeed.synoptic_situation}</div>
            </div>

            <div className="space-y-1.5">
              <h5 className="text-[11px] font-bold text-slate-300 flex items-center space-x-1">
                <CloudRain size={13} className="text-indigo-400" />
                <span>Catchment Rainfall (Past 24h)</span>
              </h5>

              {weatherFeed.key_catchment_stations.map((st, idx) => (
                <div key={idx} className="bg-navy-900/70 border border-navy-800 rounded-xl p-2 text-xs flex justify-between items-center">
                  <div>
                    <div className="font-semibold text-white">{st.station}</div>
                    <div className="text-[10px] text-indigo-300">{st.condition}</div>
                  </div>
                  <div className="text-right">
                    <span className="font-bold font-mono text-sm text-cyan-300">{st.rainfall_24h_mm}</span>
                    <span className="text-[10px] text-slate-400 ml-1">mm</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
