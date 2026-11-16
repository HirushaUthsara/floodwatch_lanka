import urllib.request
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = 'https://www.pucsl.gov.lk/wp-content/uploads/2026/08/Annex-2-Summary-of-Approved-Feed-in-Tariffs.pdf'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
req.get_method = lambda: 'HEAD'
try:
    with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
        print(f"Status: {r.status}")
        print(f"Content-Type: {r.headers.get('Content-Type')}")
        print(f"Content-Length: {r.headers.get('Content-Length')}")
        print(f"Last-Modified: {r.headers.get('Last-Modified')}")
except Exception as e:
    print(f"Error: {e}")
