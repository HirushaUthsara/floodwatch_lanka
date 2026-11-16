import urllib.request
import ssl
import xml.etree.ElementTree as ET

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# Query OSM API directly for a bbox around Galgamuwa (Northern line)
# Bounding box: min_lon, min_lat, max_lon, max_lat
# Galgamuwa coords: lat 8.0167, lon 80.2833
url = "https://api.openstreetmap.org/api/0.6/map?bbox=80.27,8.01,80.30,8.03"
print(f"Requesting OSM API: {url}", flush=True)
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
try:
    with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
        print(f"Status: {r.status}, Length: {r.headers.get('Content-Length')}", flush=True)
        xml_data = r.read().decode('utf-8')
        root = ET.fromstring(xml_data)
        railway_ways = []
        for way in root.findall('way'):
            tags = {tag.attrib['k']: tag.attrib['v'] for tag in way.findall('tag')}
            if 'railway' in tags:
                railway_ways.append({
                    'id': way.attrib['id'],
                    'tags': tags
                })
        print(f"Railway ways found in Galgamuwa box: {len(railway_ways)}", flush=True)
        for rw in railway_ways:
            print("  Way:", rw, flush=True)
except Exception as e:
    print(f"OSM API error: {e}", flush=True)
