import urllib.request
import urllib.parse
import ssl
import json
import time

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# Simple query for Kelani basin primary highways
query = """[out:json][timeout:20];
(
  way["highway"="primary"](6.90,79.85,7.00,79.95);
);
out geom 10;
"""

endpoints = [
    "https://overpass.private.coffee/api/interpreter",
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://lz4.overpass-api.de/api/interpreter"
]

data = urllib.parse.urlencode({"data": query}).encode("utf-8")
for ep in endpoints:
    print(f"Trying {ep}...")
    try:
        req = urllib.request.Request(
            ep,
            data=data,
            headers={"User-Agent": "FloodWatch-Lanka/1.0 (civic-tech-swarmlab)"}
        )
        t0 = time.time()
        with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
            content = resp.read().decode("utf-8")
            res = json.loads(content)
            elements = res.get("elements", [])
            print(f"Success! {len(elements)} elements fetched in {time.time()-t0:.2f}s from {ep}")
            break
    except Exception as e:
        print(f"Endpoint {ep} failed: {e}")
