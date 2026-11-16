import urllib.request
import urllib.parse
import urllib.error
import json
import ssl
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) SriLankaCivicDataAudit/1.0"}

def fetch(url, headers_dict=None, timeout=20, method="GET", data=None):
    h = headers.copy()
    if headers_dict:
        h.update(headers_dict)
    req = urllib.request.Request(url, headers=h, method=method, data=data)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            return {
                "status": resp.status,
                "headers": dict(resp.headers),
                "body": resp.read(),
                "error": None
            }
    except urllib.error.HTTPError as e:
        return {
            "status": e.code,
            "headers": dict(e.headers) if hasattr(e, "headers") else {},
            "body": e.read() if hasattr(e, "read") else b"",
            "error": f"HTTPError {e.code}: {e.reason}"
        }
    except Exception as e:
        return {
            "status": None,
            "headers": {},
            "body": b"",
            "error": str(e)
        }

print("=== 1. CHIRPS PATH DISCOVERY ===")
res_chc = fetch("https://data.chc.ucsb.edu/products/")
print(f"CHC Products status: {res_chc['status']}")
if res_chc['status'] == 200:
    html = res_chc['body'].decode('utf-8', errors='ignore')
    links = re.findall(r'href=[\'"]([^\'"]+)[\'"]', html)
    chirps_links = [l for l in links if 'chirp' in l.lower()]
    print("CHIRPS links under /products/:", chirps_links)
    for cl in chirps_links[:3]:
        sub_url = f"https://data.chc.ucsb.edu/products/{cl.lstrip('/')}"
        sub_res = fetch(sub_url)
        print(f"  Subdir {sub_url} status: {sub_res['status']}")
        if sub_res['status'] == 200:
            sub_html = sub_res['body'].decode('utf-8', errors='ignore')
            sub_sub_links = re.findall(r'href=[\'"]([^\'"]+)[\'"]', sub_html)
            print(f"    Sub-links ({len(sub_sub_links)}): {sub_sub_links[:6]}")

print("\n=== 2. OVERPASS API QUERY DEBUG ===")
# Overpass requires specific User-Agent and query syntax
# Let's test GET request with urlencoded query
overpass_ql = """[out:json][timeout:25];
area["ISO3166-1"="LK"]->.srilanka;
(
  way["waterway"="river"](area.srilanka);
);
out tags 5;
"""
overpass_url = "https://overpass-api.de/api/interpreter?data=" + urllib.parse.quote(overpass_ql)
res_op = fetch(overpass_url, headers_dict={"User-Agent": "CivicDataAuditSriLanka/1.0 (contact: research@example.com)"})
print(f"Overpass GET Status: {res_op['status']}")
if res_op['status'] == 200:
    try:
        op_json = json.loads(res_op['body'].decode('utf-8'))
        print(f"Overpass Elements: {len(op_json.get('elements', []))}")
        for el in op_json.get('elements', [])[:3]:
            print("  River:", el.get('tags', {}).get('name'), "|", el.get('tags'))
    except Exception as e:
        print("Overpass JSON error:", e)
else:
    print("Overpass error response:", res_op['body'][:200])

print("\n=== 3. HARTI DAILY & WEEKLY PRICE PAGES ===")
harti_pages = [
    "http://www.harti.gov.lk/daily-price.php",
    "http://www.harti.gov.lk/weekly-price.php",
    "http://www.harti.gov.lk/monthly-price.php",
    "http://www.harti.gov.lk/mobitel-price.php"
]
for hp in harti_pages:
    r = fetch(hp)
    print(f"HARTI Page [{r['status']}] {hp} ({len(r['body'])} bytes)")
    if r['status'] == 200:
        html = r['body'].decode('utf-8', errors='ignore')
        # check dates, tables, forms, or downloads
        dates = re.findall(r'\b(202[0-9][-/.][0-9]{1,2}[-/.][0-9]{1,2})\b', html)
        pdf_links = [l for l in re.findall(r'href=[\'"]([^\'"]+\.pdf)[\'"]', html, re.I)]
        xls_links = [l for l in re.findall(r'href=[\'"]([^\'"]+\.xlsx?)[\'"]', html, re.I)]
        print(f"  Dates mentioned: {set(dates[:8])}")
        print(f"  PDF links found ({len(pdf_links)}): {pdf_links[:5]}")
        print(f"  XLS links found ({len(xls_links)}): {xls_links[:5]}")
        # Check title or h1/h2
        titles = re.findall(r'<h[1-3][^>]*>(.*?)</h[1-3]>', html, re.I | re.DOTALL)
        clean_titles = [re.sub(r'<[^>]+>', '', t).strip() for t in titles if t.strip()]
        print(f"  Headings: {clean_titles[:3]}")

print("\n=== 4. PLANETARY COMPUTER STAC SENTINEL-2 NDVI / CLOUD COVER ===")
pc_search_url = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
pc_query = {
    "collections": ["sentinel-2-l2a"],
    "bbox": [79.5, 5.8, 82.0, 9.9],
    "datetime": "2024-05-01T00:00:00Z/2024-11-01T00:00:00Z",
    "query": {
        "eo:cloud_cover": {"lt": 30}
    },
    "limit": 5
}
pc_data = json.dumps(pc_query).encode('utf-8')
res_pc = fetch(pc_search_url, method="POST", data=pc_data, headers_dict={"Content-Type": "application/json"})
print(f"Planetary Computer S2 Search Status: {res_pc['status']}")
if res_pc['status'] == 200:
    try:
        pc_json = json.loads(res_pc['body'].decode('utf-8'))
        features = pc_json.get('features', [])
        print(f"Returned features (cloud < 30%): {len(features)}")
        for f in features[:3]:
            props = f.get('properties', {})
            print(f"  ID: {f.get('id')}")
            print(f"    Datetime: {props.get('datetime')}")
            print(f"    Cloud Cover: {props.get('eo:cloud_cover')}%")
            print(f"    Platform: {props.get('platform')}")
            print(f"    Assets: {list(f.get('assets', {}).keys())[:8]}")
    except Exception as e:
        print("PC S2 JSON error:", e)
