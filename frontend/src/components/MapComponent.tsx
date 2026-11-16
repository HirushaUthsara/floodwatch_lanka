import React, { useEffect, useRef } from 'react';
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
  RiverGaugeStation 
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

  const t = translations[language];

  // 1. Initialize MapLibre GL Map with Multi-Basemap & 3D Terrain Configuration
  useEffect(() => {
    if (!mapContainer.current || mapRef.current) return;

    const initialStyle: maplibregl.StyleSpecification = {
      version: 8,
      name: 'FloodWatch Photorealistic',
      sources: {
        'esri-satellite': {
          type: 'raster',
          tiles: [
            'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'
          ],
          tileSize: 256,
          maxzoom: 18,
          attribution: 'Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community'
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
          maxzoom: 20,
          layout: { visibility: visibility.basemap === 'satellite' ? 'visible' : 'none' }
        },
        {
          id: 'basemap-dark',
          type: 'raster',
          source: 'carto-dark',
          minzoom: 0,
          maxzoom: 20,
          layout: { visibility: visibility.basemap === 'dark' ? 'visible' : 'none' }
        },
        {
          id: 'basemap-terrain',
          type: 'raster',
          source: 'esri-terrain',
          minzoom: 0,
          maxzoom: 20,
          layout: { visibility: visibility.basemap === 'terrain' ? 'visible' : 'none' }
        }
      ]
    };

    const map = new maplibregl.Map({
      container: mapContainer.current,
      style: initialStyle,
      center: [79.940, 6.940],
      zoom: 12.3,
      pitch: 58, // Default 3D "God's Eye" perspective
      bearing: 68,
      maxZoom: 18,
      minZoom: 8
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

      // Atmospheric Sky & Horizon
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
        maxzoom: 12,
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
      // 4. Sentinel-1 Orbit Swath & Track Line (Deconflicted from Floods)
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
      // 6. Photorealistic Multi-Layer Water & Flood Rendering (June 2024 / May 2016)
      //    Layer 1: Deep Channel Cobalt/Navy Base (#005f73)
      //    Layer 2: Translucent Cyan Surface Sheen (#0a9396 / #00b4d8)
      //    Layer 3: Subtle Crisp Water Meniscus Edge Contour (#e0fbfc)
      // -----------------------------------------------------------------
      // June 2024 Flood (Deep Base)
      map.addLayer({
        id: 'flood-june2024-deep',
        type: 'fill',
        source: 'flood-june2024-src',
        paint: { 
          'fill-color': '#005f73', 
          'fill-opacity': 0.65 
        }
      });
      // June 2024 Flood (Cyan Surface Sheen)
      map.addLayer({
        id: 'flood-june2024-sheen',
        type: 'fill',
        source: 'flood-june2024-src',
        paint: { 
          'fill-color': '#0a9396', 
          'fill-opacity': 0.35 
        }
      });
      // June 2024 Flood (Crisp Meniscus Edge)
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

      // May 2016 Flood (Deep Abyss Base)
      map.addLayer({
        id: 'flood-may2016-deep',
        type: 'fill',
        source: 'flood-may2016-src',
        paint: { 
          'fill-color': '#3b0764', 
          'fill-opacity': 0.65 
        }
      });
      // May 2016 Flood (Surface Sheen)
      map.addLayer({
        id: 'flood-may2016-sheen',
        type: 'fill',
        source: 'flood-may2016-src',
        paint: { 
          'fill-color': '#7c3aed', 
          'fill-opacity': 0.40 
        }
      });
      // May 2016 Flood (Edge)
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
      // 7. Dynamic Live Inundation Stages (0, 1, 2, 3, 4) - Realistic Depth
      // -----------------------------------------------------------------
      const stageDeepColors = ['#005f73', '#005f73', '#085f63', '#854d0e', '#7f1d1d'];
      const stageSheenColors = ['#0a9396', '#00b4d8', '#2dd4bf', '#f59e0b', '#dc2626'];
      const stageEdgeColors = ['#e0fbfc', '#e0fbfc', '#ccfbf1', '#fef08a', '#fee2e2'];

      for (let s = 0; s < 5; s++) {
        // Deep water base
        map.addLayer({
          id: `live-inundation-stage-${s}-deep`,
          type: 'fill',
          source: `live-inundation-stage-${s}-src`,
          paint: {
            'fill-color': stageDeepColors[s],
            'fill-opacity': 0.65
          }
        });

        // Surface sheen
        map.addLayer({
          id: `live-inundation-stage-${s}-sheen`,
          type: 'fill',
          source: `live-inundation-stage-${s}-src`,
          paint: {
            'fill-color': stageSheenColors[s],
            'fill-opacity': 0.35
          }
        });

        // Water edge meniscus line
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

  // 3. Water-Like Dynamics: Animated Shimmering Wave & Meniscus Ripple Loop
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    let animFrameId: number;
    let lastUpdate = 0;

    const animateWater = (timestamp: number) => {
      // Throttle updates to ~30fps for silky smooth GPU rendering without CPU spikes
      if (timestamp - lastUpdate > 33) {
        lastUpdate = timestamp;
        if (map && map.isStyleLoaded()) {
          const t = timestamp / 1000;
          // Harmonic wave cycle (period ~3.5s)
          const wave = Math.sin(t * 1.8);
          // Modulate sheen opacity between 0.25 and 0.50
          const sheenOpacity = 0.375 + 0.125 * wave;
          // Modulate edge line opacity between 0.60 and 1.0, and edge blur
          const edgeOpacity = 0.80 + 0.20 * Math.cos(t * 1.8);
          const edgeBlur = 0.6 + 0.4 * (0.5 + 0.5 * wave);

          if (appMode === 'live') {
            const activeSheen = `live-inundation-stage-${currentStage}-sheen`;
            const activeLine = `live-inundation-stage-${currentStage}-line`;
            if (map.getLayer(activeSheen)) {
              map.setPaintProperty(activeSheen, 'fill-opacity', sheenOpacity);
            }
            if (map.getLayer(activeLine)) {
              map.setPaintProperty(activeLine, 'line-opacity', edgeOpacity);
              map.setPaintProperty(activeLine, 'line-blur', edgeBlur);
            }
          } else {
            const isJune = floodEvent === 'june_2024';
            const sheenId = isJune ? 'flood-june2024-sheen' : 'flood-may2016-sheen';
            const lineId = isJune ? 'flood-june2024-line' : 'flood-may2016-line';
            if (map.getLayer(sheenId)) {
              map.setPaintProperty(sheenId, 'fill-opacity', sheenOpacity);
            }
            if (map.getLayer(lineId)) {
              map.setPaintProperty(lineId, 'line-opacity', edgeOpacity);
              map.setPaintProperty(lineId, 'line-blur', edgeBlur);
            }
          }
        }
      }
      animFrameId = requestAnimationFrame(animateWater);
    };

    animFrameId = requestAnimationFrame(animateWater);

    return () => {
      cancelAnimationFrame(animFrameId);
    };
  }, [appMode, floodEvent, currentStage]);

  // 4. Dynamic Basemap Switching & 3D Terrain Updates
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

  // 3. Render Live River Gauges Pulsing Markers
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    gaugeMarkersRef.current.forEach((m) => m.remove());
    gaugeMarkersRef.current = [];

    if (appMode !== 'live' || !visibility.liveGauges) return;

    riverGauges.forEach((gauge) => {
      const el = document.createElement('div');
      el.className = 'cursor-pointer select-none group';
      
      const s = gauge.status || gauge.status_label || '';
      const isAlert = s.includes('Alert') || s.includes('Flood') || s.includes('Critical');
      const badgeBg = isAlert 
        ? 'bg-rose-950/90 border-rose-500/90 text-rose-300 shadow-[0_0_15px_rgba(244,63,94,0.6)]' 
        : 'bg-slate-950/90 border-cyan-500/80 text-cyan-300 shadow-[0_0_15px_rgba(6,182,212,0.5)]';
      const beaconPing = isAlert ? 'bg-rose-500' : 'bg-cyan-400';
      const displayName = (gauge.station_name || gauge.name || 'Station').split(' ')[0];
      const stageM = typeof gauge.current_stage_m === 'number' ? gauge.current_stage_m.toFixed(2) : '0.00';
      const markerCoords = (gauge.coordinates || gauge.coords || [79.9, 6.9]) as [number, number];

      el.innerHTML = `
        <div class="flex items-center space-x-1.5 px-2.5 py-1 rounded-xl border backdrop-blur-xl transition-all group-hover:scale-110 ${badgeBg}">
          <span class="relative flex h-2 w-2">
            <span class="animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${beaconPing}"></span>
            <span class="relative inline-flex rounded-full h-2 w-2 ${beaconPing}"></span>
          </span>
          <span class="text-[10px] font-bold font-mono tracking-tight">${displayName}</span>
          <span class="text-[10px] font-mono font-black text-white">${stageM}m</span>
        </div>
      `;

      el.addEventListener('click', () => {
        onSelectEntity({ type: 'gauge', data: gauge });
      });

      const marker = new maplibregl.Marker({ element: el })
        .setLngLat(markerCoords)
        .addTo(map);

      gaugeMarkersRef.current.push(marker);
    });
  }, [riverGauges, appMode, visibility.liveGauges]);

  // 4. Handle 3D Camera Presets ("God's Eye" Views)
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    if (cameraPreset === 'tactical_overhead') {
      map.flyTo({
        center: [79.945, 6.945],
        zoom: 11.2,
        pitch: 0,
        bearing: 0,
        duration: 1800,
        essential: true
      });
    } else if (cameraPreset === 'perspective_3d') {
      map.flyTo({
        center: [79.940, 6.940],
        zoom: 12.3,
        pitch: 58,
        bearing: 68,
        duration: 2000,
        essential: true
      });
    } else if (cameraPreset === 'delta_focus') {
      map.flyTo({
        center: [79.885, 6.948],
        zoom: 13.8,
        pitch: 50,
        bearing: -15,
        duration: 1800,
        essential: true
      });
    } else if (cameraPreset === 'highland_focus') {
      map.flyTo({
        center: [80.100, 6.910],
        zoom: 12.6,
        pitch: 54,
        bearing: 78,
        duration: 1800,
        essential: true
      });
    }
  }, [cameraPreset]);

  // 5. Handle Layer Visibility & Dynamic Stage Updates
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
      ['flood-june2024-deep', 'flood-june2024-sheen', 'flood-june2024-line',
       'flood-may2016-deep', 'flood-may2016-sheen', 'flood-may2016-line'].forEach((lId) => {
        if (map.getLayer(lId)) map.setLayoutProperty(lId, 'visibility', 'none');
      });

      // Hide historical roads
      ['roads-tier1-june2024', 'roads-tier2-june2024', 'roads-tier3-june2024', 'bridges-hazard-june2024', 'roads-tier1-casing-june2024', 'bridges-casing-june2024',
       'roads-tier1-may2016', 'roads-tier2-may2016', 'roads-tier3-may2016', 'bridges-hazard-may2016', 'roads-tier1-casing-may2016', 'bridges-casing-may2016'].forEach((lId) => {
        if (map.getLayer(lId)) map.setLayoutProperty(lId, 'visibility', 'none');
      });

      // Show the active dynamic live stage (0 to 4)
      for (let s = 0; s < 5; s++) {
        const isCurrentStage = s === currentStage;
        ['deep', 'sheen', 'line'].forEach((part) => {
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
        ['deep', 'sheen', 'line'].forEach((part) => {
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
      ['deep', 'sheen', 'line'].forEach((part) => {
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

  // 6. Handle FlyTo from search / analytics card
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
    </div>
  );
};
