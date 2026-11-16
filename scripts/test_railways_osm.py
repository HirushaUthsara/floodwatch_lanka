import urllib.request
import urllib.parse
import ssl
import json

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {'User-Agent': 'Mozilla/5.0'}

# 1. Probe Sri Lanka Railways website
railway_urls = [
    "http://www.railway.gov.lk",
    "https://www.railway.gov.lk",
    "http://slr.gov.lk",
    "https://eservices.railway.gov.lk",
    "https://seatreservation.railway.gov.lk"
]

print("=== Probing Sri Lanka Railways (SLR) Endpoints ===")
for u in railway_urls:
    try:
        req = urllib.request.Request(u, headers=headers)
        with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
            print(f"URL: {u} -> Status: {r.status}, Content-Type: {r.headers.get('Content-Type')}, Size: {len(r.read())}")
    except Exception as e:
        print(f"URL: {u} -> Error: {e}")

# 2. Query Overpass API for Sri Lanka railway tracks
print("\n=== Querying OSM Overpass API for Sri Lanka Railway Tracks ===")
overpass_url = "https://overpass-api.de/api/interpreter"

# Query count of railway=rail ways in Sri Lanka, and inspect tags for maxspeed, signals, lines
query = """
[out:json][timeout:25];
area["ISO3166-1"="LK"][admin_level=2]->.srilanka;
(
  way["railway"="rail"](area.srilanka);
);
out tags count;
"""

try:
    data = urllib.parse.urlencode({'data': query}).encode('utf-8')
    req = urllib.request.Request(overpass_url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
        res = json.loads(r.read().decode('utf-8'))
        print(f"Overpass Count Result: {json.dumps(res.get('elements', []), indent=2)}")
except Exception as e:
    print(f"Overpass Count Error: {e}")

# 3. Query specific segments: Galgamuwa, Habarana, Polonnaruwa, Kantale railway ways and tags
query_details = """
[out:json][timeout:30];
area["ISO3166-1"="LK"][admin_level=2]->.srilanka;
(
  way["railway"="rail"]["name"~"Northern|Batticaloa|Trincomalee",i](area.srilanka);
  way["railway"="rail"](around:5000, 8.0167, 80.2833); // Galgamuwa
  way["railway"="rail"](around:5000, 8.0333, 80.7500); // Habarana
);
out tags 20;
"""
try:
    data = urllib.parse.urlencode({'data': query_details}).encode('utf-8')
    req = urllib.request.Request(overpass_url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=35, context=ctx) as r:
        res = json.loads(r.read().decode('utf-8'))
        elements = res.get('elements', [])
        print(f"\nFetched detailed railway elements: {len(elements)}")
        for el in elements[:10]:
            print(f"ID: {el.get('id')}, Tags: {json.dumps(el.get('tags'))}")
except Exception as e:
    print(f"Overpass Details Error: {e}")
