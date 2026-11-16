import React from 'react';
import { RiverGaugeStation, Language } from '../types';
import { translations } from '../i18n/translations';
import { Gauge, X, TrendingUp, TrendingDown, Waves, ArrowUpRight } from 'lucide-react';

interface LiveGaugeCardProps {
  language: Language;
  gauge: RiverGaugeStation;
  onClose: () => void;
}

export const LiveGaugeCard: React.FC<LiveGaugeCardProps> = ({
  language,
  gauge,
  onClose,
}) => {
  const t = translations[language];

  const getStationName = () => {
    if (language === 'si' && gauge.station_name_si) return gauge.station_name_si;
    if (language === 'ta' && gauge.station_name_ta) return gauge.station_name_ta;
    return gauge.station_name;
  };

  // Physical vertical scale parameters
  const maxScale = Math.max(gauge.critical_crest_m * 1.15, gauge.current_stage_m * 1.15, 6.0);
  const currentPct = Math.min(100, Math.max(0, (gauge.current_stage_m / maxScale) * 100));
  const alertPct = Math.min(100, Math.max(0, (gauge.alert_level_m / maxScale) * 100));
  const minorPct = Math.min(100, Math.max(0, (gauge.minor_flood_m / maxScale) * 100));
  const majorPct = Math.min(100, Math.max(0, (gauge.major_flood_m / maxScale) * 100));
  const criticalPct = Math.min(100, Math.max(0, (gauge.critical_crest_m / maxScale) * 100));

  // Generate SVG path for 24h hydrograph
  const hydroValues = gauge.hydrograph_24h || [];
  const minVal = Math.min(...hydroValues) * 0.95;
  const maxVal = Math.max(...hydroValues) * 1.05;
  const width = 280;
  const height = 50;

  const points = hydroValues.map((val, idx) => {
    const x = (idx / (hydroValues.length - 1)) * width;
    const y = height - ((val - minVal) / (maxVal - minVal || 1)) * (height - 10) - 5;
    return `${x},${y}`;
  }).join(' ');

  const areaPoints = `${points} ${width},${height} 0,${height}`;

  return (
    <div className="bg-slate-950/95 backdrop-blur-2xl border border-cyan-500/50 rounded-3xl p-4 shadow-[0_20px_50px_rgba(0,0,0,0.8)] w-full max-w-sm select-none text-xs animate-in fade-in slide-in-from-top-3 duration-200">
      {/* Header */}
      <div className="flex items-start justify-between pb-2.5 border-b border-slate-800">
        <div className="flex items-center space-x-2.5">
          <div className="p-2 rounded-2xl bg-cyan-500/15 text-cyan-400 border border-cyan-500/30">
            <Gauge size={18} />
          </div>
          <div>
            <div className="flex items-center space-x-1.5">
              <span className="text-[10px] font-mono font-semibold text-cyan-400 uppercase tracking-wider">
                {gauge.station_id}
              </span>
              <span className="text-[10px] text-slate-400">• {gauge.river}</span>
            </div>
            <h4 className="font-bold text-sm text-white">{getStationName()}</h4>
          </div>
        </div>
        <button
          onClick={onClose}
          className="p-1.5 rounded-xl text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
          aria-label="Close Station Card"
        >
          <X size={16} />
        </button>
      </div>

      {/* Main Hydrometric Body: Vertical Visual Column Gauge + Metrics */}
      <div className="mt-3 flex items-center space-x-3.5 bg-slate-900/60 p-3 rounded-2xl border border-slate-800/80">
        {/* Physical Vertical River Depth Column (Staff Gauge Style) */}
        <div className="relative w-9 h-32 bg-slate-950 rounded-xl overflow-hidden border border-slate-700/80 flex flex-col justify-end shrink-0 shadow-inner">
          {/* Threshold Lines & Bands */}
          <div 
            style={{ bottom: `${criticalPct}%` }} 
            className="absolute left-0 right-0 border-b border-rose-500/80 z-20"
            title={`Critical: ${gauge.critical_crest_m}m`}
          />
          <div 
            style={{ bottom: `${majorPct}%` }} 
            className="absolute left-0 right-0 border-b border-rose-400/80 z-20"
            title={`Major: ${gauge.major_flood_m}m`}
          />
          <div 
            style={{ bottom: `${minorPct}%` }} 
            className="absolute left-0 right-0 border-b border-orange-400/80 z-20"
            title={`Minor: ${gauge.minor_flood_m}m`}
          />
          <div 
            style={{ bottom: `${alertPct}%` }} 
            className="absolute left-0 right-0 border-b border-amber-400/80 z-20"
            title={`Alert: ${gauge.alert_level_m}m`}
          />

          {/* Animated Water Fill Column */}
          <div
            style={{ height: `${currentPct}%` }}
            className="w-full bg-gradient-to-t from-cyan-900 via-cyan-600 to-cyan-400 transition-all duration-700 relative overflow-hidden"
          >
            {/* Shimmering Surface Wave */}
            <div className="absolute top-0 left-0 right-0 h-1.5 bg-cyan-200/90 animate-pulse shadow-[0_0_8px_rgba(34,211,238,0.9)]" />
          </div>

          {/* Depth Indicator Needle */}
          <div 
            style={{ bottom: `${currentPct}%` }} 
            className="absolute left-0 right-0 h-0.5 bg-white z-30 shadow-[0_0_6px_#fff]"
          />
        </div>

        {/* Level Readouts & Status */}
        <div className="flex-1 space-y-2">
          <div>
            <span className="text-[10px] font-mono text-slate-400 block uppercase tracking-wider">
              Water Depth (Stage)
            </span>
            <div className="flex items-baseline space-x-1.5">
              <span className="text-3xl font-black font-mono text-white tracking-tight">
                {gauge.current_stage_m.toFixed(2)}
              </span>
              <span className="text-xs font-bold text-cyan-400 font-mono">meters</span>
            </div>
          </div>

          <div className="flex items-center justify-between pt-1 border-t border-slate-800">
            <div>
              <span className="text-[10px] text-slate-400 block">{t.rateOfRise}</span>
              <div className="flex items-center space-x-1 font-mono font-bold text-xs mt-0.5">
                {gauge.rate_of_rise_cm_hr > 0 ? (
                  <TrendingUp size={13} className="text-rose-400" />
                ) : (
                  <TrendingDown size={13} className="text-emerald-400" />
                )}
                <span className={gauge.rate_of_rise_cm_hr > 0 ? 'text-rose-300' : 'text-emerald-300'}>
                  {gauge.rate_of_rise_cm_hr > 0 ? `+${gauge.rate_of_rise_cm_hr}` : gauge.rate_of_rise_cm_hr} cm/h
                </span>
              </div>
            </div>

            <div>
              {(() => {
                const s = gauge.status || gauge.status_label || 'Normal';
                const isAlert = s.includes('Major') || s.includes('Critical') || s.includes('Minor') || s.includes('Alert');
                return (
                  <span className={`text-[10px] font-bold px-2.5 py-1 rounded-full inline-block border ${
                    s.includes('Major') || s.includes('Critical')
                      ? 'bg-rose-950/80 text-rose-300 border-rose-700 shadow-[0_0_10px_rgba(244,63,94,0.3)]'
                      : s.includes('Minor')
                      ? 'bg-orange-950/80 text-orange-300 border-orange-700'
                      : s.includes('Alert')
                      ? 'bg-amber-950/80 text-amber-300 border-amber-700'
                      : 'bg-emerald-950/80 text-emerald-300 border-emerald-700'
                  }`}>
                    {s}
                  </span>
                );
              })()}
            </div>
          </div>
        </div>
      </div>

      {/* Thresholds Level Guide */}
      <div className="mt-2.5 px-1 flex justify-between text-[9px] font-mono text-slate-400">
        <span>0m</span>
        <span className="text-amber-400">Alert {gauge.alert_level_m}m</span>
        <span className="text-orange-400">Minor {gauge.minor_flood_m}m</span>
        <span className="text-rose-400">Major {gauge.major_flood_m}m</span>
      </div>

      {/* 24-Hour Hydrograph Sparkline */}
      <div className="mt-2.5 pt-2 border-t border-slate-800">
        <div className="flex items-center justify-between text-[10px] text-slate-400 mb-1">
          <span className="font-semibold text-slate-300 flex items-center space-x-1">
            <Waves size={11} className="text-cyan-400" />
            <span>{t.hydrographTitle}</span>
          </span>
          <span className="font-mono text-cyan-400 font-bold">{hydroValues[hydroValues.length - 1]}m</span>
        </div>

        <div className="bg-slate-900/80 p-2 rounded-xl border border-slate-800/80 flex items-center justify-center">
          <svg width={width} height={height} className="overflow-visible">
            <defs>
              <linearGradient id="hydroGrad2" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#06b6d4" stopOpacity="0.4" />
                <stop offset="100%" stopColor="#06b6d4" stopOpacity="0.0" />
              </linearGradient>
            </defs>
            <polygon points={areaPoints} fill="url(#hydroGrad2)" />
            <polyline points={points} fill="none" stroke="#22d3ee" strokeWidth="2" strokeLinecap="round" />
          </svg>
        </div>
      </div>

      {/* Local Safety Context Notice */}
      {gauge.tidal_lock_risk && (
        <div className="mt-2 text-[10px] text-slate-400 flex items-center space-x-1.5">
          <span className="text-cyan-400">ℹ️</span>
          <span>Tidal dynamics: <strong className="text-slate-300">{gauge.tidal_lock_risk}</strong></span>
        </div>
      )}
    </div>
  );
};
