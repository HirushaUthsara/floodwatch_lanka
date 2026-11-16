import urllib.request
import urllib.parse
import json
import time

# Test multiple Overpass endpoints
endpoints = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://lz4.overpass-api.de/api/interpreter"
]

# Simple query for Kelani Ganga river in Sri Lanka
query = """[out:json][timeout:20];
way["waterway"="river"]["name"="Kelani Ganga"](6.85,79.80,7.10,80.20);
out tags 5;
"""

for ep in endpoints:
    print(f"Testing {ep}...")
    try:
        data = urllib.parse.urlencode({"data": query}).encode("utf-8")
        req = urllib.request.Request(
            ep,
            data=data,
            headers={
                "User-Agent": "SriLankaCivicDataExplorer/1.0 (teamwork-subagent@srilankacivic.org)",
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "Accept": "*/*"
            }
        )
        start = time.time()
        with urllib.request.urlopen(req, timeout=15) as resp:
            elapsed = time.time() - start
            print(f"  Status: {resp.status} (Elapsed: {round(elapsed, 2)}s)")
            content = resp.read().decode("utf-8")
            res_json = json.loads(content)
            elements = res_json.get("elements", [])
            print(f"  Elements found: {len(elements)}")
            for el in elements[:3]:
                print(f"    ID: {el.get('id')}, Tags: {el.get('tags')}")
            break
    except urllib.error.HTTPError as e:
        print(f"  HTTPError: {e.code} {e.reason}")
        err_body = e.read().decode('utf-8', errors='ignore')
        print(f"  Body snippet: {err_body[:200]}")
    except Exception as e:
        print(f"  Error: {e}")
