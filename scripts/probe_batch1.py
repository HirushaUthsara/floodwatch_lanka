import urllib.request
import urllib.error
import json
import ssl
import sys
import time

def check_url(url, method="HEAD", headers=None, timeout=15):
    if headers is None:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) SriLankaCivicDataAudit/1.0"}
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    
    req = urllib.request.Request(url, headers=headers, method=method)
    start = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            elapsed = time.time() - start
            return {
                "status": resp.status,
                "reason": resp.reason,
                "headers": dict(resp.headers),
                "url": resp.url,
                "elapsed_sec": round(elapsed, 3),
                "error": None
            }
    except urllib.error.HTTPError as e:
        elapsed = time.time() - start
        return {
            "status": e.code,
            "reason": e.reason,
            "headers": dict(e.headers) if hasattr(e, "headers") else {},
            "url": url,
            "elapsed_sec": round(elapsed, 3),
            "error": f"HTTPError: {e.code} {e.reason}"
        }
    except Exception as e:
        elapsed = time.time() - start
        return {
            "status": None,
            "reason": None,
            "headers": {},
            "url": url,
            "elapsed_sec": round(elapsed, 3),
            "error": str(e)
        }

if __name__ == "__main__":
    urls = [
        ("Geofabrik OSM Sri Lanka PBF", "https://download.geofabrik.de/asia/sri-lanka-latest.osm.pbf"),
        ("Geofabrik OSM Sri Lanka MD5", "https://download.geofabrik.de/asia/sri-lanka-latest.osm.pbf.md5"),
        ("HDX CKAN API Sri Lanka COD-AB", "https://data.humdata.org/api/3/action/package_show?id=cod-ab-lka"),
        ("HARTI HTTP", "http://www.harti.gov.lk/"),
        ("HARTI HTTPS", "https://harti.gov.lk/"),
        ("CHIRPS UCSB Directory", "https://data.chc.ucsb.edu/products/CHIRPS-2.0/"),
        ("Planetary Computer STAC Collections", "https://planetarycomputer.microsoft.com/api/stac/v1/collections"),
        ("CDSE STAC Collections", "https://catalogue.dataspace.copernicus.eu/stac/collections"),
        ("ASF DAAC Health", "https://api.daac.asf.alaska.edu/services/search/param?platform=SENTINEL-1&output=json&maxResults=1")
    ]
    
    print("--- URL PROBE RESULTS ---")
    for name, u in urls:
        res = check_url(u, method="GET" if "api" in u or "action" in u or "Collections" in u else "HEAD")
        print(f"[{name}] {u}")
        print(f"  Status: {res['status']} | Time: {res['elapsed_sec']}s | Error: {res['error']}")
        if res['status'] == 200:
            print(f"  Content-Type: {res['headers'].get('Content-Type')}")
            print(f"  Content-Length: {res['headers'].get('Content-Length')}")
            print(f"  Last-Modified: {res['headers'].get('Last-Modified')}")
        print("-" * 50)
