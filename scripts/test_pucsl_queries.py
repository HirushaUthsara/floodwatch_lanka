import urllib.request
import ssl
import json

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
    'Accept': 'application/json'
}

base_url = "https://gendata.pucsl.gov.lk"

test_queries = [
    "/api/daily-generation-statistics?from=2023-12-01&to=2023-12-02&dateAggregation=day",
    "/api/daily-generation-statistics?from=2023-12-01T00:00:00.000Z&to=2023-12-02T00:00:00.000Z&dateAggregation=day",
    "/api/daily-generation-statistics?from=2023-12-01&to=2023-12-02&dateAggregation=Day",
    "/api/actual-system-dispatch?from=2023-12-01&to=2023-12-02&dateAggregation=day",
    "/api/actual-system-dispatch?from=2023-12-01T00:00:00.000Z&to=2023-12-02T00:00:00.000Z&dateAggregation=day",
    "/api/reservoir/storage-rainfall?from=2023-12-01&to=2023-12-02&dateAggregation=day",
    "/api/metadata/latest-year"
]

for t in test_queries:
    url = base_url + t
    print(f"Testing: {t}", flush=True)
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
            data = json.loads(r.read().decode('utf-8'))
            print(f"  -> SUCCESS! Status: {r.status}, Keys: {list(data.keys())}")
            items = data.get('data', [])
            print(f"  -> Items count: {len(items) if isinstance(items, list) else items}")
            if isinstance(items, list) and len(items) > 0:
                print(f"  -> Sample item: {json.dumps(items[0], indent=2)}")
    except Exception as e:
        print(f"  -> Error: {e}")
