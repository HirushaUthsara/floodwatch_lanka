const fs = require('fs');
const path = 'C:/Users/hirushau/.gemini/antigravity/scratch/sri_lanka_civic_data/frontend/dist/';
const html = fs.readFileSync(path + 'index.html', 'utf8');
console.log('HTML loaded, length:', html.length);

const jsFiles = fs.readdirSync(path + 'assets').filter(f => f.endsWith('.js'));
const cssFiles = fs.readdirSync(path + 'assets').filter(f => f.endsWith('.css'));

if (jsFiles.length === 0 || cssFiles.length === 0) {
  throw new Error('No JS or CSS bundles found!');
}

const jsPath = path + 'assets/' + jsFiles[0];
const cssPath = path + 'assets/' + cssFiles[0];
const js = fs.readFileSync(jsPath, 'utf8');
const css = fs.readFileSync(cssPath, 'utf8');

console.log(`JS bundle (${jsFiles[0]}): ${(js.length / 1024).toFixed(1)} KB`);
console.log(`CSS bundle (${cssFiles[0]}): ${(css.length / 1024).toFixed(1)} KB`);

// Check critical keywords in JS bundle
const criticalKeywords = [
  'maplibregl',
  'tacticalOverhead',
  'perspective3d',
  'deltaFocus',
  'highlandFocus',
  'riverStageSimulator',
  'EPSG:5235',
  'Hanwella',
  'Ratnapura',
  'Sedawatte',
  'live_river_gauges',
  'live_inundation_stage',
  'live_severed_roads_stage',
  'rainviewer',
  'hillshade',
  'satellite',
  'ResizeObserver',
  'MODERATE RISK'
];

let missing = 0;
for (const kw of criticalKeywords) {
  if (js.includes(kw)) {
    console.log(`  [OK] Found keyword: ${kw}`);
  } else {
    console.warn(`  [MISSING] ${kw}`);
    missing++;
  }
}

if (missing === 0) {
  console.log('\n>>> All critical bundle components and telemetry bindings verified!');
} else {
  console.error(`\n>>> ${missing} keywords missing!`);
  process.exit(1);
}
