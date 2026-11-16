import React from 'react';
import { LayerVisibility, Language, FloodEvent, AppMode, BasemapId } from '../types';
import { translations } from '../i18n/translations';
import { 
  Layers, 
  X, 
  Eye, 
  EyeOff, 
  Waves, 
  Mountain, 
  Route, 
  Building2, 
  Map, 
  Radio,
  Satellite,
  CloudRain,
  SunMedium
} from 'lucide-react';

interface LayerControlPanelProps {
  language: Language;
  appMode: AppMode;
  floodEvent: FloodEvent;
  visibility: LayerVisibility;
  onToggleLayer: (layer: keyof LayerVisibility, value?: any) => void;
  onClose: () => void;
}

export const LayerControlPanel: React.FC<LayerControlPanelProps> = ({
  language,
  appMode,
  floodEvent,
  visibility,
  onToggleLayer,
  onClose,
}) => {
  const t = translations[language];

  return (
    <div className="w-80 sm:w-88 bg-slate-950/95 backdrop-blur-2xl border border-cyan-500/30 rounded-2xl shadow-2xl p-4 flex flex-col max-h-[85vh] overflow-y-auto select-none">
      {/* Header */}
      <div className="flex items-center justify-between pb-3 border-b border-slate-800">
        <div className="flex items-center space-x-2">
          <Layers size={18} className="text-cyan-400" />
          <h3 className="font-semibold text-sm text-white tracking-tight">
            {t.layersTitle}
          </h3>
        </div>
        <button
          onClick={onClose}
          className="p-1 rounded-lg hover:bg-slate-800 text-slate-400 hover:text-white transition-colors"
          aria-label={t.close}
        >
          <X size={16} />
        </button>
      </div>

      {/* Basemap Selection */}
      <div className="mt-3 bg-slate-900/80 rounded-xl p-3 border border-slate-800">
        <div className="text-[11px] font-bold text-slate-300 uppercase tracking-wider mb-2 flex items-center space-x-1">
          <Map size={12} className="text-cyan-400" />
          <span>{t.basemapTitle}</span>
        </div>
        <div className="grid grid-cols-3 gap-1.5 text-xs font-semibold">
          <button
            onClick={() => onToggleLayer('basemap', 'satellite')}
            className={`py-1.5 px-2 rounded-lg transition-all text-center ${
              visibility.basemap === 'satellite'
                ? 'bg-emerald-600 text-white font-bold shadow-md shadow-emerald-950'
                : 'bg-slate-800/80 text-slate-300 hover:text-white'
            }`}
          >
            🛰️ {t.satelliteBasemap.split(' ')[0]}
          </button>
          <button
            onClick={() => onToggleLayer('basemap', 'dark')}
            className={`py-1.5 px-2 rounded-lg transition-all text-center ${
              visibility.basemap === 'dark'
                ? 'bg-sky-600 text-white font-bold shadow-md shadow-sky-950'
                : 'bg-slate-800/80 text-slate-300 hover:text-white'
            }`}
          >
            🌙 {t.darkBasemap.split(' ')[0]}
          </button>
          <button
            onClick={() => onToggleLayer('basemap', 'terrain')}
            className={`py-1.5 px-2 rounded-lg transition-all text-center ${
              visibility.basemap === 'terrain'
                ? 'bg-amber-600 text-white font-bold shadow-md shadow-amber-950'
                : 'bg-slate-800/80 text-slate-300 hover:text-white'
            }`}
          >
            🏔️ {t.terrainBasemap.split(' ')[0]}
          </button>
        </div>
      </div>

      {/* Layer Toggles Stack */}
      <div className="mt-3 space-y-2.5">
        {/* True 3D Terrain Mesh Toggle */}
        <div className="bg-slate-900/80 rounded-xl p-3 border border-slate-800 hover:border-slate-700 transition-colors">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2.5">
              <div className="p-1.5 rounded-lg bg-teal-500/20 text-teal-400">
                <Mountain size={16} />
              </div>
              <div>
                <div className="text-xs font-semibold text-white">
                  {t.terrain3dMesh}
                </div>
                <div className="text-[10px] text-teal-300 font-mono">
                  Mapzen/AWS Terrarium DEM (1.8x)
                </div>
              </div>
            </div>
            <button
              onClick={() => onToggleLayer('terrain3d', !visibility.terrain3d)}
              className={`p-1.5 rounded-lg transition-colors ${
                visibility.terrain3d ? 'text-teal-400 bg-teal-950 border border-teal-800/60' : 'text-slate-500 hover:text-slate-300'
              }`}
            >
              {visibility.terrain3d ? <Eye size={16} /> : <EyeOff size={16} />}
            </button>
          </div>
        </div>

        {/* Dynamic Hillshade Layer */}
        <div className="bg-slate-900/80 rounded-xl p-3 border border-slate-800 hover:border-slate-700 transition-colors">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2.5">
              <div className="p-1.5 rounded-lg bg-indigo-500/20 text-indigo-400">
                <SunMedium size={16} />
              </div>
              <div>
                <div className="text-xs font-semibold text-white">
                  {t.hillshadingLayer}
                </div>
                <div className="text-[10px] text-indigo-300 font-mono">
                  Ridge & Valley Shadow Depth
                </div>
              </div>
            </div>
            <button
              onClick={() => onToggleLayer('hillshade', !visibility.hillshade)}
              className={`p-1.5 rounded-lg transition-colors ${
                visibility.hillshade ? 'text-indigo-400 bg-indigo-950 border border-indigo-800/60' : 'text-slate-500 hover:text-slate-300'
              }`}
            >
              {visibility.hillshade ? <Eye size={16} /> : <EyeOff size={16} />}
            </button>
          </div>
        </div>

        {/* RainViewer Live Weather Radar */}
        <div className="bg-slate-900/80 rounded-xl p-3 border border-blue-900/60 hover:border-blue-700 transition-colors">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2.5">
              <div className="p-1.5 rounded-lg bg-blue-500/20 text-blue-400">
                <CloudRain size={16} className="animate-bounce" />
              </div>
              <div>
                <div className="text-xs font-semibold text-white">
                  {t.liveWeatherRadar}
                </div>
                <div className="text-[10px] text-blue-300 font-mono">
                  Precipitation Mosaic (dBZ)
                </div>
              </div>
            </div>
            <button
              onClick={() => onToggleLayer('liveRadar', !visibility.liveRadar)}
              className={`p-1.5 rounded-lg transition-colors ${
                visibility.liveRadar ? 'text-blue-400 bg-blue-950 border border-blue-800/60' : 'text-slate-500 hover:text-slate-300'
              }`}
            >
              {visibility.liveRadar ? <Eye size={16} /> : <EyeOff size={16} />}
            </button>
          </div>
        </div>

        {/* Live Gauges Layer (in live mode) */}
        {appMode === 'live' && (
          <div className="bg-slate-900/80 rounded-xl p-3 border border-cyan-800/50 hover:border-cyan-700 transition-colors">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2.5">
                <div className="p-1.5 rounded-lg bg-cyan-500/20 text-cyan-400">
                  <Radio size={16} className="animate-pulse" />
                </div>
                <div>
                  <div className="text-xs font-semibold text-white">
                    {t.liveGaugesLayer}
                  </div>
                  <div className="text-[10px] text-cyan-300 font-mono">
                    Dept of Irrigation Telemetry
                  </div>
                </div>
              </div>
              <button
                onClick={() => onToggleLayer('liveGauges', !visibility.liveGauges)}
                className={`p-1.5 rounded-lg transition-colors ${
                  visibility.liveGauges ? 'text-cyan-400 bg-cyan-950 border border-cyan-800/60' : 'text-slate-500 hover:text-slate-300'
                }`}
              >
                {visibility.liveGauges ? <Eye size={16} /> : <EyeOff size={16} />}
              </button>
            </div>
          </div>
        )}

        {/* Orbit Swath Layer (in live mode) */}
        {appMode === 'live' && (
          <div className="bg-slate-900/80 rounded-xl p-3 border border-purple-800/50 hover:border-purple-700 transition-colors">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2.5">
                <div className="p-1.5 rounded-lg bg-purple-500/20 text-purple-400">
                  <Satellite size={16} />
                </div>
                <div>
                  <div className="text-xs font-semibold text-white">
                    {t.orbitLayer}
                  </div>
                  <div className="text-[10px] text-purple-300 font-mono">
                    Sentinel-1 Track 19 Swath
                  </div>
                </div>
              </div>
              <button
                onClick={() => onToggleLayer('orbitGroundTrack', !visibility.orbitGroundTrack)}
                className={`p-1.5 rounded-lg transition-colors ${
                  visibility.orbitGroundTrack ? 'text-purple-400 bg-purple-950 border border-purple-800/60' : 'text-slate-500 hover:text-slate-300'
                }`}
              >
                {visibility.orbitGroundTrack ? <Eye size={16} /> : <EyeOff size={16} />}
              </button>
            </div>
          </div>
        )}

        {/* Historical Flood SAR (in archive mode) */}
        {appMode === 'archive' && (
          <div className="bg-slate-900/80 rounded-xl p-3 border border-slate-800 hover:border-slate-700 transition-colors">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2.5">
                <div className={`p-1.5 rounded-lg ${floodEvent === 'june_2024' ? 'bg-sky-500/20 text-sky-400' : 'bg-purple-500/20 text-purple-400'}`}>
                  <Waves size={16} />
                </div>
                <div>
                  <div className="text-xs font-semibold text-white">
                    {t.historicalFloodSar}
                  </div>
                  <div className="text-[10px] text-slate-400">
                    {floodEvent === 'june_2024' ? 'June 2024 Sentinel-1' : 'May 2016 Cyclone Roanu'}
                  </div>
                </div>
              </div>
              <button
                onClick={() => onToggleLayer('floodSar', !visibility.floodSar)}
                className={`p-1.5 rounded-lg transition-colors ${
                  visibility.floodSar ? 'text-sky-400 bg-sky-950 border border-sky-800/60' : 'text-slate-500 hover:text-slate-300'
                }`}
              >
                {visibility.floodSar ? <Eye size={16} /> : <EyeOff size={16} />}
              </button>
            </div>
          </div>
        )}

        {/* Terrain Susceptibility (HAND) */}
        <div className="bg-slate-900/80 rounded-xl p-3 border border-slate-800 hover:border-slate-700 transition-colors">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2.5">
              <div className="p-1.5 rounded-lg bg-orange-500/20 text-orange-400">
                <Mountain size={16} />
              </div>
              <div>
                <div className="text-xs font-semibold text-white">
                  {t.terrainSusceptibility}
                </div>
                <div className="text-[10px] text-slate-400">
                  30m DEM Gravity Drainage
                </div>
              </div>
            </div>
            <button
              onClick={() => onToggleLayer('handSusceptibility', !visibility.handSusceptibility)}
              className={`p-1.5 rounded-lg transition-colors ${
                visibility.handSusceptibility ? 'text-orange-400 bg-orange-950 border border-orange-800/60' : 'text-slate-500 hover:text-slate-300'
              }`}
            >
              {visibility.handSusceptibility ? <Eye size={16} /> : <EyeOff size={16} />}
            </button>
          </div>
        </div>

        {/* Submerged Roads & Severed Transit */}
        <div className="bg-slate-900/80 rounded-xl p-3 border border-slate-800 hover:border-slate-700 transition-colors">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2.5">
              <div className="p-1.5 rounded-lg bg-rose-500/20 text-rose-400">
                <Route size={16} />
              </div>
              <div>
                <div className="text-xs font-semibold text-white">
                  {t.submergedCorridors}
                </div>
                <div className="text-[10px] text-slate-400">
                  OSM Network Overlays
                </div>
              </div>
            </div>
            <button
              onClick={() => onToggleLayer('severedRoads', !visibility.severedRoads)}
              className={`p-1.5 rounded-lg transition-colors ${
                visibility.severedRoads ? 'text-rose-400 bg-rose-950 border border-rose-800/60' : 'text-slate-500 hover:text-slate-300'
              }`}
            >
              {visibility.severedRoads ? <Eye size={16} /> : <EyeOff size={16} />}
            </button>
          </div>
        </div>

        {/* Critical Community Facilities */}
        <div className="bg-slate-900/80 rounded-xl p-3 border border-slate-800 hover:border-slate-700 transition-colors">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2.5">
              <div className="p-1.5 rounded-lg bg-emerald-500/20 text-emerald-400">
                <Building2 size={16} />
              </div>
              <div>
                <div className="text-xs font-semibold text-white">
                  {t.criticalFacilities}
                </div>
                <div className="text-[10px] text-slate-400">
                  Hospitals, Evac Camps, Worship
                </div>
              </div>
            </div>
            <button
              onClick={() => onToggleLayer('criticalFacilities', !visibility.criticalFacilities)}
              className={`p-1.5 rounded-lg transition-colors ${
                visibility.criticalFacilities ? 'text-emerald-400 bg-emerald-950 border border-emerald-800/60' : 'text-slate-500 hover:text-slate-300'
              }`}
            >
              {visibility.criticalFacilities ? <Eye size={16} /> : <EyeOff size={16} />}
            </button>
          </div>
        </div>

        {/* GND Boundaries */}
        <div className="bg-slate-900/80 rounded-xl p-3 border border-slate-800 hover:border-slate-700 transition-colors">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2.5">
              <div className="p-1.5 rounded-lg bg-slate-500/20 text-slate-300">
                <Map size={16} />
              </div>
              <div>
                <div className="text-xs font-semibold text-white">
                  {t.gndBoundaries}
                </div>
                <div className="text-[10px] text-slate-400">
                  UN OCHA P-Codes
                </div>
              </div>
            </div>
            <button
              onClick={() => onToggleLayer('gndBoundaries', !visibility.gndBoundaries)}
              className={`p-1.5 rounded-lg transition-colors ${
                visibility.gndBoundaries ? 'text-sky-400 bg-sky-950 border border-sky-800/60' : 'text-slate-500 hover:text-slate-300'
              }`}
            >
              {visibility.gndBoundaries ? <Eye size={16} /> : <EyeOff size={16} />}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
