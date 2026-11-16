import React, { useState, useRef, useEffect } from 'react';
import { GNDProperties, Language } from '../types';
import { translations } from '../i18n/translations';
import { Search, X, MapPin, AlertCircle } from 'lucide-react';

interface SearchFilterProps {
  language: Language;
  gndList: GNDProperties[];
  onSelectGND: (gnd: GNDProperties) => void;
}

export const SearchFilter: React.FC<SearchFilterProps> = ({
  language,
  gndList,
  onSelectGND,
}) => {
  const t = translations[language];
  const [query, setQuery] = useState('');
  const [isOpen, setIsOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const filtered = query.trim() === '' ? [] : gndList.filter((g) => {
    const q = query.toLowerCase();
    return (
      (g.name_en || '').toLowerCase().includes(q) ||
      (g.name_si || '').toLowerCase().includes(q) ||
      (g.name_ta || '').toLowerCase().includes(q) ||
      (g.dsd_name || '').toLowerCase().includes(q) ||
      (g.district || '').toLowerCase().includes(q)
    );
  });

  const getLocalizedName = (g: GNDProperties) => {
    if (language === 'si' && g.name_si) return g.name_si;
    if (language === 'ta' && g.name_ta) return g.name_ta;
    return g.name_en;
  };

  return (
    <div ref={containerRef} className="relative w-full max-w-sm">
      <div className="relative flex items-center">
        <Search size={16} className="absolute left-3 text-slate-400 pointer-events-none" />
        <input
          type="text"
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setIsOpen(true);
          }}
          onFocus={() => setIsOpen(true)}
          placeholder={t.searchPlaceholder}
          className="w-full bg-navy-900/90 backdrop-blur-md text-slate-100 placeholder-slate-400 text-xs rounded-xl pl-9 pr-8 py-2.5 border border-navy-700/90 focus:outline-none focus:border-sky-500 shadow-lg shadow-black/40 transition-all"
        />
        {query && (
          <button
            onClick={() => {
              setQuery('');
              setIsOpen(false);
            }}
            className="absolute right-2.5 p-1 text-slate-400 hover:text-white"
          >
            <X size={14} />
          </button>
        )}
      </div>

      {/* Autocomplete Dropdown */}
      {isOpen && query.trim() !== '' && (
        <div className="absolute top-full left-0 right-0 mt-1.5 bg-navy-900 border border-navy-700 rounded-xl shadow-2xl overflow-hidden z-50 max-h-64 overflow-y-auto">
          {filtered.length > 0 ? (
            filtered.map((gnd) => (
              <button
                key={gnd.pcode}
                onClick={() => {
                  onSelectGND(gnd);
                  setQuery(getLocalizedName(gnd));
                  setIsOpen(false);
                }}
                className="w-full text-left px-3.5 py-2.5 hover:bg-navy-800 flex items-center justify-between border-b border-navy-800 last:border-0 transition-colors group"
              >
                <div className="flex items-center space-x-2.5">
                  <MapPin size={15} className="text-sky-400 shrink-0 group-hover:scale-110 transition-transform" />
                  <div>
                    <div className="text-xs font-semibold text-white">
                      {getLocalizedName(gnd)}
                    </div>
                    <div className="text-[11px] text-slate-400">
                      {gnd.dsd_name} DSD • {gnd.district}
                    </div>
                  </div>
                </div>

                <div className="text-right">
                  <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full ${
                    gnd.risk_level === 'Critical'
                      ? 'bg-rose-950 text-rose-300 border border-rose-800/60'
                      : gnd.risk_level === 'High'
                      ? 'bg-amber-950 text-amber-300 border border-amber-800/60'
                      : 'bg-emerald-950 text-emerald-300 border border-emerald-800/60'
                  }`}>
                    {gnd.risk_level}
                  </span>
                </div>
              </button>
            ))
          ) : (
            <div className="px-4 py-3 text-xs text-slate-400 flex items-center space-x-2">
              <AlertCircle size={14} className="text-slate-500" />
              <span>{t.noResults}</span>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
