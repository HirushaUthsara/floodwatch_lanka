import urllib.request
import ssl
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
headers = {'User-Agent': 'Mozilla/5.0'}

# Probe PUCSL tariff decision pages
urls = [
    "https://www.pucsl.gov.lk/electricity/tariff/decisions-and-orders/",
    "https://www.pucsl.gov.lk/electricity/tariff/feed-in-tariff/",
    "https://www.pucsl.gov.lk/electricity/tariff/bulk-supply-tariffs/"
]

for u in urls:
    print(f"--- Probing: {u} ---", flush=True)
    try:
        req = urllib.request.Request(u, headers=headers)
        with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
            status = r.status
            ct = r.headers.get('Content-Type')
            body = r.read().decode('utf-8', errors='ignore')
            print(f"Status: {status}, Content-Type: {ct}, Length: {len(body)}", flush=True)
            pdf_links = re.findall(r'href=[\'"]([^\'"]+\.pdf[^\'"]*)[\'"]', body, re.IGNORECASE)
            print(f"PDF links found: {len(pdf_links)}", flush=True)
            for pl in pdf_links[:4]:
                print("  ", pl, flush=True)
    except Exception as e:
        print(f"Error probing {u}: {e}", flush=True)
