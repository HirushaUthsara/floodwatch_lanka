/**
 * RainViewer Free API Service
 * Fetches real-time precipitation radar tiles covering Sri Lanka and the Indian Ocean.
 */

export interface RainViewerMetadata {
  host: string;
  timestamp: number;
  timeString: string;
  tileUrl: string;
}

const FALLBACK_RADAR_TILE = 'https://tilecache.rainviewer.com/v2/radar/445393abc015/256/{z}/{x}/{y}/2/1_1.png';

export async function fetchRainViewerRadar(): Promise<RainViewerMetadata> {
  try {
    const res = await fetch('https://api.rainviewer.com/public/weather-maps.json');
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    
    const host = data.host || 'https://tilecache.rainviewer.com';
    const past = data.radar?.past;
    
    if (past && past.length > 0) {
      const latest = past[past.length - 1];
      const timestamp = latest.time;
      const date = new Date(timestamp * 1000);
      return {
        host,
        timestamp,
        timeString: date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }),
        // Color scheme 2: Universal Radar Reflectivity (dBZ)
        tileUrl: `${host}${latest.path}/256/{z}/{x}/{y}/2/1_1.png`
      };
    }
  } catch (err) {
    console.warn('[RainViewer] Failed to fetch live weather maps, using cached radar frame:', err);
  }

  return {
    host: 'https://tilecache.rainviewer.com',
    timestamp: Math.floor(Date.now() / 1000),
    timeString: 'Live Cache',
    tileUrl: FALLBACK_RADAR_TILE
  };
}
