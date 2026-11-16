import React, { useEffect, useRef, useState } from 'react';
import maplibregl from 'maplibre-gl';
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
  FloodTooltipInfo
} from '../types';
import { translations } from '../i18n/translations';

interface MapComponentProps {
  language: Language;
  appMode: AppMode;
  floodEvent: FloodEvent;
  basin: BasinId;
  cameraPreset: CameraPreset;
  currentStage: number; // 0, 1, 2, 3, 4
  visibility: LayerVisibility;
  onSelectEntity: (entity: SelectedEntity) => void;
  flyToCoords: [number, number] | null;
  riverGauges: RiverGaugeStation[];
  radarTileUrl?: string;
}

export const MapComponent: React.FC<MapComponentProps> = ({
  language,
  appMode,
  floodEvent,
  basin,
  cameraPreset,
  currentStage,
  visibility,
  onSelectEntity,
  flyToCoords,
  riverGauges,
  radarTileUrl = 'https://tilecache.rainviewer.com/v2/radar/445393abc015/256/{z}/{x}/{y}/2/1_1.png'
}) => {
  const mapContainer = useRef<HTMLDivElement>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);
  const gaugeMarkersRef = useRef<maplibregl.Marker[]>([]);
  const [hoveredFlood, setHoveredFlood] = useState<FloodTooltipInfo | null>(null);

  const t = translations[language];

  // 1. Initialize MapLibre GL Map with Google Earth-like Sri Lanka Island view
  useEffect(() => {
    if (!mapContainer.current || mapRef.current) return;

    const initialStyle: maplibregl.StyleSpecification = {
      version: 8,
      name: 'FloodWatch Photorealistic',
      sources: {
        'esri-satellite': {
          type: 'raster',
          tiles: [
            'https://mt0.google.com/vt/lyrs=s&x={x}&y={y}&z={z}',
            'https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}',
            'https://mt2.google.com/vt/lyrs=s&x={x}&y={y}&z={z}',
            'https://mt3.google.com/vt/lyrs=s&x={x}&y={y}&z={z}'
          ],
          tileSize: 256,
          maxzoom: 20,
          attribution: 'Imagery &copy; Google Earth &mdash; Photorealistic 3D Globe'
        },
        'carto-dark': {
          type: 'raster',
          tiles: [
            'https://a.basemaps.cartocdn.com/rastertiles/dark_all/{z}/{x}/{y}.png',
            'https://b.basemaps.cartocdn.com/rastertiles/dark_all/{z}/{x}/{y}.png',
            'https://c.basemaps.cartocdn.com/rastertiles/dark_all/{z}/{x}/{y}.png'
          ],
          tileSize: 256,
          maxzoom: 19,
          attribution: '© OpenStreetMap contributors, © CARTO'
        },
        'esri-terrain': {
          type: 'raster',
          tiles: [
            'https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}'
          ],
          tileSize: 256,
          maxzoom: 18,
          attribution: 'Tiles &copy; Esri &mdash; Sources: USGS, FAO, NPS, EPA, UNEP, USGS, NOAA'
        }
      },
      layers: [
        {
          id: 'basemap-satellite',
          type: 'raster',
          source: 'esri-satellite',
          minzoom: 0,
          maxzoom: 22,
          layout: { visibility: visibility.basemap === 'satellite' ? 'visible' : 'none' }
        },
        {
          id: 'basemap-dark',
          type: 'raster',
          source: 'carto-dark',
          minzoom: 0,
          maxzoom: 22,
          layout: { visibility: visibility.basemap === 'dark' ? 'visible' : 'none' }
        },
        {
          id: 'basemap-terrain',
          type: 'raster',
          source: 'esri-terrain',
          minzoom: 0,
          maxzoom: 22,
          layout: { visibility: visibility.basemap === 'terrain' ? 'visible' : 'none' }
        }
      ]
    };

    // Google Earth-like 3D Sri Lanka Island overview: center [80.7718, 7.8731], zoom 7.2, minZoom 5.5
    const map = new maplibregl.Map({
      container: mapContainer.current,
      style: initialStyle,
      center: [80.7718, 7.8731],
      zoom: 7.2,
      pitch: 45,
      bearing: -10,
      maxZoom: 19,
      minZoom: 5.5 // Allows complete zoom-out to entire island and Indian Ocean
    });

    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), 'bottom-right');
    map.addControl(new maplibregl.ScaleControl({ unit: 'metric' }), 'bottom-left');

    map.on('load', () => {
      // -----------------------------------------------------------------
      // 1. True 3D Terrain Elevation Mesh & Sky Configuration
      // -----------------------------------------------------------------
      map.addSource('terrain-dem', {
        type: 'raster-dem',
        tiles: [
          'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'
        ],
        encoding: 'terrarium',
        tileSize: 256,
        maxzoom: 15
      });

      if (visibility.terrain3d) {
        map.setTerrain({ source: 'terrain-dem', exaggeration: 1.8 });
      }

      // Atmospheric Sky & Fog
      if (typeof (map as any).setSky === 'function') {
        (map as any).setSky({
          'sky-color': '#060d1f',
          'sky-horizon-blend': 0.35,
          'horizon-color': '#111e38',
          'horizon-fog-blend': 0.45,
          'fog-color': '#091326',
          'fog-ground-blend': 0.55
        });
      }

      // Dynamic Hillshading Layer (Valley & Ridge depth)
      map.addLayer({
        id: 'terrain-hillshade',
        type: 'hillshade',
        source: 'terrain-dem',
        paint: {
          'hillshade-shadow-color': '#020617',
          'hillshade-highlight-color': '#94a3b8',
          'hillshade-accent-color': '#0f172a',
          'hillshade-exaggeration': 0.75,
          'hillshade-illumination-direction': 315,
          'hillshade-illumination-anchor': 'viewport'
        },
        layout: {
          visibility: visibility.hillshade ? 'visible' : 'none'
        }
      });

      // -----------------------------------------------------------------
      // 2. Live RainViewer Weather Radar Raster Source & Layer
      // -----------------------------------------------------------------
      map.addSource('rainviewer-radar-src', {
        type: 'raster',
        tiles: [radarTileUrl],
        tileSize: 256,
        attribution: 'RainViewer Live Precipitation Radar'
      });

      map.addLayer({
        id: 'rainviewer-radar-layer',
        type: 'raster',
        source: 'rainviewer-radar-src',
        paint: {
          'raster-opacity': 0.65,
          'raster-fade-duration': 300
        },
        layout: {
          visibility: visibility.liveRadar ? 'visible' : 'none'
        }
      });

      // -----------------------------------------------------------------
      // 3. Vector GeoJSON Sources
      // -----------------------------------------------------------------
      map.addSource('gnd-boundaries-src', {
        type: 'geojson',
        data: 'data/admin_gnd_divisions.geojson'
      });

      map.addSource('flood-june2024-src', {
        type: 'geojson',
        data: 'data/june2024_flood.geojson'
      });

      map.addSource('flood-may2016-src', {
        type: 'geojson',
        data: 'data/may2016_flood.geojson'
      });

      map.addSource('hand-susceptibility-src', {
        type: 'geojson',
        data: 'data/hand_susceptibility.geojson'
      });

      map.addSource('roads-june2024-src', {
        type: 'geojson',
        data: 'data/severed_roads_june2024.geojson'
      });

      map.addSource('roads-may2016-src', {
        type: 'geojson',
        data: 'data/severed_roads_may2016.geojson'
      });

      map.addSource('critical-facilities-src', {
        type: 'geojson',
        data: 'data/critical_facilities.geojson'
      });

      // Live Dynamic Inundation & Roads Sources (5 stages: 0 to 4)
      for (let s = 0; s < 5; s++) {
        map.addSource(`live-inundation-stage-${s}-src`, {
          type: 'geojson',
          data: `data/live/live_inundation_stage_${s}.geojson`
        });

        map.addSource(`live-roads-stage-${s}-src`, {
          type: 'geojson',
          data: `data/live/live_severed_roads_stage_${s}.geojson`
        });
      }

      // Sentinel-1 Orbit Swath Source from live feed
      map.addSource('sentinel1-swath-src', {
        type: 'geojson',
        data: 'data/live/sentinel1_orbit_swath.geojson'
      });

      // -----------------------------------------------------------------
      // 4. Sentinel-1 Orbit Swath & Track Line (Faint 0.05 opacity deconfliction)
      // -----------------------------------------------------------------
      map.addLayer({
        id: 'orbit-swath-fill',
        type: 'fill',
        source: 'sentinel1-swath-src',
        filter: ['==', '$type', 'Polygon'],
        paint: {
          'fill-color': '#06b6d4',
          'fill-opacity': 0.05
        }
      });

      map.addLayer({
        id: 'orbit-swath-line',
        type: 'line',
        source: 'sentinel1-swath-src',
        paint: {
          'line-color': '#22d3ee',
          'line-width': 1.8,
          'line-dasharray': [4, 4],
          'line-opacity': 0.40
        }
      });

      // -----------------------------------------------------------------
      // 5. HAND Terrain Susceptibility
      // -----------------------------------------------------------------
      map.addLayer({
        id: 'hand-susceptibility-fill',
        type: 'fill',
        source: 'hand-susceptibility-src',
        paint: {
          'fill-color': [
            'match',
            ['get', 'hand_tier'],
            1, '#ea580c',
            2, '#eab308',
            '#ea580c'
          ],
          'fill-opacity': 0.32
        }
      });

      // -----------------------------------------------------------------
      // 6. 3D Floating Extruded Flood Water (June 2024 / May 2016)
      // -----------------------------------------------------------------
      // June 2024: 3D Extruded Water Volume
      map.addLayer({
        id: 'flood-june2024-3d',
        type: 'fill-extrusion',
        source: 'flood-june2024-src',
        paint: {
          'fill-extrusion-color': '#0284c7',
          'fill-extrusion-height': 3.5,
          'fill-extrusion-base': 0,
          'fill-extrusion-opacity': 0.76
        }
      });
      // June 2024: Water Meniscus Edge Contour Line
      map.addLayer({
        id: 'flood-june2024-line',
        type: 'line',
        source: 'flood-june2024-src',
        paint: {
          'line-color': '#e0fbfc',
          'line-width': 2.4,
          'line-blur': 0.6,
          'line-opacity': 0.95
        }
      });

      // May 2016: 3D Extruded Water Volume
      map.addLayer({
        id: 'flood-may2016-3d',
        type: 'fill-extrusion',
        source: 'flood-may2016-src',
        paint: {
          'fill-extrusion-color': '#1e3a8a',
          'fill-extrusion-height': 5.2,
          'fill-extrusion-base': 0,
          'fill-extrusion-opacity': 0.76
        }
      });
      // May 2016: Edge Contour Line
      map.addLayer({
        id: 'flood-may2016-line',
        type: 'line',
        source: 'flood-may2016-src',
        paint: {
          'line-color': '#f3e8ff',
          'line-width': 2.4,
          'line-blur': 0.6,
          'line-opacity': 0.95
        }
      });

      // -----------------------------------------------------------------
      // 7. Dynamic Live Inundation: 3D Floating Extruded Water (Stages 0 to 4)
      //    Physical water height above DEM + Depth-encoding Blue Palette
      // -----------------------------------------------------------------
      const stageExtrusionHeights = [1.2, 2.0, 3.2, 4.5, 6.5];
      const stageExtrusionColors = ['#38bdf8', '#0284c7', '#0369a1', '#1d4ed8', '#172554'];
      const stageEdgeColors = ['#e0fbfc', '#e0fbfc', '#ccfbf1', '#fef08a', '#fee2e2'];

      for (let s = 0; s < 5; s++) {
        // 3D Extruded Floating Water
        map.addLayer({
          id: `live-inundation-stage-${s}-3d`,
          type: 'fill-extrusion',
          source: `live-inundation-stage-${s}-src`,
          paint: {
            'fill-extrusion-color': stageExtrusionColors[s],
            'fill-extrusion-height': stageExtrusionHeights[s],
            'fill-extrusion-base': 0,
            'fill-extrusion-opacity': 0.76
          }
        });

        // Water Edge Meniscus Line
        map.addLayer({
          id: `live-inundation-stage-${s}-line`,
          type: 'line',
          source: `live-inundation-stage-${s}-src`,
          paint: {
            'line-color': stageEdgeColors[s],
            'line-width': 2.4,
            'line-blur': 0.6,
            'line-opacity': 0.95
          }
        });

        // Dynamic Live Severed Roads: Outer Glowing Hazard Casing
        map.addLayer({
          id: `live-roads-stage-${s}-casing`,
          type: 'line',
          source: `live-roads-stage-${s}-src`,
          paint: {
            'line-color': '#ef4444',
            'line-width': 8.5,
            'line-blur': 3.5,
            'line-opacity': 0.80
          }
        });

        // Dynamic Live Severed Roads: Core High-Visibility Line
        map.addLayer({
          id: `live-roads-stage-${s}-core`,
          type: 'line',
          source: `live-roads-stage-${s}-src`,
          paint: {
            'line-color': '#ffffff',
            'line-width': 3.6,
            'line-dasharray': [3, 1],
            'line-opacity': 1.0
          }
        });
      }

      // -----------------------------------------------------------------
      // 8. GND Administrative Boundaries
      // -----------------------------------------------------------------
      map.addLayer({
        id: 'gnd-boundaries-fill',
        type: 'fill',
        source: 'gnd-boundaries-src',
        paint: { 'fill-color': '#38bdf8', 'fill-opacity': 0.04 }
      });
      map.addLayer({
        id: 'gnd-boundaries-line',
        type: 'line',
        source: 'gnd-boundaries-src',
        paint: {
          'line-color': '#94a3b8',
          'line-width': 1.4,
          'line-dasharray': [3, 2],
          'line-opacity': 0.75
        }
      });

      // -----------------------------------------------------------------
      // 9. Historical Submerged Roads with Hazard Casings
      // -----------------------------------------------------------------
      ['june2024', 'may2016'].forEach((ev) => {
        const src = `roads-${ev}-src`;

        // Tier 3 Local
        map.addLayer({
          id: `roads-tier3-${ev}`,
          type: 'line',
          source: src,
          filter: ['==', ['get', 'tier'], 3],
          paint: { 'line-color': '#f59e0b', 'line-width': 2.5, 'line-opacity': 0.85 }
        });

        // Tier 2 Connectors
        map.addLayer({
          id: `roads-tier2-${ev}`,
          type: 'line',
          source: src,
          filter: ['==', ['get', 'tier'], 2],
          paint: { 'line-color': '#ea580c', 'line-width': 4.0, 'line-opacity': 0.90 }
        });

        // Tier 1 Primary Arteries Casing
        map.addLayer({
          id: `roads-tier1-casing-${ev}`,
          type: 'line',
          source: src,
          filter: ['==', ['get', 'tier'], 1],
          paint: { 'line-color': '#ef4444', 'line-width': 9.0, 'line-blur': 3.0, 'line-opacity': 0.75 }
        });
        map.addLayer({
          id: `roads-tier1-${ev}`,
          type: 'line',
          source: src,
          filter: ['==', ['get', 'tier'], 1],
          paint: { 'line-color': '#dc2626', 'line-width': 5.0, 'line-opacity': 0.95 }
        });

        // Bridges Hazard Outer Casing & Inner
        map.addLayer({
          id: `bridges-casing-${ev}`,
          type: 'line',
          source: src,
          filter: ['==', ['get', 'is_bridge'], true],
          paint: { 'line-color': '#b91c1c', 'line-width': 12.0, 'line-blur': 4.0, 'line-opacity': 0.85 }
        });
        map.addLayer({
          id: `bridges-hazard-${ev}`,
          type: 'line',
          source: src,
          filter: ['==', ['get', 'is_bridge'], true],
          paint: { 'line-color': '#fef08a', 'line-width': 5.5, 'line-dasharray': [1, 1], 'line-opacity': 1.0 }
        });
      });

      // -----------------------------------------------------------------
      // 10. Critical Community Facilities
      // -----------------------------------------------------------------
      map.addLayer({
        id: 'critical-facilities-glow',
        type: 'circle',
        source: 'critical-facilities-src',
        paint: {
          'circle-radius': 13,
          'circle-color': [
            'match', ['get', 'category'],
            'healthcare', '#ef4444',
            'shelter_education', '#10b981',
            'community_worship', '#f59e0b',
            'emergency', '#3b82f6',
            '#94a3b8'
          ],
          'circle-opacity': 0.30
        }
      });

      map.addLayer({
        id: 'critical-facilities-point',
        type: 'circle',
        source: 'critical-facilities-src',
        paint: {
          'circle-radius': 7.5,
          'circle-color': [
            'match', ['get', 'category'],
            'healthcare', '#ef4444',
            'shelter_education', '#10b981',
            'community_worship', '#f59e0b',
            'emergency', '#3b82f6',
            '#94a3b8'
          ],
          'circle-stroke-width': 2,
          'circle-stroke-color': '#ffffff'
        }
      });

      // -----------------------------------------------------------------
      // 11. Interactive Hover Tooltips on 3D Flood Water
      // -----------------------------------------------------------------
      const flood3dLayerIds = [
        'live-inundation-stage-0-3d',
        'live-inundation-stage-1-3d',
        'live-inundation-stage-2-3d',
        'live-inundation-stage-3-3d',
        'live-inundation-stage-4-3d',
        'flood-june2024-3d',
        'flood-may2016-3d'
      ];

      const stageInfoMap = [
        { name: 'Normal Baseflow', depth: 1.2, area: 1.30, risk: 'Low', roadsKm: 0.0, bridges: 0 },
        { name: 'Alert Stage (+1.5m)', depth: 2.0, area: 7.82, risk: 'Moderate', roadsKm: 0.44, bridges: 0 },
        { name: 'Minor Flood (+2.5m)', depth: 3.2, area: 9.64, risk: 'High', roadsKm: 1.83, bridges: 1 },
        { name: 'Major Flood (+4.0m)', depth: 4.5, area: 11.85, risk: 'Severe', roadsKm: 5.12, bridges: 3 },
        { name: 'Critical Crest (+5.5m)', depth: 6.5, area: 13.73, risk: 'Critical', roadsKm: 8.35, bridges: 4 },
      ];

      flood3dLayerIds.forEach((layerId) => {
        map.on('mousemove', layerId, (e) => {
          map.getCanvas().style.cursor = 'pointer';
          const p = e.point;
          
          let info = stageInfoMap[currentStage] || stageInfoMap[1];
          if (layerId.includes('june2024')) {
            info = { name: 'June 2024 Ground Truth', depth: 3.5, area: 14.2, risk: 'Major Flood', roadsKm: 6.4, bridges: 3 };
          } else if (layerId.includes('may2016')) {
            info = { name: 'May 2016 Cyclone Roanu', depth: 5.2, area: 18.6, risk: 'Catastrophic', roadsKm: 11.2, bridges: 5 };
          }

          setHoveredFlood({
            x: p.x,
            y: p.y,
            stageName: info.name,
            waterDepthM: info.depth,
            areaSqKm: info.area,
            riskLevel: info.risk,
            basin: 'Kelani Ganga Basin',
            affectedRoadKm: info.roadsKm,
            affectedBridges: info.bridges
          });
        });

        map.on('mouseleave', layerId, () => {
          map.getCanvas().style.cursor = '';
          setHoveredFlood(null);
        });
      });

      // -----------------------------------------------------------------
      // Click Handlers
      // -----------------------------------------------------------------
      map.on('click', 'gnd-boundaries-fill', (e) => {
        if (!e.features || e.features.length === 0) return;
        const props = e.features[0].properties as GNDProperties;
        onSelectEntity({ type: 'gnd', data: props });
      });

      const roadLayerIds = [
        'roads-tier1-june2024', 'roads-tier2-june2024', 'roads-tier3-june2024', 'bridges-hazard-june2024',
        'roads-tier1-may2016', 'roads-tier2-may2016', 'roads-tier3-may2016', 'bridges-hazard-may2016',
        'live-roads-stage-0-core', 'live-roads-stage-1-core', 'live-roads-stage-2-core', 'live-roads-stage-3-core', 'live-roads-stage-4-core'
      ];
      roadLayerIds.forEach((lId) => {
        map.on('click', lId, (e) => {
          if (!e.features || e.features.length === 0) return;
          const props = e.features[0].properties as RoadProperties;
          onSelectEntity({ type: 'road', data: props });
        });
      });

      map.on('click', 'critical-facilities-point', (e) => {
        if (!e.features || e.features.length === 0) return;
        const props = e.features[0].properties as FacilityProperties;
        onSelectEntity({ type: 'facility', data: props });
      });

      // Cursor pointer on interactive layers
      const interactive = ['gnd-boundaries-fill', 'critical-facilities-point', ...roadLayerIds];
      interactive.forEach((lId) => {
        map.on('mouseenter', lId, () => { map.getCanvas().style.cursor = 'pointer'; });
        map.on('mouseleave', lId, () => { map.getCanvas().style.cursor = ''; });
      });
    });

    mapRef.current = map;

    return () => {
      gaugeMarkersRef.current.forEach((m) => m.remove());
      map.remove();
      mapRef.current = null;
    };
  }, []);

  // 2. ResizeObserver: Smooth dynamic adaptation on sidebar toggle or viewport changes
  useEffect(() => {
    if (!mapContainer.current) return;
    const container = mapContainer.current;
    const observer = new ResizeObserver(() => {
      requestAnimationFrame(() => {
        if (mapRef.current) {
          mapRef.current.resize();
        }
      });
    });
    observer.observe(container);
    return () => observer.disconnect();
  }, []);

  // 3. Dynamic Basemap Switching & 3D Terrain Updates
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !map.isStyleLoaded()) return;

    // Toggle Basemaps
    const basemaps = ['satellite', 'dark', 'terrain'] as const;
    basemaps.forEach((b) => {
      const layerId = `basemap-${b}`;
      if (map.getLayer(layerId)) {
        map.setLayoutProperty(layerId, 'visibility', b === visibility.basemap ? 'visible' : 'none');
      }
    });

    // Toggle True 3D Elevation Mesh
    if (map.getSource('terrain-dem')) {
      if (visibility.terrain3d) {
        map.setTerrain({ source: 'terrain-dem', exaggeration: 1.8 });
      } else {
        map.setTerrain(null);
      }
    }

    // Toggle Dynamic Hillshade Layer
    if (map.getLayer('terrain-hillshade')) {
      map.setLayoutProperty('terrain-hillshade', 'visibility', visibility.hillshade ? 'visible' : 'none');
    }

    // Toggle Live Weather Radar Layer
    if (map.getLayer('rainviewer-radar-layer')) {
      map.setLayoutProperty('rainviewer-radar-layer', 'visibility', visibility.liveRadar ? 'visible' : 'none');
    }
  }, [visibility.basemap, visibility.terrain3d, visibility.hillshade, visibility.liveRadar]);

  // 4. Render Live River Gauges Pulsing Markers
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    gaugeMarkersRef.current.forEach((m) => m.remove());
    gaugeMarkersRef.current = [];

    if (appMode !== 'live' || !visibility.liveGauges) return;

    riverGauges.forEach((gauge) => {
      const el = document.createElement('div');
      el.className = 'cursor-pointer select-none group';
      
      const isAlert = gauge.status.includes('Alert') || gauge.status.includes('Flood') || gauge.status.includes('Critical');
      const badgeBg = isAlert 
        ? 'bg-rose-950/90 border-rose-500/90 text-rose-300 shadow-[0_0_15px_rgba(244,63,94,0.6)]' 
        : 'bg-slate-950/90 border-cyan-500/80 text-cyan-300 shadow-[0_0_15px_rgba(6,182,212,0.5)]';
      const beaconPing = isAlert ? 'bg-rose-500' : 'bg-cyan-400';

      el.innerHTML = `
        <div class="flex items-center space-x-1.5 px-2.5 py-1 rounded-xl border backdrop-blur-xl transition-all group-hover:scale-110 ${badgeBg}">
          <span class="relative flex h-2 w-2">
            <span class="animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${beaconPing}"></span>
            <span class="relative inline-flex rounded-full h-2 w-2 ${beaconPing}"></span>
          </span>
          <span class="text-[10px] font-bold font-mono tracking-tight">${(gauge.station_name || gauge.name || '').split(' ')[0]}</span>
          <span class="text-[10px] font-mono font-black text-white">${gauge.current_stage_m.toFixed(2)}m</span>
        </div>
      `;

      el.addEventListener('click', () => {
        onSelectEntity({ type: 'gauge', data: gauge });
      });

      const coords = gauge.coords || gauge.coordinates || [80.0, 7.0];
      const marker = new maplibregl.Marker({ element: el })
        .setLngLat(coords)
        .addTo(map);

      gaugeMarkersRef.current.push(marker);
    });
  }, [riverGauges, appMode, visibility.liveGauges]);

  // 5. Handle Google Earth-like 3D Camera Presets
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    if (cameraPreset === 'island') {
      map.flyTo({
        center: [80.7718, 7.8731],
        zoom: 7.2,
        pitch: 45,
        bearing: -10,
        duration: 2200,
        essential: true
      });
    } else if (cameraPreset === 'kelani' || cameraPreset === 'perspective_3d') {
      map.flyTo({
        center: [79.980, 6.940],
        zoom: 11.6,
        pitch: 58,
        bearing: 68,
        duration: 2000,
        essential: true
      });
    } else if (cameraPreset === 'kalu' || cameraPreset === 'highland_focus') {
      map.flyTo({
        center: [80.220, 6.680],
        zoom: 11.2,
        pitch: 55,
        bearing: 40,
        duration: 2000,
        essential: true
      });
    } else if (cameraPreset === 'delta' || cameraPreset === 'delta_focus') {
      map.flyTo({
        center: [79.885, 6.948],
        zoom: 13.8,
        pitch: 50,
        bearing: -15,
        duration: 1800,
        essential: true
      });
    } else if (cameraPreset === 'tactical_overhead') {
      map.flyTo({
        center: [79.945, 6.945],
        zoom: 11.2,
        pitch: 0,
        bearing: 0,
        duration: 1800,
        essential: true
      });
    }
  }, [cameraPreset]);

  // 6. Handle Layer Visibility & Dynamic 3D Floating Stage Updates
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !map.isStyleLoaded()) return;

    // Toggle Sentinel-1 Orbit Swath Layer
    if (map.getLayer('orbit-swath-fill')) {
      const showOrbit = visibility.orbitGroundTrack && appMode === 'live';
      map.setLayoutProperty('orbit-swath-fill', 'visibility', showOrbit ? 'visible' : 'none');
      map.setLayoutProperty('orbit-swath-line', 'visibility', showOrbit ? 'visible' : 'none');
    }

    if (appMode === 'live') {
      // In Live Mode: Hide historical flood layers
      ['flood-june2024-3d', 'flood-june2024-line',
       'flood-may2016-3d', 'flood-may2016-line'].forEach((lId) => {
        if (map.getLayer(lId)) map.setLayoutProperty(lId, 'visibility', 'none');
      });

      // Hide historical roads
      ['roads-tier1-june2024', 'roads-tier2-june2024', 'roads-tier3-june2024', 'bridges-hazard-june2024', 'roads-tier1-casing-june2024', 'bridges-casing-june2024',
       'roads-tier1-may2016', 'roads-tier2-may2016', 'roads-tier3-may2016', 'bridges-hazard-may2016', 'roads-tier1-casing-may2016', 'bridges-casing-may2016'].forEach((lId) => {
        if (map.getLayer(lId)) map.setLayoutProperty(lId, 'visibility', 'none');
      });

      // Show the active dynamic live 3D floating stage (0 to 4)
      for (let s = 0; s < 5; s++) {
        const isCurrentStage = s === currentStage;
        ['3d', 'line'].forEach((part) => {
          const lId = `live-inundation-stage-${s}-${part}`;
          if (map.getLayer(lId)) {
            map.setLayoutProperty(lId, 'visibility', isCurrentStage ? 'visible' : 'none');
          }
        });

        // Severed roads casing & core
        ['casing', 'core'].forEach((part) => {
          const rId = `live-roads-stage-${s}-${part}`;
          if (map.getLayer(rId)) {
            map.setLayoutProperty(rId, 'visibility', isCurrentStage ? 'visible' : 'none');
          }
        });
      }
    } else {
      // In Archive Mode: Hide live dynamic stages
      for (let s = 0; s < 5; s++) {
        ['3d', 'line'].forEach((part) => {
          const lId = `live-inundation-stage-${s}-${part}`;
          if (map.getLayer(lId)) map.setLayoutProperty(lId, 'visibility', 'none');
        });
        ['casing', 'core'].forEach((part) => {
          const rId = `live-roads-stage-${s}-${part}`;
          if (map.getLayer(rId)) map.setLayoutProperty(rId, 'visibility', 'none');
        });
      }

      // Show historical event
      const isJune = floodEvent === 'june_2024';
      ['3d', 'line'].forEach((part) => {
        const juneId = `flood-june2024-${part}`;
        const mayId = `flood-may2016-${part}`;
        if (map.getLayer(juneId)) {
          map.setLayoutProperty(juneId, 'visibility', (visibility.floodSar && isJune) ? 'visible' : 'none');
        }
        if (map.getLayer(mayId)) {
          map.setLayoutProperty(mayId, 'visibility', (visibility.floodSar && !isJune) ? 'visible' : 'none');
        }
      });

      const activeRoadSuffix = isJune ? 'june2024' : 'may2016';
      const inactiveRoadSuffix = isJune ? 'may2016' : 'june2024';
      ['tier1', 'tier2', 'tier3', 'tier1-casing', 'bridges-casing', 'hazard'].forEach((suffix) => {
        let inact = '';
        let act = '';
        if (suffix === 'hazard') {
          inact = `bridges-hazard-${inactiveRoadSuffix}`;
          act = `bridges-hazard-${activeRoadSuffix}`;
        } else if (suffix === 'bridges-casing') {
          inact = `bridges-casing-${inactiveRoadSuffix}`;
          act = `bridges-casing-${activeRoadSuffix}`;
        } else if (suffix === 'tier1-casing') {
          inact = `roads-tier1-casing-${inactiveRoadSuffix}`;
          act = `roads-tier1-casing-${activeRoadSuffix}`;
        } else {
          inact = `roads-${suffix}-${inactiveRoadSuffix}`;
          act = `roads-${suffix}-${activeRoadSuffix}`;
        }

        if (map.getLayer(inact)) map.setLayoutProperty(inact, 'visibility', 'none');
        if (map.getLayer(act)) map.setLayoutProperty(act, 'visibility', visibility.severedRoads ? 'visible' : 'none');
      });
    }

    // HAND & GND
    if (map.getLayer('hand-susceptibility-fill')) {
      map.setLayoutProperty('hand-susceptibility-fill', 'visibility', visibility.handSusceptibility ? 'visible' : 'none');
    }
    if (map.getLayer('gnd-boundaries-line')) {
      map.setLayoutProperty('gnd-boundaries-line', 'visibility', visibility.gndBoundaries ? 'visible' : 'none');
      map.setLayoutProperty('gnd-boundaries-fill', 'visibility', visibility.gndBoundaries ? 'visible' : 'none');
    }

    // Facilities
    if (map.getLayer('critical-facilities-point')) {
      map.setLayoutProperty('critical-facilities-point', 'visibility', visibility.criticalFacilities ? 'visible' : 'none');
      map.setLayoutProperty('critical-facilities-glow', 'visibility', visibility.criticalFacilities ? 'visible' : 'none');
    }
  }, [appMode, floodEvent, currentStage, visibility]);

  // 7. Handle FlyTo from search / analytics card
  useEffect(() => {
    const map = mapRef.current;
    if (!map || !flyToCoords) return;

    map.flyTo({
      center: flyToCoords,
      zoom: 14.5,
      pitch: 45,
      essential: true,
      duration: 1500
    });
  }, [flyToCoords]);

  return (
    <div className="relative w-full h-full">
      <div ref={mapContainer} className="w-full h-full" />

      {/* Apple-style Glassmorphic Floating Tooltip on Hovered 3D Flood Water */}
      {hoveredFlood && (
        <div
          style={{ left: hoveredFlood.x, top: hoveredFlood.y }}
          className="absolute pointer-events-none transform -translate-x-1/2 -translate-y-full -mt-4 z-40 animate-in fade-in zoom-in-95 duration-150"
        >
          <div className="bg-slate-950/85 backdrop-blur-2xl border border-cyan-400/30 rounded-2xl shadow-[0_20px_50px_rgba(0,0,0,0.85)] p-3 text-xs w-64 text-white">
            <div className="flex items-center justify-between pb-1.5 border-b border-white/10">
              <div className="flex items-center space-x-1.5">
                <span className="w-2 h-2 rounded-full bg-cyan-400 animate-ping" />
                <span className="font-bold text-cyan-300 font-mono text-[10px] uppercase tracking-wider">
                  3D Flood Hydrodynamics
                </span>
              </div>
              <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-cyan-950 text-cyan-200 border border-cyan-800 font-mono font-bold">
                {hoveredFlood.riskLevel}
              </span>
            </div>
            <div className="mt-2 space-y-1 text-[11px]">
              <div className="flex justify-between">
                <span className="text-slate-400 text-[10px]">Basin:</span>
                <span className="font-semibold text-slate-200">{hoveredFlood.basin}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400 text-[10px]">Condition:</span>
                <span className="font-semibold text-cyan-300">{hoveredFlood.stageName}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400 text-[10px]">Extruded Water Depth:</span>
                <span className="font-bold font-mono text-white text-xs">+{hoveredFlood.waterDepthM.toFixed(1)}m</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400 text-[10px]">Inundation Area:</span>
                <span className="font-mono text-slate-300">{hoveredFlood.areaSqKm.toFixed(2)} km²</span>
              </div>
              <div className="flex justify-between pt-1 border-t border-white/10 text-[10px]">
                <span className="text-rose-400 font-semibold">Severed Roads:</span>
                <span className="font-mono text-rose-300 font-bold">{hoveredFlood.affectedRoadKm.toFixed(2)} km ({hoveredFlood.affectedBridges} Brg)</span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
