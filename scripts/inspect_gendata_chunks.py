import urllib.request
import ssl
import re
import json

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
headers = {'User-Agent': 'Mozilla/5.0'}

# Fetch Next.js JS bundles to find API routes
base_url = "https://gendata.pucsl.gov.lk"
req = urllib.request.Request(base_url, headers=headers)

with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
    html = r.read().decode('utf-8', errors='ignore')
    
# Find all js chunks
chunks = re.findall(r'src=[\'"]([^\'"]+\.js)[\'"]', html)
print(f"Found {len(chunks)} JS chunks on gendata.pucsl.gov.lk")

api_routes = set()
for chunk in chunks:
    chunk_url = base_url + chunk if chunk.startswith('/') else chunk
    try:
        req_c = urllib.request.Request(chunk_url, headers=headers)
        with urllib.request.urlopen(req_c, timeout=10, context=ctx) as rc:
            content = rc.read().decode('utf-8', errors='ignore')
            # Look for API calls, fetch, axios, endpoints
            found = re.findall(r'/(?:api|api/v\d+|data)/[a-zA-Z0-9_\-\/]+', content)
            for f in found:
                api_routes.add(f)
            # Also look for any full URLs
            found_urls = re.findall(r'https?://[^\s"\'\`]+', content)
            for u in found_urls:
                if 'pucsl' in u or 'ceb' in u:
                    api_routes.add(u)
    except Exception as e:
        print(f"Error fetching chunk {chunk}: {e}")

print("Discovered API routes and endpoints:")
for ar in sorted(api_routes):
    print(" ", ar)
