import React from 'react';
import { CameraPreset, Language } from '../types';
import { translations } from '../i18n/translations';
import { Eye, Compass, Mountain, Waves, Navigation } from 'lucide-react';

interface GodsEyeControlsProps {
  language: Language;
  activePreset: CameraPreset;
  onSelectPreset: (preset: CameraPreset) => void;
}

export const GodsEyeControls: React.FC<GodsEyeControlsProps> = ({
  language,
  activePreset,
  onSelectPreset,
}) => {
  const t = translations[language];

  const presets: Array<{ id: CameraPreset; label: string; icon: React.ReactNode; desc: string }> = [
    {
      id: 'tactical_overhead',
      label: t.tacticalOverhead,
      icon: <Navigation size={14} className="rotate-45 text-sky-400" />,
      desc: "Nadir 90° top-down grid"
    },
    {
      id: 'perspective_3d',
      label: t.perspective3d,
      icon: <Eye size={14} className="text-cyan-400" />,
      desc: "55° Oblique river valley"
    },
    {
      id: 'delta_focus',
      label: t.deltaFocus,
      icon: <Waves size={14} className="text-blue-400" />,
      desc: "Tidal mouth & lowlands"
    },
    {
      id: 'highland_focus',
      label: t.highlandFocus,
      icon: <Mountain size={14} className="text-emerald-400" />,
      desc: "Hanwella alluvial gorge"
    }
  ];

  return (
    <div className="bg-navy-950/90 backdrop-blur-md border border-navy-700/90 rounded-2xl p-2 shadow-2xl flex items-center space-x-1 select-none">
      <div className="hidden lg:flex items-center space-x-1.5 px-2 py-1 text-slate-400 border-r border-navy-800 text-[11px] font-semibold tracking-wide uppercase">
        <Compass size={13} className="text-sky-400 animate-spin-slow" />
        <span className="text-slate-300">{t.godsEye}</span>
      </div>

      <div className="flex items-center space-x-1">
        {presets.map((p) => {
          const isActive = activePreset === p.id;
          return (
            <button
              key={p.id}
              onClick={() => onSelectPreset(p.id)}
              className={`flex items-center space-x-1.5 px-2.5 py-1.5 rounded-xl text-xs font-medium transition-all ${
                isActive
                  ? 'bg-gradient-to-r from-sky-600 to-cyan-600 text-white shadow-md shadow-sky-900/50 scale-[1.02]'
                  : 'bg-navy-900/60 hover:bg-navy-850 text-slate-300 hover:text-white border border-navy-800/60'
              }`}
              title={p.desc}
            >
              {p.icon}
              <span className="hidden sm:inline text-[11px]">{p.label.split(' ')[0]}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
};
