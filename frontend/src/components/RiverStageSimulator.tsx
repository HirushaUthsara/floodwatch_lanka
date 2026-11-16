import React, { useState, useEffect } from 'react';
import { Language } from '../types';
import { translations } from '../i18n/translations';
import { Play, Pause, Waves, Gauge, AlertTriangle } from 'lucide-react';

interface RiverStageSimulatorProps {
  language: Language;
  currentStage: number; // 0, 1, 2, 3, 4
  onStageChange: (stage: number) => void;
}

export const RiverStageSimulator: React.FC<RiverStageSimulatorProps> = ({
  language,
  currentStage,
  onStageChange,
}) => {
  const t = translations[language];
  const [isPlaying, setIsPlaying] = useState(false);

  // Auto-play simulation loop
  useEffect(() => {
    if (!isPlaying) return;
    const interval = setInterval(() => {
      onStageChange((currentStage + 1) % 5);
    }, 2800);
    return () => clearInterval(interval);
  }, [isPlaying, currentStage, onStageChange]);

  const stages = [
    { level: 0, label: t.stageNormal, height: "0.0m", depthLabel: "Normal (0.0m)", color: "from-sky-500 to-cyan-500", roadsKm: 0.00, bridges: 0, areaSqkm: 1.30 },
    { level: 1, label: t.stageAlert, height: "+1.5m", depthLabel: "Alert (+1.5m)", color: "from-blue-500 to-cyan-600", roadsKm: 0.44, bridges: 0, areaSqkm: 7.82 },
    { level: 2, label: t.stageMinor, height: "+2.5m", depthLabel: "Minor (+2.5m)", color: "from-amber-500 to-yellow-600", roadsKm: 1.83, bridges: 1, areaSqkm: 9.64 },
    { level: 3, label: t.stageMajor, height: "+4.0m", depthLabel: "Major (+4.0m)", color: "from-orange-500 to-red-600", roadsKm: 5.12, bridges: 3, areaSqkm: 11.85 },
    { level: 4, label: "Critical (+5.5m)", height: "+5.5m", depthLabel: "Critical (+5.5m)", color: "from-rose-600 to-red-700", roadsKm: 8.35, bridges: 4, areaSqkm: 13.73 }
  ];

  const currentInfo = stages[currentStage] || stages[0];

  return (
    <div className="bg-slate-950/80 backdrop-blur-2xl border border-white/15 rounded-3xl p-3 sm:p-3.5 shadow-[0_20px_60px_rgba(0,0,0,0.85)] w-full max-w-lg select-none text-white">
      {/* Simulator Header */}
      <div className="flex items-center justify-between pb-2 border-b border-white/10">
        <div className="flex items-center space-x-2">
          <div className="w-5 h-5 rounded-full bg-cyan-500/20 text-cyan-300 flex items-center justify-center">
            <Gauge size={12} />
          </div>
          <span className="text-xs font-bold tracking-tight text-white flex items-center space-x-1.5">
            <span>{t.riverStageSimulator}</span>
            <span className="text-[9px] font-mono px-2 py-0.5 rounded-full bg-white/10 text-cyan-300 border border-white/10">
              3D Extrusion Engine
            </span>
          </span>
        </div>

        <button
          onClick={() => setIsPlaying(!isPlaying)}
          className={`flex items-center space-x-1.5 px-3 py-1 rounded-full text-[11px] font-bold transition-all shadow-sm ${
            isPlaying
              ? 'bg-rose-500 text-white animate-pulse'
              : 'bg-white/10 hover:bg-white/15 text-cyan-300 border border-white/10'
          }`}
          title="Auto-step through flood wave progression"
        >
          {isPlaying ? <Pause size={11} /> : <Play size={11} />}
          <span>{isPlaying ? 'Pause' : 'Play Wave'}</span>
        </button>
      </div>

      {/* Apple-style Segmented Stage Stepper */}
      <div className="mt-2.5 grid grid-cols-5 gap-1.5">
        {stages.map((st) => {
          const isSelected = currentStage === st.level;
          return (
            <button
              key={st.level}
              onClick={() => {
                setIsPlaying(false);
                onStageChange(st.level);
              }}
              className={`py-1.5 px-1 rounded-2xl text-center transition-all relative overflow-hidden ${
                isSelected
                  ? 'bg-gradient-to-b ' + st.color + ' text-white font-bold shadow-lg scale-105 ring-2 ring-white/40'
                  : 'bg-white/5 hover:bg-white/10 border border-white/10 text-slate-400 hover:text-white'
              }`}
            >
              <div className="text-[10px] font-mono font-bold leading-none">
                {st.height}
              </div>
              <div className="text-[9px] font-medium mt-1 truncate">
                {st.label.split(' ')[0]}
              </div>
            </button>
          );
        })}
      </div>

      {/* Real-time Dynamic Exposure Telemetry */}
      <div className="mt-2.5 pt-2 border-t border-white/10 grid grid-cols-3 gap-2 text-center text-xs">
        <div className="bg-white/5 p-1.5 rounded-2xl border border-white/5">
          <span className="text-[9px] text-slate-400 flex items-center justify-center space-x-1 mb-0.5">
            <Waves size={10} className="text-cyan-400" />
            <span>3D Flood Area</span>
          </span>
          <span className="font-mono font-bold text-white text-xs">{currentInfo.areaSqkm.toFixed(2)} km²</span>
        </div>

        <div className="bg-white/5 p-1.5 rounded-2xl border border-white/5">
          <span className="text-[9px] text-slate-400 flex items-center justify-center space-x-1 mb-0.5">
            <span>Severed Roads</span>
          </span>
          <span className="font-mono font-bold text-rose-300 text-xs">{currentInfo.roadsKm.toFixed(2)} km</span>
        </div>

        <div className="bg-white/5 p-1.5 rounded-2xl border border-white/5">
          <span className="text-[9px] text-slate-400 flex items-center justify-center space-x-1 mb-0.5">
            <span>Severed Bridges</span>
          </span>
          <span className={`font-mono font-bold text-xs ${currentInfo.bridges > 0 ? 'text-rose-400' : 'text-emerald-400'}`}>
            {currentInfo.bridges} {currentInfo.bridges === 1 ? 'Bridge' : 'Bridges'}
          </span>
        </div>
      </div>
    </div>
  );
};
