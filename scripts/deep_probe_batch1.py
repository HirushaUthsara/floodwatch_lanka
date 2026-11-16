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

print("=== 1. TEST ASF DAAC SEARCH FOR SENTINEL-1 IN SRI LANKA ===")
asf_url = "https://api.daac.asf.alaska.edu/services/search/param?platform=SENTINEL-1&bbox=79.5,5.8,82.0,9.9&processingLevel=GRD_HD&output=json&maxResults=5"
res_asf = fetch(asf_url)
print(f"ASF DAAC Status: {res_asf['status']}, Body length: {len(res_asf['body'])}")
if res_asf['status'] == 200:
    try:
        asf_data = json.loads(res_asf['body'].decode('utf-8'))
        print(f"ASF Results count: {len(asf_data[0]) if isinstance(asf_data, list) and len(asf_data)>0 else 'N/A'}")
        if isinstance(asf_data, list) and len(asf_data) > 0 and len(asf_data[0]) > 0:
            sample = asf_data[0][0]
            print("Sample Sentinel-1 Scene:")
            print(f"  Granule: {sample.get('granuleName')}")
            print(f"  StartTime: {sample.get('startTime')}")
            print(f"  FlightDirection: {sample.get('flightDirection')}")
            print(f"  Polarization: {sample.get('polarization')}")
            print(f"  BeamMode: {sample.get('beamModeType')}")
            print(f"  Path/Frame: {sample.get('pathNumber')} / {sample.get('frameNumber')}")
            print(f"  DownloadUrl: {sample.get('downloadUrl')}")
            print(f"  SizeMB: {sample.get('sizeMB')}")
    except Exception as e:
        print("ASF parse error:", e)

print("\n=== 2. TEST CDSE ODATA / STAC FOR SENTINEL-1 ===")
cdse_url = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products?$filter=Collection/Name%20eq%20'SENTINEL-1'%20and%20Attributes/OData.CSC.StringAttribute/any(att:att/Name%20eq%20'productType'%20and%20att/OData.CSC.StringAttribute/Value%20eq%20'GRD')&$top=3&$orderby=ContentDate/Start%20desc"
res_cdse = fetch(cdse_url)
print(f"CDSE OData Status: {res_cdse['status']}, Body length: {len(res_cdse['body'])}")
if res_cdse['status'] == 200:
    try:
        cdse_data = json.loads(res_cdse['body'].decode('utf-8'))
        print(f"CDSE Results: {len(cdse_data.get('value', []))} items")
        for item in cdse_data.get('value', []):
            print(f"  Name: {item.get('Name')} | Date: {item.get('ContentDate', {}).get('Start')} | Size: {round(item.get('ContentLength', 0)/(1024*1024), 1)} MB")
    except Exception as e:
        print("CDSE parse error:", e)

print("\n=== 3. TEST HDX CKAN API FOR SRI LANKA COD-AB ===")
hdx_url = "https://data.humdata.org/api/3/action/package_show?id=cod-ab-lka"
res_hdx = fetch(hdx_url)
print(f"HDX Status: {res_hdx['status']}")
if res_hdx['status'] == 200:
    try:
        hdx_data = json.loads(res_hdx['body'].decode('utf-8'))
        result = hdx_data.get('result', {})
        print(f"Title: {result.get('title')}")
        print(f"Metadata Modified: {result.get('metadata_modified')}")
        print(f"Dataset Date: {result.get('dataset_date')}")
        print(f"License: {result.get('license_title')}")
        print("Resources:")
        for r in result.get('resources', []):
            print(f"  - Name: {r.get('name')}")
            print(f"    Format: {r.get('format')} | Size: {r.get('size')} bytes")
            print(f"    URL: {r.get('url')}")
            print(f"    Last Modified: {r.get('last_modified')}")
    except Exception as e:
        print("HDX parse error:", e)

print("\n=== 4. TEST OVERPASS API FOR SRI LANKA WATERWAYS & BRIDGES ===")
overpass_url = "https://overpass-api.de/api/interpreter"
# Small bbox around Kelani River / Colombo: 6.9, 79.8, 7.0, 80.0
query = """[out:json][timeout:25];
(
  way["waterway"="river"](6.9,79.8,7.0,80.0);
  way["bridge"="yes"](6.9,79.8,7.0,80.0);
);
out body count;
"""
res_overpass = fetch(overpass_url, method="POST", data=urllib.parse.urlencode({"data": query}).encode('utf-8'), headers_dict={"Content-Type": "application/x-www-form-urlencoded"})
print(f"Overpass Status: {res_overpass['status']}, Body length: {len(res_overpass['body'])}")
if res_overpass['status'] == 200:
    try:
        op_data = json.loads(res_overpass['body'].decode('utf-8'))
        print("Overpass Response Elements count:", len(op_data.get('elements', [])))
        for el in op_data.get('elements', [])[:5]:
            print(f"  Type: {el.get('type')}, ID: {el.get('id')}, Tags: {el.get('tags')}")
    except Exception as e:
        print("Overpass parse error:", e)

print("\n=== 5. TEST HARTI FOOD PRICES ON HARTI.GOV.LK ===")
res_harti = fetch("http://www.harti.gov.lk/")
print(f"HARTI Root HTTP Status: {res_harti['status']}")
if res_harti['status'] == 200:
    html = res_harti['body'].decode('utf-8', errors='ignore')
    # search for food price, bulletin, market, etc.
    links = re.findall(r'href=[\'"]([^\'"]+)[\'"]', html)
    food_links = [l for l in links if any(k in l.lower() for k in ['price', 'bulletin', 'market', 'food', 'data', 'agri', 'download', 'pdf'])]
    print(f"Found {len(food_links)} relevant links on HARTI home:")
    for l in set(food_links[:15]):
        print("  -", l)

print("\n=== 6. DISCOVER CHIRPS DIRECTORY PATHS ===")
chirps_candidates = [
    "https://data.chc.ucsb.edu/products/CHIRPS-2.0/",
    "https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_daily/",
    "https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_daily/netcdf/",
    "https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_daily/tifs/",
    "https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_daily/tifs/p05/",
    "https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_pentad/",
    "https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_monthly/",
    "https://data.chc.ucsb.edu/products/"
]
for c_url in chirps_candidates:
    r = fetch(c_url, method="HEAD")
    print(f"CHIRPS [{r['status']}] {c_url}")
