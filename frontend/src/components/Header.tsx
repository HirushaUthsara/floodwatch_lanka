import React from 'react';
import { Language, AppMode, FloodEvent, BasinId, CameraPreset } from '../types';
import { translations } from '../i18n/translations';
import { 
  Waves, 
  Share2, 
  PanelLeftClose, 
  PanelLeftOpen, 
  Layers, 
  Radio, 
  Compass, 
  History, 
  Activity,
  Satellite,
  HelpCircle
} from 'lucide-react';
import { GodsEyeControls } from './GodsEyeControls';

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
  onOpenGuide,
  onShare,
}) => {
  const t = translations[language];

  return (
    <header className="h-16 bg-navy-950/95 backdrop-blur-md border-b border-navy-700/80 px-3 md:px-4 flex items-center justify-between z-30 shrink-0 select-none">
      {/* Brand & Left Navigation */}
      <div className="flex items-center space-x-2.5">
        <button
          onClick={onToggleSidebar}
          className="p-2 rounded-xl bg-navy-850 hover:bg-navy-800 text-slate-300 hover:text-white border border-navy-700 transition-colors"
          title={sidebarOpen ? "Collapse Analytics Sidebar" : "Open Analytics Sidebar"}
          aria-label="Toggle Sidebar"
        >
          {sidebarOpen ? <PanelLeftClose size={18} /> : <PanelLeftOpen size={18} />}
        </button>

        <div className="flex items-center space-x-2.5">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-cyan-600 via-sky-600 to-indigo-600 flex items-center justify-center shadow-lg shadow-sky-900/40 text-white">
            <Waves size={21} className="stroke-[2.2]" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <span className="font-extrabold text-base md:text-lg tracking-tight text-white flex items-center space-x-1.5">
                <span>{t.appName}</span>
                <span className="hidden sm:inline-block text-[10px] font-bold px-2 py-0.5 rounded-full bg-rose-950 text-rose-300 border border-rose-800/80 flex items-center space-x-1">
                  <span className="w-1.5 h-1.5 rounded-full bg-rose-400 animate-ping"></span>
                  <span>{appMode === 'live' ? t.liveStatus : 'ARCHIVE'}</span>
                </span>
              </span>
            </div>
            <div className="text-[11px] text-slate-400 hidden xl:block -mt-0.5 truncate max-w-sm">
              {t.appSubtitle}
            </div>
          </div>
        </div>
      </div>

      {/* Center Controls: Mode Switcher & 3D Camera Controls */}
      <div className="flex items-center space-x-2 md:space-x-3">
        {/* Master Mode Switcher: LIVE WATCH vs HISTORICAL ARCHIVE */}
        <div className="flex items-center bg-navy-900 border border-navy-700 rounded-xl p-1 text-xs">
          <button
            onClick={() => onAppModeChange('live')}
            className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg font-bold transition-all ${
              appMode === 'live'
                ? 'bg-gradient-to-r from-rose-600 to-red-600 text-white shadow-md shadow-rose-950/80'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <Activity size={14} className={appMode === 'live' ? 'animate-pulse' : ''} />
            <span className="hidden sm:inline">{t.liveWatch}</span>
            <span className="sm:hidden">LIVE</span>
          </button>

          <button
            onClick={() => onAppModeChange('archive')}
            className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg font-bold transition-all ${
              appMode === 'archive'
                ? 'bg-purple-600 text-white shadow-md shadow-purple-950/80'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <History size={14} />
            <span className="hidden sm:inline">{t.historicalArchive}</span>
            <span className="sm:hidden">ARCHIVE</span>
          </button>
        </div>

        {/* In Archive Mode: Show Historical Scrubber */}
        {appMode === 'archive' && (
          <div className="flex items-center bg-navy-900 border border-navy-700 rounded-xl p-1 text-xs animate-in fade-in">
            <button
              onClick={() => onFloodEventChange('june_2024')}
              className={`px-2.5 py-1 rounded-md font-semibold transition-all ${
                floodEvent === 'june_2024'
                  ? 'bg-sky-600 text-white shadow-sm'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Jun 2024
            </button>
            <button
              onClick={() => onFloodEventChange('may_2016')}
              className={`px-2.5 py-1 rounded-md font-semibold transition-all ${
                floodEvent === 'may_2016'
                  ? 'bg-purple-600 text-white shadow-sm'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              May 2016
            </button>
          </div>
        )}

        {/* 3D "God's Eye" Perspective Camera Controls */}
        <div className="hidden md:block">
          <GodsEyeControls
            language={language}
            activePreset={cameraPreset}
            onSelectPreset={onSelectCameraPreset}
          />
        </div>
      </div>

      {/* Right Controls: Orbit HUD, Layer Toggle, Language Selector, Share */}
      <div className="flex items-center space-x-2">
        {/* Basin Selector */}
        <div className="hidden 2xl:flex items-center space-x-1 bg-navy-900 border border-navy-700 rounded-xl p-1 text-xs">
          <Compass size={13} className="text-slate-400 ml-1.5" />
          <select
            value={basin}
            onChange={(e) => onBasinChange(e.target.value as BasinId)}
            className="bg-transparent text-slate-200 font-medium py-1 px-1.5 focus:outline-none cursor-pointer text-xs"
          >
            <option value="all" className="bg-navy-900 text-white">{t.allBasins}</option>
            <option value="kelani" className="bg-navy-900 text-white">{t.kelaniBasin}</option>
            <option value="kalu" className="bg-navy-900 text-white">{t.kaluBasin}</option>
          </select>
        </div>

        {/* Guide / How It Works Button */}
        <button
          onClick={onOpenGuide}
          className="flex items-center space-x-1 px-2.5 py-1.5 rounded-xl text-xs font-semibold border bg-cyan-950/40 hover:bg-cyan-900/50 text-cyan-300 border-cyan-500/50 shadow-sm transition-all"
          title="How It Works (System Guide)"
        >
          <HelpCircle size={14} className="text-cyan-400" />
          <span className="hidden sm:inline">Guide</span>
        </button>

        {/* Orbit HUD Button */}
        <button
          onClick={onToggleOrbitHUD}
          className={`flex items-center space-x-1 px-2.5 py-1.5 rounded-xl text-xs font-semibold border transition-colors ${
            orbitHUDOpen
              ? 'bg-purple-600/30 text-purple-300 border-purple-500/60 shadow-lg shadow-purple-950/40'
              : 'bg-navy-850 hover:bg-navy-800 text-slate-300 border-navy-700'
          }`}
          title="Toggle Sentinel-1 Orbit Tracker HUD"
        >
          <Satellite size={14} className="text-purple-400" />
          <span className="hidden lg:inline">Orbit HUD</span>
        </button>

        {/* Layer Panel Button */}
        <button
          onClick={onToggleLayersPanel}
          className={`flex items-center space-x-1 px-2.5 py-1.5 rounded-xl text-xs font-semibold border transition-colors ${
            layersPanelOpen
              ? 'bg-sky-600/30 text-sky-300 border-sky-500/60'
              : 'bg-navy-850 hover:bg-navy-800 text-slate-300 border-navy-700'
          }`}
          title="Toggle Layer Controls"
        >
          <Layers size={14} />
          <span className="hidden sm:inline">{t.layersTitle.split(' ')[0]}</span>
        </button>

        {/* Trilingual Language Selector */}
        <div className="flex items-center bg-navy-900 border border-navy-700 rounded-xl p-0.5 text-xs">
          <button
            onClick={() => onLanguageChange('en')}
            className={`px-2 py-1 rounded-lg font-bold transition-colors ${
              language === 'en' ? 'bg-navy-700 text-white' : 'text-slate-400 hover:text-slate-200'
            }`}
            title="English"
          >
            EN
          </button>
          <button
            onClick={() => onLanguageChange('si')}
            className={`px-2 py-1 rounded-lg font-bold transition-colors ${
              language === 'si' ? 'bg-navy-700 text-white' : 'text-slate-400 hover:text-slate-200'
            }`}
            title="සිංහල"
          >
            සිං
          </button>
          <button
            onClick={() => onLanguageChange('ta')}
            className={`px-2 py-1 rounded-lg font-bold transition-colors ${
              language === 'ta' ? 'bg-navy-700 text-white' : 'text-slate-400 hover:text-slate-200'
            }`}
            title="தமிழ்"
          >
            த
          </button>
        </div>

        {/* Share Button */}
        <button
          onClick={onShare}
          className="p-2 rounded-xl bg-navy-850 hover:bg-navy-800 text-slate-300 hover:text-sky-300 border border-navy-700 transition-colors"
          title={t.share}
          aria-label={t.share}
        >
          <Share2 size={16} />
        </button>
      </div>
    </header>
  );
};
