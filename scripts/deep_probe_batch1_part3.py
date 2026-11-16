import urllib.request
import urllib.parse
import urllib.error
import json
import ssl
import re
import os

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,application/json,*/*;q=0.8"
}

def fetch(url, headers_dict=None, timeout=25, method="GET", data=None):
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

print("=== 1. TEST CHIRPS DIRECTORY STRUCTURE ===")
chirps_sub_url = "https://data.chc.ucsb.edu/products/CHIRPS/"
r_chirps = fetch(chirps_sub_url)
print(f"CHIRPS directory status: {r_chirps['status']}")
if r_chirps['status'] == 200:
    html = r_chirps['body'].decode('utf-8', errors='ignore')
    # extract table or links
    links = [l for l in re.findall(r'href=[\'"]([^\'"]+)[\'"]', html) if not l.startswith('?') and not l.startswith('/')]
    print(f"CHIRPS subfolders: {links}")
    if links:
        # Check first subfolder e.g. chirps-2.0 or similar
        first_sub = f"https://data.chc.ucsb.edu/products/CHIRPS/{links[0]}"
        r_sub = fetch(first_sub)
        print(f"First subfolder {first_sub} status: {r_sub['status']}")
        if r_sub['status'] == 200:
            sub_links = [l for l in re.findall(r'href=[\'"]([^\'"]+)[\'"]', r_sub['body'].decode('utf-8', errors='ignore')) if not l.startswith('?') and not l.startswith('/')]
            print(f"Sub-sub folders: {sub_links[:10]}")

print("\n=== 2. OVERPASS API QUERY WITH CLEAN BROWSER HEADERS ===")
# Testing overpass with simple node query in Colombo
overpass_servers = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter"
]
ql_query = "[out:json][timeout:15];way[\"waterway\"=\"river\"](6.90,79.85,6.96,79.95);out tags 5;"
for s in overpass_servers:
    print(f"Testing Overpass server: {s}")
    op_res = fetch(s, method="POST", data=urllib.parse.urlencode({"data": ql_query}).encode('utf-8'), headers_dict={
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "*/*",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    })
    print(f"  Status: {op_res['status']}, Length: {len(op_res['body'])}")
    if op_res['status'] == 200:
        try:
            d = json.loads(op_res['body'].decode('utf-8'))
            print(f"  Success! Elements found: {len(d.get('elements', []))}")
            for el in d.get('elements', [])[:2]:
                print(f"    Element ID: {el.get('id')}, Tags: {el.get('tags')}")
            break
        except Exception as e:
            print("  Parse error:", e)

print("\n=== 3. DOWNLOAD & PARSE SAMPLE HARTI DAILY FOOD PRICE BULLETIN ===")
# URL from daily-price.php:
harti_pdf_url = "http://www.harti.gov.lk/assets/pdf/food_price/daily/eng/2026/November/Vegetable%20Pricenew%20ex1(2026.11.12).pdf"
r_pdf = fetch(harti_pdf_url)
print(f"HARTI Sample Daily PDF status: {r_pdf['status']}, Size: {len(r_pdf['body'])} bytes")
if r_pdf['status'] == 200:
    # Save temporarily to inspect
    pdf_path = "C:/Users/hirushau/.gemini/antigravity/scratch/sri_lanka_civic_data/scripts/sample_harti_daily.pdf"
    with open(pdf_path, "wb") as f:
        f.write(r_pdf['body'])
    print(f"Saved sample PDF to {pdf_path}")
    # Inspect PDF header and text extraction
    try:
        # Check if pypdf or pypdf2 or pdfminer is available
        import pypdf
        reader = pypdf.PdfReader(pdf_path)
        print(f"pypdf: Number of pages: {len(reader.pages)}")
        text = reader.pages[0].extract_text()
        print(f"Extracted text length from Page 1: {len(text)} chars")
        print("Sample text snippet (first 500 chars):\n", text[:500])
    except ImportError:
        # Try basic stream scan for text strings
        text_strings = re.findall(rb'\(([^\(\)]{3,})\)', r_pdf['body'])
        print(f"Raw PDF string tokens extracted: {len(text_strings)}")
        decoded = [s.decode('latin1', errors='ignore') for s in text_strings[:20]]
        print("Sample raw text tokens:", decoded)

print("\n=== 4. INSPECT HDX ADMIN BOUNDARIES EXCEL/CSV ===")
# Download the XLSX resource metadata or small chunk
hdx_xlsx_url = "https://data.humdata.org/dataset/0bedcaf3-88cd-4591-b9d5-5d3220e26abf/resource/89f5e8ba-4385-48ad-a328-2006ab717ab3/download/lka_admin_boundaries.xlsx"
# check headers first
r_xlsx_head = fetch(hdx_xlsx_url, method="HEAD")
print(f"HDX XLSX HEAD Status: {r_xlsx_head['status']}, Content-Length: {r_xlsx_head['headers'].get('Content-Length')}, Content-Type: {r_xlsx_head['headers'].get('Content-Type')}")

print("\n=== 5. SATELLITE REVISIT & MONSOON CLOUD COVER STATS ===")
# Query Planetary Computer for Sentinel-2 cloud statistics over Western Province / Colombo (tile 44PLR)
# across wet monsoon (e.g. May-June 2024 vs Nov-Dec 2024)
pc_search_url = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
query_wet = {
    "collections": ["sentinel-2-l2a"],
    "bbox": [79.8, 6.8, 80.0, 7.0],
    "datetime": "2024-05-01T00:00:00Z/2024-06-30T00:00:00Z",
    "limit": 20
}
res_wet = fetch(pc_search_url, method="POST", data=json.dumps(query_wet).encode('utf-8'), headers_dict={"Content-Type": "application/json"})
if res_wet['status'] == 200:
    data_wet = json.loads(res_wet['body'].decode('utf-8'))
    feats = data_wet.get('features', [])
    print(f"Sentinel-2 Scenes during SW Monsoon (May-June 2024): {len(feats)}")
    cloud_covers = [f.get('properties', {}).get('eo:cloud_cover', 0) for f in feats]
    usable = [c for c in cloud_covers if c < 20]
    print(f"  All cloud covers: {[round(c, 1) for c in cloud_covers]}")
    print(f"  Usable scenes (<20% cloud): {len(usable)} of {len(cloud_covers)} ({round(len(usable)/len(cloud_covers)*100, 1) if cloud_covers else 0}%)")
