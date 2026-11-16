import React, { useState, useEffect } from 'react';
import { OrbitTrackerInfo, Language } from '../types';
import { translations } from '../i18n/translations';
import { Radio, Satellite, Clock, ExternalLink, ShieldCheck } from 'lucide-react';

interface OrbitTrackerHUDProps {
  language: Language;
  orbitInfo: OrbitTrackerInfo | null;
  orbitLayerVisible: boolean;
  onToggleOrbitLayer: () => void;
}

export const OrbitTrackerHUD: React.FC<OrbitTrackerHUDProps> = ({
  language,
  orbitInfo,
  orbitLayerVisible,
  onToggleOrbitLayer,
}) => {
  const t = translations[language];
  const [secondsRemaining, setSecondsRemaining] = useState(13280);

  useEffect(() => {
    if (orbitInfo?.countdown_seconds_initial) {
      setSecondsRemaining(orbitInfo.countdown_seconds_initial);
    }
  }, [orbitInfo]);

  // Live seconds countdown ticker
  useEffect(() => {
    const timer = setInterval(() => {
      setSecondsRemaining((prev) => (prev > 0 ? prev - 1 : 0));
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  const formatCountdown = (secs: number) => {
    const h = Math.floor(secs / 3600);
    const m = Math.floor((secs % 3600) / 60);
    const s = secs % 60;
    return `${h.toString().padStart(2, '0')}h ${m.toString().padStart(2, '0')}m ${s.toString().padStart(2, '0')}s`;
  };

  if (!orbitInfo) return null;

  return (
    <div className="bg-navy-950/90 backdrop-blur-xl border border-navy-700/80 rounded-2xl p-3 shadow-2xl flex items-center space-x-3 select-none text-xs">
      <div className="flex items-center space-x-2">
        <div className="w-8 h-8 rounded-xl bg-purple-500/20 text-purple-400 flex items-center justify-center border border-purple-500/30">
          <Satellite size={16} className="animate-pulse" />
        </div>
        <div>
          <div className="flex items-center space-x-1.5">
            <span className="font-bold text-white tracking-tight">{orbitInfo.satellite}</span>
            <span className="text-[9px] font-semibold px-1.5 py-0.2 rounded bg-emerald-950 text-emerald-300 border border-emerald-800/60">
              Active Orbit
            </span>
          </div>
          <div className="text-[10px] text-slate-400">
            {orbitInfo.pass_type} • Track {orbitInfo.relative_track}
          </div>
        </div>
      </div>

      <div className="border-l border-navy-800 pl-3">
        <div className="text-[10px] text-slate-400 flex items-center space-x-1">
          <Clock size={11} className="text-purple-400" />
          <span>{t.nextOverpass}</span>
        </div>
        <div className="font-mono font-bold text-sm text-purple-300">
          {formatCountdown(secondsRemaining)}
        </div>
      </div>

      <button
        onClick={onToggleOrbitLayer}
        className={`px-2.5 py-1.5 rounded-lg border text-[11px] font-medium transition-colors ${
          orbitLayerVisible
            ? 'bg-purple-600/30 text-purple-300 border-purple-500/50'
            : 'bg-navy-900 hover:bg-navy-850 text-slate-400 hover:text-white border-navy-700'
        }`}
        title="Toggle Sentinel-1 Swath & Orbit Track on Map"
      >
        Swath
      </button>
    </div>
  );
};
