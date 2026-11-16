import urllib.request
import ssl
import json

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {'User-Agent': 'Mozilla/5.0'}

# 1. Planetary Computer STAC for land cover
pc_url = "https://planetarycomputer.microsoft.com/api/stac/v1/collections"
print(f"--- Querying Planetary Computer Collections: {pc_url} ---", flush=True)
try:
    req = urllib.request.Request(pc_url, headers=headers)
    with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
        data = json.loads(r.read().decode('utf-8'))
        collections = data.get('collections', [])
        print(f"Total PC collections: {len(collections)}", flush=True)
        forest_collections = [c['id'] for c in collections if any(k in c['id'].lower() for k in ['cover', 'forest', 'lulc', 'tree', 'worldcover'])]
        print(f"Forest/Land Cover collections: {forest_collections}", flush=True)
        
        # Check details of esa-worldcover and io-lulc-9-class
        for col_id in ['esa-worldcover', 'io-lulc-9-class']:
            col_url = f"https://planetarycomputer.microsoft.com/api/stac/v1/collections/{col_id}"
            try:
                r_col = urllib.request.urlopen(urllib.request.Request(col_url, headers=headers), timeout=10, context=ctx)
                c_data = json.loads(r_col.read().decode('utf-8'))
                print(f"Collection [{col_id}]: Title='{c_data.get('title')}', Spatial Res='{c_data.get('item_assets', {})}'", flush=True)
            except Exception as e:
                print(f"Error fetching {col_id}: {e}", flush=True)
except Exception as e:
    print(f"Error fetching PC collections: {e}", flush=True)

# 2. Global Forest Watch API
gfw_url = "https://data-api.globalforestwatch.org/dataset/gfw_integrated_alerts/latest"
print(f"\n--- Querying GFW API: {gfw_url} ---", flush=True)
try:
    req = urllib.request.Request(gfw_url, headers=headers)
    with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
        print(f"GFW Status: {r.status}, Content-Type: {r.headers.get('Content-Type')}", flush=True)
        gfw_data = json.loads(r.read().decode('utf-8'))
        print(f"GFW Response keys: {list(gfw_data.keys())}", flush=True)
except Exception as e:
    print(f"GFW API probe result: {e}", flush=True)
