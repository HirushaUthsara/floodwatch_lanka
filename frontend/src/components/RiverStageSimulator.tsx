import React, { useState, useEffect } from 'react';
import { Language } from '../types';
import { translations } from '../i18n/translations';
import { Play, Pause, Waves, Route, AlertTriangle, Gauge } from 'lucide-react';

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
    { level: 0, label: t.stageNormal, height: "0.0m", roadsKm: 0.00, bridges: 0, areaSqkm: 1.30 },
    { level: 1, label: t.stageAlert, height: "+1.5m", roadsKm: 0.44, bridges: 0, areaSqkm: 7.82 },
    { level: 2, label: t.stageMinor, height: "+2.5m", roadsKm: 1.83, bridges: 1, areaSqkm: 9.64 },
    { level: 3, label: t.stageMajor, height: "+4.0m", roadsKm: 5.12, bridges: 3, areaSqkm: 11.85 },
    { level: 4, label: "Critical (+5.5m)", height: "+5.5m", roadsKm: 8.35, bridges: 4, areaSqkm: 13.73 }
  ];

  const currentInfo = stages[currentStage] || stages[0];

  return (
    <div className="bg-navy-950/95 backdrop-blur-xl border border-navy-700/90 rounded-2xl p-3.5 shadow-2xl w-full max-w-lg select-none">
      {/* Simulator Header */}
      <div className="flex items-center justify-between pb-2.5 border-b border-navy-800">
        <div className="flex items-center space-x-2">
          <Gauge size={16} className="text-cyan-400" />
          <h3 className="text-xs font-bold tracking-tight text-white flex items-center space-x-1.5">
            <span>{t.riverStageSimulator}</span>
            <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-cyan-950 text-cyan-300 border border-cyan-800/60 font-mono">
              EPSG:5235 Metric Engine
            </span>
          </h3>
        </div>

        <button
          onClick={() => setIsPlaying(!isPlaying)}
          className={`flex items-center space-x-1 px-2.5 py-1 rounded-lg text-xs font-semibold transition-all ${
            isPlaying
              ? 'bg-rose-600 text-white shadow-md shadow-rose-950/80 animate-pulse'
              : 'bg-navy-850 hover:bg-navy-800 text-sky-400 border border-navy-700'
          }`}
          title="Auto-step through flood wave progression"
        >
          {isPlaying ? <Pause size={12} /> : <Play size={12} />}
          <span className="text-[11px]">{isPlaying ? 'Pause Wave' : 'Simulate Wave'}</span>
        </button>
      </div>

      {/* Stage Buttons & Interactive Stepper (5 stages) */}
      <div className="mt-3 grid grid-cols-5 gap-1">
        {stages.map((st) => {
          const isSelected = currentStage === st.level;
          return (
            <button
              key={st.level}
              onClick={() => {
                setIsPlaying(false);
                onStageChange(st.level);
              }}
              className={`p-1.5 rounded-xl text-left transition-all relative overflow-hidden ${
                isSelected
                  ? 'bg-navy-800 border-2 border-sky-400 shadow-lg shadow-sky-950/50'
                  : 'bg-navy-900/80 hover:bg-navy-850 border border-navy-800/80 text-slate-400 hover:text-slate-200'
              }`}
            >
              <div className="flex items-center justify-between text-[10px] font-mono">
                <span className="font-bold">{st.height}</span>
                {isSelected && <span className="w-1.5 h-1.5 rounded-full bg-sky-400 animate-ping"></span>}
              </div>
              <div className={`text-[10px] font-semibold mt-1 truncate ${isSelected ? 'text-white' : ''}`}>
                {st.label.split(' ')[0]}
              </div>
            </button>
          );
        })}
      </div>

      {/* Real-time Dynamic Exposure Telemetry */}
      <div className="mt-3 pt-2.5 border-t border-navy-800/80 grid grid-cols-3 gap-2 text-center text-xs">
        <div className="bg-navy-900/60 p-1.5 rounded-lg border border-navy-800/50">
          <span className="text-[10px] text-slate-400 flex items-center justify-center space-x-1 mb-0.5">
            <Waves size={11} className="text-sky-400" />
            <span>Water Area</span>
          </span>
          <span className="font-bold font-mono text-sky-300">{currentInfo.areaSqkm.toFixed(2)} km²</span>
        </div>

        <div className="bg-navy-900/60 p-1.5 rounded-lg border border-navy-800/50">
          <span className="text-[10px] text-slate-400 flex items-center justify-center space-x-1 mb-0.5">
            <Route size={11} className="text-rose-400" />
            <span>Severed Roads</span>
          </span>
          <span className="font-bold font-mono text-rose-400">{currentInfo.roadsKm.toFixed(2)} km</span>
        </div>

        <div className="bg-navy-900/60 p-1.5 rounded-lg border border-navy-800/50">
          <span className="text-[10px] text-slate-400 flex items-center justify-center space-x-1 mb-0.5">
            <AlertTriangle size={11} className="text-amber-400" />
            <span>Cut Bridges</span>
          </span>
          <span className="font-bold font-mono text-amber-400">{currentInfo.bridges} sites</span>
        </div>
      </div>
    </div>
  );
};
