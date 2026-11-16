import urllib.request
import urllib.parse
import ssl
import json

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# Geofabrik probe
geofabrik_url = "https://download.geofabrik.de/asia/sri-lanka-latest.osm.pbf"
req = urllib.request.Request(geofabrik_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
req.get_method = lambda: 'HEAD'
try:
    with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
        print(f"Geofabrik HEAD: Status={r.status}, Content-Length={r.headers.get('Content-Length')}, Last-Modified={r.headers.get('Last-Modified')}")
except Exception as e:
    print(f"Geofabrik error: {e}")

# Overpass API with proper User-Agent
overpass_url = "https://overpass-api.de/api/interpreter"
headers = {
    'User-Agent': 'CivicDataResearchBot/1.0 (contact: civicdata@research.lka)',
    'Content-Type': 'application/x-www-form-urlencoded'
}

query = """
[out:json][timeout:25];
area["ISO3166-1"="LK"][admin_level=2]->.srilanka;
way["railway"="rail"](area.srilanka);
out count;
"""

try:
    data = urllib.parse.urlencode({'data': query}).encode('utf-8')
    req = urllib.request.Request(overpass_url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=25, context=ctx) as r:
        res = json.loads(r.read().decode('utf-8'))
        print("Overpass Count:", json.dumps(res, indent=2))
except Exception as e:
    print(f"Overpass count error: {e}")

# Detailed railway tag probe in Sri Lanka
query2 = """
[out:json][timeout:25];
(
  way["railway"="rail"](7.9, 80.1, 8.2, 80.5); // Galgamuwa / Maho area bounding box
  way["railway"="rail"](7.9, 80.6, 8.2, 81.0); // Habarana / Polonnaruwa area bounding box
);
out tags 20;
"""

try:
    data = urllib.parse.urlencode({'data': query2}).encode('utf-8')
    req = urllib.request.Request(overpass_url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=25, context=ctx) as r:
        res = json.loads(r.read().decode('utf-8'))
        elements = res.get('elements', [])
        print(f"Fetched {len(elements)} sample railway ways around Galgamuwa and Habarana:")
        for el in elements[:8]:
            print(f"Way ID: {el.get('id')}, Tags: {json.dumps(el.get('tags'))}")
except Exception as e:
    print(f"Overpass query2 error: {e}")
