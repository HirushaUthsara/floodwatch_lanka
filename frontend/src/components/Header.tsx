import React from 'react';
import { Language, AppMode, FloodEvent, BasinId, CameraPreset } from '../types';
import { translations } from '../i18n/translations';
import { 
  Waves, 
  Share2, 
  PanelLeftClose, 
  PanelLeftOpen, 
  Layers, 
  History, 
  Activity, 
  Satellite, 
  HelpCircle,
  CloudRain,
  MapPin,
  Globe
} from 'lucide-react';

interface HeaderProps {
  language: Language;
  onLanguageChange: (lang: Language) => void;
  appMode: AppMode;
  onAppModeChange: (mode: AppMode) => void;
  floodEvent: FloodEvent;
  onFloodEventChange: (event: FloodEvent) => void;
  basin: BasinId;
  onBasinChange: (basin: BasinId) => void;
  cameraPreset: CameraPreset;
  onSelectCameraPreset: (preset: CameraPreset) => void;
  sidebarOpen: boolean;
  onToggleSidebar: () => void;
  layersPanelOpen: boolean;
  onToggleLayersPanel: () => void;
  orbitHUDOpen: boolean;
  onToggleOrbitHUD: () => void;
  rainEnabled?: boolean;
  onToggleRain?: () => void;
  onOpenGuide: () => void;
  onShare: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  language,
  onLanguageChange,
  appMode,
  onAppModeChange,
  floodEvent,
  onFloodEventChange,
  basin,
  onBasinChange,
  cameraPreset,
  onSelectCameraPreset,
  sidebarOpen,
  onToggleSidebar,
  layersPanelOpen,
  onToggleLayersPanel,
  orbitHUDOpen,
  onToggleOrbitHUD,
  rainEnabled = false,
  onToggleRain,
  onOpenGuide,
  onShare,
}) => {
  const t = translations[language];

  return (
    <div className="absolute top-3 inset-x-0 z-30 flex justify-center pointer-events-none px-3">
      {/* Apple Dynamic Island Floating Navigation Pill */}
      <header className="pointer-events-auto flex items-center space-x-2 sm:space-x-3 bg-slate-950/75 backdrop-blur-2xl border border-white/15 rounded-full px-3.5 sm:px-5 py-2 shadow-[0_20px_50px_rgba(0,0,0,0.85)] max-w-full overflow-x-auto scrollbar-none select-none">
        
        {/* Toggle Sidebar Button */}
        <button
          onClick={onToggleSidebar}
          className={`p-1.5 sm:p-2 rounded-full transition-all ${
            sidebarOpen 
              ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/40 shadow-sm' 
              : 'text-slate-400 hover:text-white hover:bg-white/10'
          }`}
          title={sidebarOpen ? "Collapse Analytics Sheet" : "Open Analytics Sheet"}
          aria-label="Toggle Sidebar"
        >
          {sidebarOpen ? <PanelLeftClose size={16} /> : <PanelLeftOpen size={16} />}
        </button>

        {/* Brand Icon & Name */}
        <div className="flex items-center space-x-2 shrink-0">
          <div className="w-7 h-7 rounded-full bg-gradient-to-tr from-cyan-500 to-blue-600 flex items-center justify-center text-white shadow-md shadow-cyan-950">
            <Waves size={15} className="stroke-[2.5]" />
          </div>
          <span className="font-extrabold text-xs sm:text-sm tracking-tight text-white hidden md:inline">
            FloodWatch <span className="text-cyan-400 font-mono text-[10px]">3D</span>
          </span>
        </div>

        <div className="h-4 w-[1px] bg-white/15 shrink-0 hidden sm:block" />

        {/* Minimalist Segmented Camera Views (Island, Kelani, Kalu, Delta) */}
        <div className="flex items-center bg-white/5 border border-white/10 rounded-full p-0.5 text-xs shrink-0">
          <button
            onClick={() => onSelectCameraPreset('island')}
            className={`flex items-center space-x-1 px-2.5 py-1 rounded-full text-[11px] font-semibold transition-all ${
              cameraPreset === 'island'
                ? 'bg-white/20 text-white font-bold shadow-sm'
                : 'text-slate-400 hover:text-slate-200'
            }`}
            title="Google Earth 3D View of entire Sri Lanka Island"
          >
            <span>🇱🇰</span>
            <span className="hidden lg:inline">Island</span>
          </button>
          <button
            onClick={() => onSelectCameraPreset('kelani')}
            className={`flex items-center space-x-1 px-2.5 py-1 rounded-full text-[11px] font-semibold transition-all ${
              cameraPreset === 'kelani' || cameraPreset === 'perspective_3d'
                ? 'bg-cyan-500/30 text-cyan-300 font-bold shadow-sm'
                : 'text-slate-400 hover:text-slate-200'
            }`}
            title="Kelani River Basin 3D Oblique View"
          >
            <span>🌊</span>
            <span className="hidden lg:inline">Kelani</span>
          </button>
          <button
            onClick={() => onSelectCameraPreset('kalu')}
            className={`flex items-center space-x-1 px-2.5 py-1 rounded-full text-[11px] font-semibold transition-all ${
              cameraPreset === 'kalu' || cameraPreset === 'highland_focus'
                ? 'bg-amber-500/30 text-amber-300 font-bold shadow-sm'
                : 'text-slate-400 hover:text-slate-200'
            }`}
            title="Kalu Ganga Basin 3D View"
          >
            <span>🏔️</span>
            <span className="hidden lg:inline">Kalu</span>
          </button>
          <button
            onClick={() => onSelectCameraPreset('delta')}
            className={`flex items-center space-x-1 px-2.5 py-1 rounded-full text-[11px] font-semibold transition-all ${
              cameraPreset === 'delta' || cameraPreset === 'delta_focus'
                ? 'bg-blue-500/30 text-blue-300 font-bold shadow-sm'
                : 'text-slate-400 hover:text-slate-200'
            }`}
            title="Colombo Port & Kelani Estuary Delta Focus"
          >
            <span>⚓</span>
            <span className="hidden lg:inline">Delta</span>
          </button>
        </div>

        <div className="h-4 w-[1px] bg-white/15 shrink-0 hidden sm:block" />

        {/* Live vs Archive Segmented Control */}
        <div className="flex items-center bg-white/5 border border-white/10 rounded-full p-0.5 text-xs shrink-0">
          <button
            onClick={() => onAppModeChange('live')}
            className={`flex items-center space-x-1 px-2.5 py-1 rounded-full text-[11px] font-bold transition-all ${
              appMode === 'live'
                ? 'bg-gradient-to-r from-rose-600 to-red-600 text-white shadow-sm'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-ping"></span>
            <span>LIVE</span>
          </button>
          <button
            onClick={() => onAppModeChange('archive')}
            className={`flex items-center space-x-1 px-2.5 py-1 rounded-full text-[11px] font-bold transition-all ${
              appMode === 'archive'
                ? 'bg-purple-600 text-white shadow-sm'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <span>ARCHIVE</span>
          </button>
        </div>

        {/* In Archive Mode: Month Scrubber */}
        {appMode === 'archive' && (
          <div className="flex items-center bg-white/5 border border-white/10 rounded-full p-0.5 text-[10px] shrink-0 animate-in fade-in">
            <button
              onClick={() => onFloodEventChange('june_2024')}
              className={`px-2 py-0.5 rounded-full font-semibold transition-all ${
                floodEvent === 'june_2024' ? 'bg-sky-600 text-white' : 'text-slate-400'
              }`}
            >
              Jun 24
            </button>
            <button
              onClick={() => onFloodEventChange('may_2016')}
              className={`px-2 py-0.5 rounded-full font-semibold transition-all ${
                floodEvent === 'may_2016' ? 'bg-purple-600 text-white' : 'text-slate-400'
              }`}
            >
              May 16
            </button>
          </div>
        )}

        <div className="h-4 w-[1px] bg-white/15 shrink-0" />

        {/* TV Weather News Rain Animation Toggle */}
        {onToggleRain && (
          <button
            onClick={onToggleRain}
            className={`flex items-center space-x-1 px-2.5 py-1 rounded-full text-[11px] font-semibold transition-all border shrink-0 ${
              rainEnabled
                ? 'bg-blue-600/30 text-blue-300 border-blue-400/60 shadow-[0_0_12px_rgba(59,130,246,0.5)]'
                : 'text-slate-400 hover:text-white border-transparent hover:bg-white/10'
            }`}
            title="Toggle TV Weather Animated Rain Streaks"
          >
            <CloudRain size={13} className={rainEnabled ? 'text-blue-400 animate-bounce' : ''} />
            <span className="hidden xl:inline">Rain</span>
          </button>
        )}

        {/* Orbit HUD Toggle */}
        <button
          onClick={onToggleOrbitHUD}
          className={`p-1.5 rounded-full transition-all shrink-0 ${
            orbitHUDOpen
              ? 'bg-purple-500/20 text-purple-300 border border-purple-500/40 shadow-sm'
              : 'text-slate-400 hover:text-white hover:bg-white/10'
          }`}
          title="Toggle Sentinel-1 Orbit Tracker HUD"
        >
          <Satellite size={15} />
        </button>

        {/* Layers Control Toggle */}
        <button
          onClick={onToggleLayersPanel}
          className={`p-1.5 rounded-full transition-all shrink-0 ${
            layersPanelOpen
              ? 'bg-sky-500/20 text-sky-300 border border-sky-500/40 shadow-sm'
              : 'text-slate-400 hover:text-white hover:bg-white/10'
          }`}
          title="Toggle Map Layers Panel"
        >
          <Layers size={15} />
        </button>

        {/* How It Works Guide Modal */}
        <button
          onClick={onOpenGuide}
          className="p-1.5 rounded-full text-slate-400 hover:text-cyan-300 hover:bg-white/10 transition-colors shrink-0"
          title="System Architecture & Quick Guide"
        >
          <HelpCircle size={15} />
        </button>

        {/* Trilingual Language Selector */}
        <div className="flex items-center bg-white/5 border border-white/10 rounded-full p-0.5 text-[10px] shrink-0 font-mono">
          <button
            onClick={() => onLanguageChange('en')}
            className={`px-1.5 py-0.5 rounded-full font-bold transition-all ${
              language === 'en' ? 'bg-white/20 text-white' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            EN
          </button>
          <button
            onClick={() => onLanguageChange('si')}
            className={`px-1.5 py-0.5 rounded-full font-bold transition-all ${
              language === 'si' ? 'bg-white/20 text-white' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            සිං
          </button>
          <button
            onClick={() => onLanguageChange('ta')}
            className={`px-1.5 py-0.5 rounded-full font-bold transition-all ${
              language === 'ta' ? 'bg-white/20 text-white' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            த
          </button>
        </div>

        {/* Share Button */}
        <button
          onClick={onShare}
          className="p-1.5 rounded-full text-slate-400 hover:text-cyan-300 hover:bg-white/10 transition-colors shrink-0"
          title={t.share}
        >
          <Share2 size={14} />
        </button>
      </header>
    </div>
  );
};
