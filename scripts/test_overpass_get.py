import urllib.request
import ssl
import json

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = "https://overpass-api.de/api/interpreter?data=%5Bout%3Ajson%5D%5Btimeout%3A10%5D%3Bway%5B%22railway%22%3D%22rail%22%5D(7.98%2C80.25%2C8.05%2C80.30)%3Bout%20tags%205%3B"
print("Requesting Overpass GET...", flush=True)
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
try:
    with urllib.request.urlopen(req, timeout=12, context=ctx) as r:
        print(f"Status: {r.status}", flush=True)
        data = json.loads(r.read().decode('utf-8'))
        print("Elements:", json.dumps(data.get('elements', []), indent=2), flush=True)
except Exception as e:
    print(f"Error: {e}", flush=True)
