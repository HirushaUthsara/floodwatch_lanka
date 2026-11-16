import React from 'react';
import { BasemapId, Language } from '../types';
import { translations } from '../i18n/translations';
import { Mountain, CloudRain, Check, Globe } from 'lucide-react';

interface BasemapSelectorProps {
  language: Language;
  activeBasemap: BasemapId;
  onSelectBasemap: (basemap: BasemapId) => void;
  terrain3d: boolean;
  onToggleTerrain3d: () => void;
  liveRadar: boolean;
  onToggleLiveRadar: () => void;
  radarTime?: string;
}

export const BasemapSelector: React.FC<BasemapSelectorProps> = ({
  language,
  activeBasemap,
  onSelectBasemap,
  terrain3d,
  onToggleTerrain3d,
  liveRadar,
  onToggleLiveRadar,
  radarTime,
}) => {
  const t = translations[language];

  return (
    <div className="flex items-center space-x-1.5 p-1 bg-slate-950/80 backdrop-blur-xl border border-cyan-500/30 rounded-2xl shadow-2xl select-none text-xs">
      {/* Satellite */}
      <button
        onClick={() => onSelectBasemap('satellite')}
        className={`flex items-center space-x-1.5 px-2.5 py-1.5 rounded-xl font-bold transition-all ${
          activeBasemap === 'satellite'
            ? 'bg-gradient-to-r from-emerald-600 to-teal-600 text-white shadow-lg shadow-emerald-950/50'
            : 'text-slate-300 hover:text-white hover:bg-slate-800/60'
        }`}
        title="Esri Photorealistic Satellite Orthophotos"
      >
        <span>🛰️</span>
        <span className="hidden sm:inline font-mono tracking-tight">{t.satelliteBasemap.split(' ')[0]}</span>
      </button>

      {/* Dark */}
      <button
        onClick={() => onSelectBasemap('dark')}
        className={`flex items-center space-x-1.5 px-2.5 py-1.5 rounded-xl font-bold transition-all ${
          activeBasemap === 'dark'
            ? 'bg-sky-600 text-white shadow-lg shadow-sky-950/50'
            : 'text-slate-300 hover:text-white hover:bg-slate-800/60'
        }`}
        title="Tactical Dark Mode"
      >
        <span>🌙</span>
        <span className="hidden sm:inline font-mono tracking-tight">{t.darkBasemap.split(' ')[0]}</span>
      </button>

      {/* 3D Topo */}
      <button
        onClick={() => onSelectBasemap('terrain')}
        className={`flex items-center space-x-1.5 px-2.5 py-1.5 rounded-xl font-bold transition-all ${
          activeBasemap === 'terrain'
            ? 'bg-amber-600 text-white shadow-lg shadow-amber-950/50'
            : 'text-slate-300 hover:text-white hover:bg-slate-800/60'
        }`}
        title="Esri 3D Topographic Terrain"
      >
        <span>🏔️</span>
        <span className="hidden sm:inline font-mono tracking-tight">{t.terrainBasemap.split(' ')[0]}</span>
      </button>

      <div className="h-4 w-[1px] bg-slate-700/80 mx-0.5" />

      {/* 3D Elevation Mesh Toggle */}
      <button
        onClick={onToggleTerrain3d}
        className={`flex items-center space-x-1.5 px-2.5 py-1.5 rounded-xl font-bold transition-all border ${
          terrain3d
            ? 'bg-cyan-500/20 text-cyan-300 border-cyan-500/60 shadow-[0_0_12px_rgba(6,182,212,0.4)]'
            : 'text-slate-400 hover:text-slate-200 border-transparent hover:bg-slate-800/60'
        }`}
        title="Toggle True 3D Elevation Terrain Mesh (1.8x Exaggeration)"
      >
        <Mountain size={13} className={terrain3d ? 'text-cyan-400' : ''} />
        <span className="hidden lg:inline font-mono">3D Mesh</span>
        {terrain3d && <Check size={11} className="text-cyan-300 ml-0.5 stroke-[3]" />}
      </button>

      {/* Live RainViewer Weather Radar Toggle */}
      <button
        onClick={onToggleLiveRadar}
        className={`flex items-center space-x-1.5 px-2.5 py-1.5 rounded-xl font-bold transition-all border ${
          liveRadar
            ? 'bg-blue-600/30 text-blue-300 border-blue-500/70 shadow-[0_0_12px_rgba(59,130,246,0.4)]'
            : 'text-slate-400 hover:text-slate-200 border-transparent hover:bg-slate-800/60'
        }`}
        title="Toggle Live RainViewer Weather Radar"
      >
        <CloudRain size={13} className={liveRadar ? 'text-blue-400 animate-bounce' : ''} />
        <span className="hidden lg:inline font-mono">Radar</span>
        {radarTime && liveRadar && (
          <span className="hidden xl:inline text-[9px] bg-blue-950/80 px-1 py-0.5 rounded text-blue-200 border border-blue-800">
            {radarTime}
          </span>
        )}
      </button>
    </div>
  );
};
