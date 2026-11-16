import urllib.request
import ssl
import xml.etree.ElementTree as ET

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

locations = [
    ("Habarana / Gal Oya Junction", "80.73,8.02,80.77,8.05"),
    ("Hingurakgoda / Minneriya", "80.93,8.03,80.98,8.06"),
    ("Kantale (Trincomalee Line)", "80.96,8.35,81.00,8.38")
]

for name, bbox in locations:
    url = f"https://api.openstreetmap.org/api/0.6/map?bbox={bbox}"
    print(f"\n--- Location: {name} (bbox: {bbox}) ---", flush=True)
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    try:
        with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
            xml_data = r.read().decode('utf-8')
            root = ET.fromstring(xml_data)
            railway_ways = []
            signals = []
            for way in root.findall('way'):
                tags = {tag.attrib['k']: tag.attrib['v'] for tag in way.findall('tag')}
                if 'railway' in tags:
                    railway_ways.append({'id': way.attrib['id'], 'tags': tags})
            for node in root.findall('node'):
                tags = {tag.attrib['k']: tag.attrib['v'] for tag in node.findall('tag')}
                if any('signal' in k or 'railway' in k for k in tags.keys()):
                    signals.append({'id': node.attrib['id'], 'tags': tags})
            print(f"Railway tracks found: {len(railway_ways)}", flush=True)
            for rw in railway_ways[:3]:
                print("  Track:", rw, flush=True)
            print(f"Railway nodes / signals found: {len(signals)}", flush=True)
            for s in signals[:3]:
                print("  Signal/Node:", s, flush=True)
    except Exception as e:
        print(f"Error querying {name}: {e}", flush=True)
