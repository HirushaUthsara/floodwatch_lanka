import React from 'react';
import { Language } from '../types';
import { translations } from '../i18n/translations';
import { X, Waves, Satellite, Route, ShieldCheck, Mountain, CheckCircle2, ChevronRight } from 'lucide-react';

interface GuideModalProps {
  language: Language;
  isOpen: boolean;
  onClose: () => void;
}

export const GuideModal: React.FC<GuideModalProps> = ({
  language,
  isOpen,
  onClose,
}) => {
  if (!isOpen) return null;

  const t = translations[language];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-3 sm:p-4 bg-slate-950/80 backdrop-blur-md animate-in fade-in duration-200">
      <div 
        className="w-full max-w-2xl bg-slate-900/95 border border-cyan-500/40 rounded-3xl shadow-[0_25px_60px_-15px_rgba(0,0,0,0.9)] overflow-hidden flex flex-col max-h-[90vh] select-none"
        role="dialog"
        aria-modal="true"
      >
        {/* Modal Header */}
        <div className="p-4 sm:p-5 border-b border-slate-800 flex items-center justify-between bg-gradient-to-r from-slate-950 via-slate-900 to-cyan-950/40">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-2xl bg-gradient-to-tr from-cyan-600 to-blue-600 flex items-center justify-center text-white shadow-lg shadow-cyan-950">
              <Waves size={22} className="stroke-[2.5]" />
            </div>
            <div>
              <div className="text-[10px] font-mono font-bold text-cyan-400 uppercase tracking-widest">
                System Guide // First-Time Visitors
              </div>
              <h3 className="text-lg font-black text-white tracking-tight">
                How FloodWatch Lanka Works
              </h3>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-2 rounded-xl text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
            aria-label="Close Guide"
          >
            <X size={20} />
          </button>
        </div>

        {/* Modal Body: 3-Step Core Architecture */}
        <div className="p-4 sm:p-6 overflow-y-auto space-y-4">
          <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">
            Welcome to the <strong className="text-white">"God's Eye" Crisis Operations Center</strong> for Sri Lanka's Kelani & Kalu river basins. 
            This platform runs <strong className="text-cyan-300">strictly on verified empirical physics and calibrated telemetry</strong> — with zero unvalidated speculative forecasting.
          </p>

          <div className="grid grid-cols-1 gap-3.5 pt-1">
            {/* Step 1 */}
            <div className="p-3.5 rounded-2xl bg-slate-950/70 border border-slate-800 hover:border-cyan-500/40 transition-all flex items-start space-x-3.5">
              <div className="p-2.5 rounded-xl bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 shrink-0 mt-0.5">
                <Waves size={20} />
              </div>
              <div className="space-y-1">
                <div className="flex items-center space-x-2">
                  <span className="text-[10px] font-mono font-bold px-1.5 py-0.2 rounded bg-cyan-950 text-cyan-300 border border-cyan-800">
                    STEP 1
                  </span>
                  <h4 className="font-bold text-sm text-white">Live Irrigation Dept Telemetry</h4>
                </div>
                <p className="text-xs text-slate-300 leading-relaxed">
                  11 physical river gauges (Nagalagam St, Hanwella, Glencourse, Putupaula, Ratnapura) report real-time water levels, rates of rise, and critical crest thresholds. Click any pulsing radar pin or explore the sidebar to see 24-hour hydrograph charts.
                </p>
              </div>
            </div>

            {/* Step 2 */}
            <div className="p-3.5 rounded-2xl bg-slate-950/70 border border-slate-800 hover:border-emerald-500/40 transition-all flex items-start space-x-3.5">
              <div className="p-2.5 rounded-xl bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 shrink-0 mt-0.5">
                <Satellite size={20} />
              </div>
              <div className="space-y-1">
                <div className="flex items-center space-x-2">
                  <span className="text-[10px] font-mono font-bold px-1.5 py-0.2 rounded bg-emerald-950 text-emerald-300 border border-emerald-800">
                    STEP 2
                  </span>
                  <h4 className="font-bold text-sm text-white">Photorealistic Satellites, 3D Mesh & Radar</h4>
                </div>
                <p className="text-xs text-slate-300 leading-relaxed">
                  Switch between high-resolution Esri satellite orthophotos, tactical dark, and 3D topo terrain. Enable the <strong className="text-white">1.8x True 3D Elevation Mesh</strong> with dynamic valley hillshading, or toggle the <strong className="text-white">RainViewer Live Weather Radar</strong> to watch rainstorms moving over the island.
                </p>
              </div>
            </div>

            {/* Step 3 */}
            <div className="p-3.5 rounded-2xl bg-slate-950/70 border border-slate-800 hover:border-rose-500/40 transition-all flex items-start space-x-3.5">
              <div className="p-2.5 rounded-xl bg-rose-500/10 text-rose-400 border border-rose-500/30 shrink-0 mt-0.5">
                <Route size={20} />
              </div>
              <div className="space-y-1">
                <div className="flex items-center space-x-2">
                  <span className="text-[10px] font-mono font-bold px-1.5 py-0.2 rounded bg-rose-950 text-rose-300 border border-rose-800">
                    STEP 3
                  </span>
                  <h4 className="font-bold text-sm text-white">Dynamic River Stage Simulator & Severance</h4>
                </div>
                <p className="text-xs text-slate-300 leading-relaxed">
                  Use the 5-stage slider at the bottom of the screen to simulate water levels from Normal (0.0m) to Critical (+5.5m). Watch dynamic animated floodwaters advance and inspect red glowing road segments and severed bridges (e.g. Sedawatte, New Kelani Bridge).
                </p>
              </div>
            </div>
          </div>

          <div className="p-3 rounded-2xl bg-cyan-950/30 border border-cyan-800/40 flex items-center space-x-2.5 text-xs text-cyan-200">
            <ShieldCheck size={18} className="text-cyan-400 shrink-0" />
            <span>
              <strong>Note on Orbit Swaths:</strong> The faint cyan dashed rectangle represents the Sentinel-1 SAR satellite's 250km imaging footprint, <em>not</em> flooded territory.
            </span>
          </div>
        </div>

        {/* Modal Footer */}
        <div className="p-4 sm:p-5 border-t border-slate-800 bg-slate-950/90 flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="flex items-center space-x-2 text-xs text-slate-400">
            <CheckCircle2 size={15} className="text-emerald-400" />
            <span>Empirical Ground Truth • Zero Speculation</span>
          </div>

          <button
            onClick={() => {
              localStorage.setItem('floodwatch_seen_guide', 'true');
              onClose();
            }}
            className="w-full sm:w-auto px-5 py-2.5 rounded-xl font-bold text-xs bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white shadow-lg shadow-cyan-950 flex items-center justify-center space-x-2 transition-all"
          >
            <span>Explore Operations Center</span>
            <ChevronRight size={15} />
          </button>
        </div>
      </div>
    </div>
  );
};
