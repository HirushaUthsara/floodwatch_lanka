import urllib.request
import json
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

def query_stac(collection, bbox, datetime_range, limit=100):
    url = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
    query = {
        "collections": [collection],
        "bbox": bbox,
        "datetime": datetime_range,
        "limit": limit
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(query).encode("utf-8"),
        headers={
            "User-Agent": "Mozilla/5.0",
            "Content-Type": "application/json"
        }
    )
    with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
        return json.loads(resp.read().decode("utf-8"))

# Sri Lanka bounding box: [79.5, 5.8, 82.0, 9.9]
# Bbox for Central / Dry Zone agricultural belt (Anuradhapura/Polonnaruwa): [80.2, 7.8, 81.2, 8.6]
agri_bbox = [80.2, 7.8, 81.2, 8.6]

print("=== 1. ANALYZING SENTINEL-2 OPTICAL CLOUD COVER FOR SRI LANKA AGRI BELT ===")
# Test Maha Season (e.g., Nov 2023 - Jan 2024)
maha_s2 = query_stac("sentinel-2-l2a", agri_bbox, "2023-11-01T00:00:00Z/2024-01-31T23:59:59Z", limit=100)
maha_feats = maha_s2.get("features", [])
maha_clouds = [f.get("properties", {}).get("eo:cloud_cover", 100) for f in maha_feats]

print(f"Maha Season (Nov 2023 - Jan 2024) Sentinel-2 passes: {len(maha_clouds)}")
if maha_clouds:
    under_20 = [c for c in maha_clouds if c < 20]
    under_50 = [c for c in maha_clouds if c < 50]
    avg_cloud = sum(maha_clouds) / len(maha_clouds)
    print(f"  Average Cloud Cover: {round(avg_cloud, 1)}%")
    print(f"  Clear/Usable scenes (<20% cloud): {len(under_20)} ({round(len(under_20)/len(maha_clouds)*100, 1)}%)")
    print(f"  Partially usable (<50% cloud): {len(under_50)} ({round(len(under_50)/len(maha_clouds)*100, 1)}%)")
    print(f"  Completely obscured (>80% cloud): {len([c for c in maha_clouds if c > 80])} ({round(len([c for c in maha_clouds if c > 80])/len(maha_clouds)*100, 1)}%)")

# Test Yala Season (May 2024 - July 2024)
yala_s2 = query_stac("sentinel-2-l2a", agri_bbox, "2024-05-01T00:00:00Z/2024-07-31T23:59:59Z", limit=100)
yala_feats = yala_s2.get("features", [])
yala_clouds = [f.get("properties", {}).get("eo:cloud_cover", 100) for f in yala_feats]

print(f"\nYala Season (May 2024 - July 2024) Sentinel-2 passes: {len(yala_clouds)}")
if yala_clouds:
    under_20 = [c for c in yala_clouds if c < 20]
    under_50 = [c for c in yala_clouds if c < 50]
    avg_cloud = sum(yala_clouds) / len(yala_clouds)
    print(f"  Average Cloud Cover: {round(avg_cloud, 1)}%")
    print(f"  Clear/Usable scenes (<20% cloud): {len(under_20)} ({round(len(under_20)/len(yala_clouds)*100, 1)}%)")
    print(f"  Partially usable (<50% cloud): {len(under_50)} ({round(len(under_50)/len(yala_clouds)*100, 1)}%)")

print("\n=== 2. ANALYZING SENTINEL-1 SAR REVISIT OVER SRI LANKA ===")
# Query Sentinel-1 GRD via Planetary Computer or ASF DAAC
s1_res = query_stac("sentinel-1-grd", agri_bbox, "2024-01-01T00:00:00Z/2024-02-28T23:59:59Z", limit=50)
s1_feats = s1_res.get("features", [])
print(f"Sentinel-1 GRD acquisitions over agri bbox in Jan-Feb 2024 (60 days): {len(s1_feats)}")
dates = sorted([f.get("properties", {}).get("datetime", "")[:10] for f in s1_feats])
unique_dates = sorted(list(set(dates)))
print(f"Unique acquisition dates ({len(unique_dates)}): {unique_dates}")
if len(unique_dates) > 1:
    import datetime
    d_objs = [datetime.datetime.strptime(d, "%Y-%m-%d") for d in unique_dates]
    diffs = [(d_objs[i] - d_objs[i-1]).days for i in range(1, len(d_objs))]
    print(f"Revisit intervals (days): {diffs}")
    print(f"Average revisit interval: {round(sum(diffs)/len(diffs), 1)} days")
