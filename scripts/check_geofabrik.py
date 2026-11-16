import urllib.request

urls = [
    "https://download.geofabrik.de/asia/sri-lanka.html",
    "https://download.geofabrik.de/asia/sri-lanka-latest.osm.pbf",
    "https://download.geofabrik.de/asia/sri-lanka-latest-free.shp.zip",
    "https://download.geofabrik.de/asia/sri-lanka-latest.osm.bz2"
]

for u in urls:
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}, method="HEAD")
        with urllib.request.urlopen(req, timeout=8) as r:
            print(f"[{r.status}] {u}")
            print(f"  Content-Length: {r.headers.get('Content-Length')} bytes ({round(int(r.headers.get('Content-Length', 0))/(1024*1024), 2)} MB)")
            print(f"  Last-Modified: {r.headers.get('Last-Modified')}")
    except Exception as e:
        print(f"Error {u}: {e}")
