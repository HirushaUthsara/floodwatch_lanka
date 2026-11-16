import urllib.request
import urllib.parse
import ssl
import json

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

overpass_endpoints = [
    "https://overpass-api.de/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter"
]

# Query OSM for Sri Lanka railways: Galgamuwa, Habarana, Polonnaruwa, Kantale
# We query railway=rail with bounding boxes covering Northern line (Galgamuwa) and Batticaloa/Trincomalee lines (Habarana, Polonnaruwa, Hingurakgoda, Kantale)
ql_query = """
[out:json][timeout:30];
(
  // Galgamuwa (Northern Line)
  way["railway"="rail"](7.95, 80.20, 8.10, 80.35);
  // Habarana & Minneriya & Hingurakgoda (Batticaloa / Trincomalee Lines)
  way["railway"="rail"](8.00, 80.70, 8.15, 81.00);
  // Kantale (Trincomalee Line)
  way["railway"="rail"](8.30, 80.95, 8.45, 81.10);
);
out body 30;
"""

for ep in overpass_endpoints:
    print(f"Testing Overpass endpoint: {ep}")
    try:
        req = urllib.request.Request(
            ep,
            data=urllib.parse.urlencode({'data': ql_query}).encode('utf-8'),
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko)',
                'Content-Type': 'application/x-www-form-urlencoded'
            }
        )
        with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
            res = json.loads(r.read().decode('utf-8'))
            elements = res.get('elements', [])
            print(f"Success from {ep}! Elements returned: {len(elements)}")
            
            # Inspect tags across all returned elements
            maxspeed_count = 0
            signals_count = 0
            gauge_count = 0
            name_count = 0
            lines_set = set()
            tags_samples = []

            for el in elements:
                tags = el.get('tags', {})
                if 'maxspeed' in tags: maxspeed_count += 1
                if 'railway:signal' in tags or 'signal' in tags: signals_count += 1
                if 'gauge' in tags: gauge_count += 1
                if 'name' in tags:
                    name_count += 1
                    lines_set.add(tags['name'])
                if len(tags_samples) < 5:
                    tags_samples.append({'id': el['id'], 'tags': tags})
            
            print(f"Summary across {len(elements)} track segments:")
            print(f"  Named tracks: {name_count} ({lines_set})")
            print(f"  Tracks with gauge: {gauge_count}")
            print(f"  Tracks with maxspeed tag: {maxspeed_count}")
            print(f"  Tracks with signal tag: {signals_count}")
            print("Sample element tags:")
            for s in tags_samples:
                print("  ", s)
            break
    except Exception as e:
        print(f"Error from {ep}: {e}")
