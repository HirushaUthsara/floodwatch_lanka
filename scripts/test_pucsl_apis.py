import urllib.request
import ssl
import json

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'application/json'
}

base_url = "https://gendata.pucsl.gov.lk"

endpoints = [
    "/api/metadata/latest-year",
    "/api/metadata/power-plants",
    "/api/metadata/power-plant-complexes",
    "/api/metadata/plant-capacities",
    "/api/daily-generation-statistics",
    "/api/actual-system-dispatch",
    "/api/day-ahead-dispatch",
    "/api/bulk-supply-tariff/energy",
    "/api/bulk-supply-tariff/capacity",
    "/api/reservoir/storage-rainfall",
    "/api/station-data/locations"
]

print("=== Testing PUCSL Live REST API Endpoints ===", flush=True)

for ep in endpoints:
    url = base_url + ep
    print(f"\n--- Testing Endpoint: {url} ---", flush=True)
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
            status = r.status
            ct = r.headers.get('Content-Type')
            data = r.read()
            print(f"Status: {status}, Content-Type: {ct}, Response Bytes: {len(data)}", flush=True)
            try:
                parsed = json.loads(data.decode('utf-8'))
                if isinstance(parsed, list):
                    print(f"Returned Array of length: {len(parsed)}", flush=True)
                    if len(parsed) > 0:
                        print("Sample item:", json.dumps(parsed[0], indent=2)[:500], flush=True)
                elif isinstance(parsed, dict):
                    print(f"Returned Object keys: {list(parsed.keys())}", flush=True)
                    print("Sample content:", json.dumps(parsed, indent=2)[:500], flush=True)
            except Exception as e_json:
                print(f"Non-JSON or parse error: {e_json}", flush=True)
                print("First 300 chars:", data[:300], flush=True)
    except Exception as e:
        print(f"Error: {e}", flush=True)
