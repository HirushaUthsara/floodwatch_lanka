import urllib.request
import ssl
import re
import zlib

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = "http://www.harti.gov.lk/assets/pdf/food_price/weekly/eng/2026/Final%20English%20Bulletin-%20week%2042.pdf"
print(f"Downloading sample weekly bulletin: {url}")
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
try:
    with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
        print(f"Status: {resp.status}, Content-Length: {resp.headers.get('Content-Length')}")
        data = resp.read()
        print(f"Downloaded {len(data)} bytes")
        # Find text streams
        streams = re.findall(rb'stream[\r\n]+(.*?)[\r\n]+endstream', data, re.DOTALL)
        all_text = []
        for s in streams:
            try:
                dec = zlib.decompress(s)
                toks = re.findall(rb'\(([^\(\)]{2,})\)', dec)
                if toks:
                    all_text.append(" ".join(t.decode('latin1', errors='ignore') for t in toks))
            except Exception:
                toks = re.findall(rb'\(([^\(\)]{2,})\)', s)
                if toks:
                    all_text.append(" ".join(t.decode('latin1', errors='ignore') for t in toks))
        comb = "\n".join(all_text)
        print("Sample weekly text snippet:")
        print(comb[:1500])
except Exception as e:
    print("Error:", e)
