import urllib.request
import ssl
import json

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {'User-Agent': 'Mozilla/5.0'}

test_urls = [
    "https://www.parliament.lk/uploads/documents/paperspresented/performance-report-department-of-wildlife-conservation-2024.pdf",
    "https://www.parliament.lk/uploads/documents/paperspresented/performance-report-department-of-wildlife-conservation-2023.pdf",
    "https://www.parliament.lk/uploads/documents/paperspresented/performance-report-department-of-wildlife-conservation-2022.pdf",
    "https://www.parliament.lk/uploads/documents/paperspresented/performance-report-department-of-wildlife-conservation-2021.pdf"
]

for u in test_urls:
    print(f"Testing: {u}")
    try:
        req = urllib.request.Request(u, headers=headers)
        with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
            status = r.status
            ct = r.headers.get('Content-Type')
            cl = r.headers.get('Content-Length')
            body = r.read(1024 * 1024 * 2) # Read up to 2MB
            print(f"  -> Status: {status}, Content-Type: {ct}, Header Len: {cl}, Bytes Read: {len(body)}")
    except Exception as e:
        print(f"  -> Error: {e}")
