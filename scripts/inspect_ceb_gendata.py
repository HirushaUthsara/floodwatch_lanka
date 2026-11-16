import urllib.request
import ssl
import re
from bs4 import BeautifulSoup

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
headers = {'User-Agent': 'Mozilla/5.0'}

# 1. Inspect ceb.lk for generation links
print("--- Checking ceb.lk internal links ---", flush=True)
req = urllib.request.Request("https://ceb.lk", headers=headers)
try:
    with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
        html = r.read().decode('utf-8', errors='ignore')
        # find all links matching generation, dispatch, system control, etc.
        links = re.findall(r'href=[\'"]([^\'"]+)[\'"]', html)
        gen_links = [l for l in set(links) if any(k in l.lower() for k in ['gen', 'dispatch', 'report', 'system', 'daily', 'power', 'stat'])]
        print(f"Total matching links on ceb.lk: {len(gen_links)}", flush=True)
        for gl in sorted(gen_links):
            print("  ", gl, flush=True)
except Exception as e:
    print(f"ceb.lk error: {e}", flush=True)

# 2. Inspect gendata.pucsl.gov.lk scripts and endpoints
print("\n--- Checking gendata.pucsl.gov.lk ---", flush=True)
req2 = urllib.request.Request("https://gendata.pucsl.gov.lk/", headers=headers)
try:
    with urllib.request.urlopen(req2, timeout=15, context=ctx) as r:
        html2 = r.read().decode('utf-8', errors='ignore')
        print(f"gendata length: {len(html2)}", flush=True)
        # Check scripts, API calls, fetch/ajax endpoints
        scripts = re.findall(r'<script[^>]*src=[\'"]([^\'"]+)[\'"]', html2)
        print("Scripts:", scripts[:5], flush=True)
        api_endpoints = re.findall(r'[\'"](/api/[^\'"]+|\bhttps?://[^\'"]+api[^\'"]*)[\'"]', html2)
        print("API endpoints found in HTML:", api_endpoints, flush=True)
        # Search for date pickers or table data
        print("Sample snippet from gendata:", html2[:1000].replace('\n', ' '), flush=True)
except Exception as e:
    print(f"gendata error: {e}", flush=True)
