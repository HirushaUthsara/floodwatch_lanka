import React, { useState, useEffect } from 'react';
import { 
  Language, 
  AppMode, 
  FloodEvent, 
  BasinId, 
  CameraPreset, 
  LayerVisibility, 
  SelectedEntity, 
  GNDProperties, 
  RoadProperties, 
  FacilityProperties, 
  RiverGaugeStation, 
  WeatherTelemetry, 
  OrbitTrackerInfo, 
  ZonalStatsSummary 
} from './types';
import { translations } from './i18n/translations';
import { Header } from './components/Header';
import { MapComponent } from './components/MapComponent';
import { AnalyticsDrawer } from './components/AnalyticsDrawer';
import { LayerControlPanel } from './components/LayerControlPanel';
import { SearchFilter } from './components/SearchFilter';
import { RiverStageSimulator } from './components/RiverStageSimulator';
import { OrbitTrackerHUD } from './components/OrbitTrackerHUD';
import { BasemapSelector } from './components/BasemapSelector';
import { GuideModal } from './components/GuideModal';
import { TownJumpChips, TownTarget } from './components/TownJumpChips';
import { RainCanvas } from './components/RainCanvas';
import { fetchRainViewerRadar } from './services/rainviewer';
import { CheckCircle2 } from 'lucide-react';

export const App: React.FC = () => {
  // 1. Application State
  const [language, setLanguage] = useState<Language>(() => {
    const params = new URLSearchParams(window.location.search);
    const lang = params.get('lang');
    return (lang === 'si' || lang === 'ta' || lang === 'en') ? lang : 'en';
  });

  // Default is LIVE FLOOD WATCH per the coordinator directive!
  const [appMode, setAppMode] = useState<AppMode>(() => {
    const params = new URLSearchParams(window.location.search);
    return params.get('mode') === 'archive' ? 'archive' : 'live';
  });

  const [floodEvent, setFloodEvent] = useState<FloodEvent>(() => {
    const params = new URLSearchParams(window.location.search);
    return params.get('event') === 'may_2016' ? 'may_2016' : 'june_2024';
  });

  const [basin, setBasin] = useState<BasinId>('all');
  const [cameraPreset, setCameraPreset] = useState<CameraPreset>('island'); // Default Google Earth-like Island view
  const [rainEnabled, setRainEnabled] = useState(true); // Default TV Weather rain animation ON
  const [currentStage, setCurrentStage] = useState<number>(1); // Default to Alert (+1.5m)
  const [sidebarOpen, setSidebarOpen] = useState(false); // Collapsed by default for clean Google Earth view!
  const [layersPanelOpen, setLayersPanelOpen] = useState(false);
  const [orbitHUDOpen, setOrbitHUDOpen] = useState(false);
  const [guideOpen, setGuideOpen] = useState(() => {
    return !localStorage.getItem('floodwatch_seen_guide');
  });
  const [activeTownId, setActiveTownId] = useState<string | null>(null);
  const [selectedEntity, setSelectedEntity] = useState<SelectedEntity>(null);
  const [flyToCoords, setFlyToCoords] = useState<[number, number] | null>(null);

  // Photorealistic "God's Eye" Layer Visibility Defaults:
  // Esri World Imagery Satellite, 3D Terrain Mesh (1.8x), Dynamic Hillshade & RainViewer Live Radar
  const [visibility, setVisibility] = useState<LayerVisibility>({
    basemap: 'satellite',
    terrain3d: true,
    hillshade: true,
    liveRadar: true,
    floodSar: true,
    handSusceptibility: true,
    handTier: 'all',
    severedRoads: true,
    roadTier1: true,
    roadTier2: true,
    roadTier3: true,
    severedBridgesOnly: false,
    criticalFacilities: true,
    facilityCategory: 'all',
    gndBoundaries: true,
    liveGauges: true,
    orbitGroundTrack: true,
  });

  const [radarTileUrl, setRadarTileUrl] = useState<string>(
    'https://tilecache.rainviewer.com/v2/radar/445393abc015/256/{z}/{x}/{y}/2/1_1.png'
  );
  const [radarTime, setRadarTime] = useState<string>('Live');

  const [zonalStats, setZonalStats] = useState<ZonalStatsSummary | null>(null);
  const [gndList, setGndList] = useState<GNDProperties[]>([]);
  const [roadsList, setRoadsList] = useState<RoadProperties[]>([]);
  const [facilitiesList, setFacilitiesList] = useState<FacilityProperties[]>([]);
  const [riverGauges, setRiverGauges] = useState<RiverGaugeStation[]>([]);
  const [weatherFeed, setWeatherFeed] = useState<WeatherTelemetry | null>(null);
  const [orbitInfo, setOrbitInfo] = useState<OrbitTrackerInfo | null>(null);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  const t = translations[language];

  // 2. Fetch Staged Data Assets & Live Feeds
  useEffect(() => {
    // RainViewer Live Weather Radar
    fetchRainViewerRadar().then((meta) => {
      setRadarTileUrl(meta.tileUrl);
      setRadarTime(meta.timeString);
    });

    // Live River Gauges
    fetch('data/live/live_river_gauges.json')
      .then((res) => res.json())
      .then((data) => {
        if (data && Array.isArray(data.stations)) {
          const normalized: RiverGaugeStation[] = data.stations.map((s: any) => ({
            station_id: s.station_id || 'UNKNOWN',
            name: s.name || s.station_name || 'Station',
            station_name: s.name || s.station_name || 'Station',
            name_si: s.name_si || '',
            station_name_si: s.name_si || '',
            name_ta: s.name_ta || '',
            station_name_ta: s.name_ta || '',
            river: s.river || 'Kelani Ganga',
            basin: s.basin || 'Kelani Ganga',
            location: s.location || s.name || 'Station',
            coords: (s.coordinates as [number, number]) || (s.coords as [number, number]) || [79.9, 6.9],
            coordinates: (s.coordinates as [number, number]) || (s.coords as [number, number]) || [79.9, 6.9],
            current_stage_m: typeof s.current_stage_m === 'number' ? s.current_stage_m : 0,
            current_stage_ft: typeof s.current_stage_ft === 'number' ? s.current_stage_ft : 0,
            alert_level_m: s.thresholds_m?.alert ?? s.alert_level_m ?? 1.52,
            minor_flood_m: s.thresholds_m?.minor_flood ?? s.minor_flood_m ?? 2.13,
            major_flood_m: s.thresholds_m?.major_flood ?? s.major_flood_m ?? 2.74,
            critical_crest_m: s.thresholds_m?.critical ?? s.critical_crest_m ?? 3.35,
            rate_of_rise_cm_hr: Math.round((s.rate_of_change_m_hr || 0) * 100) || s.rate_of_rise_cm_hr || 0,
            rate_of_change_m_hr: s.rate_of_change_m_hr || 0,
            trend: s.trend || 'Steady',
            status: s.status_label || s.status || s.status_code || 'Normal',
            status_code: s.status_code || 'normal',
            status_label: s.status_label || s.status || 'Normal',
            status_color: s.marker_color || s.status_color || '#10b981',
            marker_color: s.marker_color || '#10b981',
            tidal_lock_risk: s.tidal_lock_risk || 'None',
            hydrograph_24h: Array.isArray(s.hydrograph_24h)
              ? s.hydrograph_24h.map((h: any) => (typeof h === 'number' ? h : h.stage_m || 0))
              : []
          }));
          setRiverGauges(normalized);
        }
      })
      .catch((err) => console.warn('Could not load live gauges:', err));

    // Live Weather Feed
    fetch('data/live/live_weather_feed.json')
      .then((res) => res.json())
      .then((data: WeatherTelemetry) => setWeatherFeed(data))
      .catch((err) => console.warn('Could not load live weather:', err));

    // Orbit Tracker
    fetch('data/live/orbit_tracker.json')
      .then((res) => res.json())
      .then((data: OrbitTrackerInfo) => setOrbitInfo(data))
      .catch((err) => console.warn('Could not load orbit info:', err));

    // Zonal Summary
    fetch('data/zonal_stats_summary.json')
      .then((res) => res.json())
      .then((data: ZonalStatsSummary) => setZonalStats(data))
      .catch((err) => console.warn('Could not load zonal stats:', err));

    // GND Boundaries
    fetch('data/admin_gnd_divisions.geojson')
      .then((res) => res.json())
      .then((data) => {
        const propsList = data.features.map((f: any) => f.properties as GNDProperties);
        setGndList(propsList);
      })
      .catch((err) => console.warn('Could not load GNDs:', err));

    // Critical Facilities
    fetch('data/critical_facilities.geojson')
      .then((res) => res.json())
      .then((data) => {
        const facList = data.features.map((f: any) => ({
          ...f.properties,
          coords: f.geometry.coordinates
        } as FacilityProperties));
        setFacilitiesList(facList);
      })
      .catch((err) => console.warn('Could not load facilities:', err));
  }, []);

  // Fetch roads depending on mode/stage or historical event
  useEffect(() => {
    let roadFile = '';
    if (appMode === 'live') {
      roadFile = `data/live/live_severed_roads_stage_${currentStage}.geojson`;
    } else {
      roadFile = floodEvent === 'june_2024'
        ? 'data/severed_roads_june2024.geojson'
        : 'data/severed_roads_may2016.geojson';
    }

    fetch(roadFile)
      .then((res) => res.json())
      .then((data) => {
        const rList = data.features.map((f: any) => f.properties as RoadProperties);
        setRoadsList(rList);
      })
      .catch((err) => console.warn('Could not load roads:', err));
  }, [appMode, floodEvent, currentStage]);

  // 3. Share URL handler
  const handleShare = () => {
    const url = new URL(window.location.href);
    url.searchParams.set('lang', language);
    url.searchParams.set('mode', appMode);
    url.searchParams.set('event', floodEvent);
    url.searchParams.set('basin', basin);
    url.searchParams.set('camera', cameraPreset);
    url.searchParams.set('basemap', visibility.basemap);

    navigator.clipboard.writeText(url.toString()).then(() => {
      setToastMessage(t.copiedToClipboard);
      setTimeout(() => setToastMessage(null), 3500);
    }).catch(() => {
      setToastMessage(url.toString());
      setTimeout(() => setToastMessage(null), 3500);
    });
  };

  const handleToggleLayer = (layer: keyof LayerVisibility, value?: any) => {
    setVisibility((prev) => ({
      ...prev,
      [layer]: value !== undefined ? value : !prev[layer],
    }));
  };

  const handleSelectGND = (gnd: GNDProperties) => {
    setSelectedEntity({ type: 'gnd', data: gnd });
    setFlyToCoords(gnd.center);
  };

  const handleSelectRoad = (road: RoadProperties) => {
    setSelectedEntity({ type: 'road', data: road });
    setFlyToCoords([79.910, 6.945]);
  };

  const handleSelectFacility = (fac: any) => {
    setSelectedEntity({ type: 'facility', data: fac });
    if (fac.coords) {
      setFlyToCoords([fac.coords[0], fac.coords[1]]);
    }
  };

  const handleSelectGauge = (gauge: RiverGaugeStation) => {
    setSelectedEntity({ type: 'gauge', data: gauge });
    setFlyToCoords(gauge.coords);
  };

  const handleSelectTown = (town: TownTarget) => {
    setActiveTownId(town.id);
    setFlyToCoords(town.coords);
    setToastMessage(`📍 ${town.name} (${town.badge})`);
    setTimeout(() => setToastMessage(null), 3000);
  };

  return (
    <div className="h-screen w-screen flex flex-col bg-slate-950 text-slate-100 overflow-hidden font-sans relative">
      {/* 1. Top Navigation Bar: Apple Dynamic Island */}
      <Header
        language={language}
        onLanguageChange={setLanguage}
        appMode={appMode}
        onAppModeChange={setAppMode}
        floodEvent={floodEvent}
        onFloodEventChange={setFloodEvent}
        basin={basin}
        onBasinChange={setBasin}
        cameraPreset={cameraPreset}
        onSelectCameraPreset={setCameraPreset}
        sidebarOpen={sidebarOpen}
        onToggleSidebar={() => setSidebarOpen(!sidebarOpen)}
        layersPanelOpen={layersPanelOpen}
        onToggleLayersPanel={() => setLayersPanelOpen(!layersPanelOpen)}
        orbitHUDOpen={orbitHUDOpen}
        onToggleOrbitHUD={() => setOrbitHUDOpen(!orbitHUDOpen)}
        rainEnabled={rainEnabled}
        onToggleRain={() => setRainEnabled(!rainEnabled)}
        onOpenGuide={() => setGuideOpen(true)}
        onShare={handleShare}
      />

      {/* 2. Main Content Viewport */}
      <div className="flex-1 relative flex overflow-hidden">
        {/* Floating Search Bar & Quick Town Jump Chips (Top Left below Dynamic Island) */}
        <div className="absolute top-16 left-4 z-20 pointer-events-auto flex flex-col space-y-2">
          <SearchFilter
            language={language}
            gndList={gndList}
            onSelectGND={handleSelectGND}
          />
          <TownJumpChips
            language={language}
            onSelectTown={handleSelectTown}
            activeTownId={activeTownId}
          />
        </div>

        {/* Floating Photorealistic Basemap & 3D Terrain Dock (Top Right) */}
        <div className="absolute top-16 right-4 z-20 pointer-events-auto hidden md:block">
          <BasemapSelector
            language={language}
            activeBasemap={visibility.basemap}
            onSelectBasemap={(b) => handleToggleLayer('basemap', b)}
            terrain3d={visibility.terrain3d}
            onToggleTerrain3d={() => handleToggleLayer('terrain3d', !visibility.terrain3d)}
            liveRadar={visibility.liveRadar}
            onToggleLiveRadar={() => handleToggleLayer('liveRadar', !visibility.liveRadar)}
            radarTime={radarTime}
          />
        </div>

        {/* Orbit Tracker HUD (Top Right, in Live Mode) */}
        {appMode === 'live' && orbitHUDOpen && (
          <div className="absolute top-28 right-4 z-20 pointer-events-auto hidden md:block">
            <OrbitTrackerHUD
              language={language}
              orbitInfo={orbitInfo}
              orbitLayerVisible={visibility.orbitGroundTrack}
              onToggleOrbitLayer={() => handleToggleLayer('orbitGroundTrack', !visibility.orbitGroundTrack)}
            />
          </div>
        )}

        {/* Floating Layer Control Panel */}
        {layersPanelOpen && (
          <div className="absolute top-16 right-4 z-40 pointer-events-auto animate-in fade-in zoom-in-95 duration-200">
            <LayerControlPanel
              language={language}
              appMode={appMode}
              floodEvent={floodEvent}
              visibility={visibility}
              onToggleLayer={handleToggleLayer}
              onClose={() => setLayersPanelOpen(false)}
            />
          </div>
        )}

        {/* Dynamic River Stage Simulator (Bottom Center in Live Mode) */}
        {appMode === 'live' && (
          <div className="absolute bottom-6 left-1/2 -translate-x-1/2 z-40 pointer-events-auto w-[92%] sm:w-auto animate-in slide-in-from-bottom-4 duration-300">
            <RiverStageSimulator
              language={language}
              currentStage={currentStage}
              onStageChange={setCurrentStage}
            />
          </div>
        )}

        {/* Apple-style Floating Analytics Sheet (Collapsible without crushing map canvas) */}
        {sidebarOpen && (
          <div className="absolute top-16 left-4 bottom-6 z-30 max-w-[calc(100vw-32px)] pointer-events-auto animate-in slide-in-from-left duration-200">
            <AnalyticsDrawer
              language={language}
              appMode={appMode}
              floodEvent={floodEvent}
              basin={basin}
              currentStage={currentStage}
              zonalStats={zonalStats}
              selectedEntity={selectedEntity}
              onClearSelectedEntity={() => setSelectedEntity(null)}
              onSelectGND={handleSelectGND}
              onSelectRoad={handleSelectRoad}
              onSelectFacility={handleSelectFacility}
              onSelectGauge={handleSelectGauge}
              roadsList={roadsList}
              facilitiesList={facilitiesList}
              gndList={gndList}
              riverGauges={riverGauges}
              weatherFeed={weatherFeed}
              onClose={() => setSidebarOpen(false)}
            />
          </div>
        )}

        {/* TV Weather News Rain Particle Animation Canvas */}
        <RainCanvas enabled={rainEnabled} />

        {/* WebGL Map Viewport */}
        <div className="flex-1 h-full w-full relative z-0">
          <MapComponent
            language={language}
            appMode={appMode}
            floodEvent={floodEvent}
            basin={basin}
            cameraPreset={cameraPreset}
            currentStage={currentStage}
            visibility={visibility}
            onSelectEntity={setSelectedEntity}
            flyToCoords={flyToCoords}
            riverGauges={riverGauges}
            radarTileUrl={radarTileUrl}
          />
        </div>
      </div>

      {/* 3. Guide Modal for Visitors */}
      <GuideModal
        language={language}
        isOpen={guideOpen}
        onClose={() => setGuideOpen(false)}
      />

      {/* 4. Toast Notification */}
      {toastMessage && (
        <div className="absolute bottom-6 right-6 z-50 bg-slate-900/95 border border-cyan-500/80 text-white text-xs px-4 py-3 rounded-xl shadow-2xl flex items-center space-x-2 animate-in fade-in slide-in-from-bottom-3 duration-200">
          <CheckCircle2 size={16} className="text-cyan-400" />
          <span className="font-medium">{toastMessage}</span>
        </div>
      )}
    </div>
  );
};
