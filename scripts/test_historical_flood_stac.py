import urllib.request
import json

def test_stac():
    url = "https://catalogue.dataspace.copernicus.eu/stac/search"
    # Bounding box for Western Province / Colombo / Kelani Basin [min_lon, min_lat, max_lon, max_lat]
    payload = {
        "collections": ["sentinel-1-grd"],
        "bbox": [79.8, 6.7, 80.2, 7.1],
        "datetime": "2024-05-25T00:00:00Z/2024-06-10T23:59:59Z",
        "limit": 5
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "FloodWatch-Lanka/1.0"}
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            features = data.get("features", [])
            print(f"Verified: Found {len(features)} Sentinel-1 radar scenes covering Western Sri Lanka during the June 2024 flood event!")
            for feat in features:
                dt = feat.get("properties", {}).get("datetime")
                orbit = feat.get("properties", {}).get("sat:orbit_state", "N/A")
                granule_id = feat.get("id")
                print(f" - Date: {dt} | Orbit: {orbit} | ID: {granule_id[:45]}...")
    except Exception as e:
        print(f"STAC API query error: {e}")

if __name__ == "__main__":
    test_stac()
