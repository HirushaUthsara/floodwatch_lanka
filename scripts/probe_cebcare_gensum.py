import urllib.request
import ssl
import json
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

url = "https://cebcare.ceb.lk/gensum/details"
print(f"--- Probing CEB Care Generation Summary: {url} ---", flush=True)

try:
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
        print(f"Status: {r.status}")
        print(f"Content-Type: {r.headers.get('Content-Type')}")
        body = r.read().decode('utf-8', errors='ignore')
        print(f"Body length: {len(body)}")
        
        # Look for tables, charts, json data, dates
        print("First 1500 chars of body:")
        print(body[:1500])
        
        # Check if there are API endpoints or script variables
        api_matches = re.findall(r'[\'"]([^\'"]*(?:api|get|fetch|data|daily|summary|load)[^\'"]*)[\'"]', body, re.IGNORECASE)
        print("Matching endpoints/paths in JS:", list(set(api_matches))[:10])
except Exception as e:
    print(f"Error probing {url}: {e}")
