import urllib.request
import ssl
import zlib
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = "https://www.pucsl.gov.lk/wp-content/uploads/2024/01/Generation-Report-30.12.2023-R.pdf"
print(f"Downloading: {url}", flush=True)

req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
    status = r.status
    content_type = r.headers.get('Content-Type')
    pdf_bytes = r.read()
    print(f"Status: {status}, Content-Type: {content_type}, Size: {len(pdf_bytes)} bytes", flush=True)

# Parse streams in PDF
stream_pattern = re.compile(b'stream[\r\n]+(.*?)[\r\n]+endstream', re.DOTALL)
streams = stream_pattern.findall(pdf_bytes)
print(f"Total streams found: {len(streams)}", flush=True)

decompressed_texts = []
for s in streams:
    try:
        decompressed = zlib.decompress(s)
        # Look for text inside BT ... ET or parenthesized text (text) Tj
        matches = re.findall(rb'\((.*?)\)\s*Tj', decompressed)
        if matches:
            t = " ".join([m.decode('latin1', errors='ignore') for m in matches if m.strip()])
            if len(t) > 10:
                decompressed_texts.append(t)
    except Exception:
        pass

print(f"Extracted digital text blocks: {len(decompressed_texts)}", flush=True)
if decompressed_texts:
    print("PDF IS DIGITAL VECTOR TEXT (NOT A SCANNED IMAGE)!")
    print("\nSample extracted text:")
    for dt in decompressed_texts[:15]:
        print("  -", dt)
else:
    print("WARNING: No text streams extracted. May be scanned or using non-standard font encoding.")
