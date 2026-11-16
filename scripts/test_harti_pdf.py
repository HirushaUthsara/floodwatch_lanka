import urllib.request
import urllib.parse
import ssl
import sys

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = "http://www.harti.gov.lk/assets/pdf/food_price/daily/eng/2026/November/Vegetable%20Pricenew%20ex1(2026.11.12).pdf"
print(f"Downloading HARTI PDF: {url}", flush=True)

req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
try:
    with urllib.request.urlopen(req, timeout=10, context=ctx) as resp:
        print(f"Status: {resp.status}", flush=True)
        print(f"Content-Type: {resp.headers.get('Content-Type')}", flush=True)
        print(f"Content-Length: {resp.headers.get('Content-Length')}", flush=True)
        data = resp.read()
        print(f"Downloaded bytes: {len(data)}", flush=True)
        with open("C:/Users/hirushau/.gemini/antigravity/scratch/sri_lanka_civic_data/scripts/harti_sample.pdf", "wb") as f:
            f.write(data)
        print("File saved successfully.", flush=True)
        
        # Check text
        try:
            import pypdf
            reader = pypdf.PdfReader("C:/Users/hirushau/.gemini/antigravity/scratch/sri_lanka_civic_data/scripts/harti_sample.pdf")
            print(f"pypdf: Pages count = {len(reader.pages)}", flush=True)
            for i, p in enumerate(reader.pages):
                txt = p.extract_text()
                print(f"--- Page {i+1} Text ({len(txt)} chars) ---", flush=True)
                print(txt[:600], flush=True)
        except Exception as e:
            print(f"pypdf error: {e}", flush=True)
except Exception as e:
    print(f"Error: {e}", flush=True)
