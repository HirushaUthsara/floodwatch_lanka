import React from 'react';
import { MapPin } from 'lucide-react';
import { Language } from '../types';

export interface TownTarget {
  id: string;
  name: string;
  name_si?: string;
  name_ta?: string;
  coords: [number, number];
  zoom: number;
  pitch: number;
  bearing: number;
  badge: string;
  status: 'normal' | 'alert' | 'minor' | 'critical';
}

export const TOWNS: TownTarget[] = [
  {
    id: 'colombo',
    name: 'Colombo',
    name_si: 'කොළඹ',
    name_ta: 'கொழும்பு',
    coords: [79.861, 6.927],
    zoom: 13.2,
    pitch: 45,
    bearing: 0,
    badge: 'Estuary / Port',
    status: 'normal'
  },
  {
    id: 'sedawatte',
    name: 'Sedawatte',
    name_si: 'සැදවත්ත',
    name_ta: 'செடவத்த',
    coords: [79.888, 6.953],
    zoom: 14.8,
    pitch: 55,
    bearing: 45,
    badge: 'Chokepoint / Lowline',
    status: 'minor'
  },
  {
    id: 'hanwella',
    name: 'Hanwella',
    name_si: 'හංවැල්ල',
    name_ta: 'ஹன்வெல்ல',
    coords: [80.082, 6.892],
    zoom: 14.2,
    pitch: 58,
    bearing: 68,
    badge: 'Mid-Basin Gauge',
    status: 'alert'
  },
  {
    id: 'avissawella',
    name: 'Avissawella',
    name_si: 'අවිස්සාවේල්ල',
    name_ta: 'அவிசாவளை',
    coords: [80.203, 6.952],
    zoom: 14.0,
    pitch: 52,
    bearing: 60,
    badge: 'Upper Catchment',
    status: 'normal'
  },
  {
    id: 'kalutara',
    name: 'Kalutara',
    name_si: 'කළුතර',
    name_ta: 'களுத்துறை',
    coords: [79.960, 6.585],
    zoom: 13.8,
    pitch: 45,
    bearing: -10,
    badge: 'Kalu River Mouth',
    status: 'normal'
  },
  {
    id: 'ratnapura',
    name: 'Ratnapura',
    name_si: 'රත්නපුර',
    name_ta: 'இரத்தினபுரி',
    coords: [80.403, 6.683],
    zoom: 14.0,
    pitch: 55,
    bearing: 45,
    badge: 'Highland Flash Basin',
    status: 'alert'
  }
];

interface TownJumpChipsProps {
  language: Language;
  onSelectTown: (town: TownTarget) => void;
  activeTownId?: string | null;
}

export const TownJumpChips: React.FC<TownJumpChipsProps> = ({
  language,
  onSelectTown,
  activeTownId,
}) => {
  const getLocalizedName = (town: TownTarget) => {
    if (language === 'si' && town.name_si) return town.name_si;
    if (language === 'ta' && town.name_ta) return town.name_ta;
    return town.name;
  };

  return (
    <div className="flex items-center space-x-1.5 overflow-x-auto py-1 max-w-[calc(100vw-32px)] md:max-w-xl scrollbar-none select-none">
      <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-400 pl-1 shrink-0 hidden sm:inline">
        Quick Jump:
      </span>
      {TOWNS.map((town) => {
        const isActive = activeTownId === town.id;
        return (
          <button
            key={town.id}
            onClick={() => onSelectTown(town)}
            className={`flex items-center space-x-1 px-2.5 py-1 rounded-xl text-xs font-semibold whitespace-nowrap transition-all border shrink-0 ${
              isActive
                ? 'bg-cyan-500/25 text-cyan-300 border-cyan-400 shadow-lg shadow-cyan-950/60 scale-105'
                : 'bg-slate-950/75 hover:bg-slate-900 text-slate-300 hover:text-white border-slate-800/80 backdrop-blur-md'
            }`}
            title={`Fly to ${town.name} (${town.badge})`}
          >
            <MapPin size={11} className={isActive ? 'text-cyan-400' : 'text-slate-400'} />
            <span>{getLocalizedName(town)}</span>
            {town.status === 'minor' && (
              <span className="w-1.5 h-1.5 rounded-full bg-amber-400 animate-pulse ml-0.5" />
            )}
            {town.status === 'alert' && (
              <span className="w-1.5 h-1.5 rounded-full bg-amber-500 ml-0.5" />
            )}
          </button>
        );
      })}
    </div>
  );
};
