import urllib.request
import ssl
import zlib
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = "https://www.pucsl.gov.lk/wp-content/uploads/2024/01/Generation-Report-30.12.2023-R.pdf"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
pdf_bytes = urllib.request.urlopen(req, context=ctx).read()

stream_pattern = re.compile(b'stream[\r\n]+(.*?)[\r\n]+endstream', re.DOTALL)
streams = stream_pattern.findall(pdf_bytes)

print(f"Total streams: {len(streams)}")
image_count = 0
text_tj_count = 0
for i, s in enumerate(streams):
    try:
        dec = zlib.decompress(s)
        if b'/Image' in dec or b'/Subtype /Image' in dec:
            image_count += 1
        # Check for TJ or Tj
        tj_matches = re.findall(rb'\[(.*?)\]\s*TJ', dec)
        if tj_matches:
            text_tj_count += len(tj_matches)
            print(f"Stream {i} has {len(tj_matches)} TJ blocks:")
            for m in tj_matches[:5]:
                print("  ", m[:100])
        # Check raw keywords
        for kw in [b'CEB', b'Lakvijaya', b'Coal', b'Hydro', b'Thermal', b'System Control', b'Generation']:
            if kw.lower() in dec.lower():
                print(f"Stream {i} contains keyword: {kw}")
    except Exception:
        pass

# Also check uncompressed PDF structure for /Subtype /Image
print(f"Raw /Subtype /Image count in PDF: {pdf_bytes.count(b'/Subtype /Image')}")
print(f"Raw /Font count in PDF: {pdf_bytes.count(b'/Font')}")
