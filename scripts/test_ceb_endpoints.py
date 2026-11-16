import urllib.request
import ssl
import json
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

ceb_targets = [
    "https://ceb.lk",
    "https://ceb.lk/generation-summary",
    "https://ceb.lk/index.php/generation-summary",
    "https://ceb.lk/publications-category/statistical-reports",
    "https://edlcare.edl.lk",
    "https://gendata.pucsl.gov.lk/",
    "https://www.pucsl.gov.lk/information-seeker/generation-information/"
]

print("=== Probing CEB & PUCSL Generation Data Endpoints ===", flush=True)
for url in ceb_targets:
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
            body = r.read()
            ct = r.headers.get('Content-Type')
            cl = r.headers.get('Content-Length', len(body))
            print(f"\nURL: {url}")
            print(f"  Status: {r.status}, Content-Type: {ct}, Size: {cl}")
            
            # Check for pdf links or generation links
            text = body.decode('utf-8', errors='ignore')
            pdf_links = re.findall(r'href=[\'"]([^\'"]+\.pdf[^\'"]*)[\'"]', text, re.IGNORECASE)
            print(f"  PDF links found: {len(pdf_links)}")
            if pdf_links:
                for pl in pdf_links[:5]:
                    print(f"    - {pl}")
            
            # Look for keywords
            kw = [k for k in ['dispatch', 'lakvijaya', 'coal', 'thermal', 'hydro', 'solar', 'wind', 'merit', 'reservoir'] if k in text.lower()]
            print(f"  Keywords present: {kw}")
    except Exception as e:
        print(f"\nURL: {url} -> Error: {e}")
