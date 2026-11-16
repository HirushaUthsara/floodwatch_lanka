import zlib
import re

pdf_path = "C:/Users/hirushau/.gemini/antigravity/scratch/sri_lanka_civic_data/scripts/harti_sample.pdf"

with open(pdf_path, "rb") as f:
    content = f.read()

print("PDF total bytes:", len(content))
# Find stream ... endstream
streams = re.findall(rb'stream[\r\n]+(.*?)[\r\n]+endstream', content, re.DOTALL)
print(f"Total streams found: {len(streams)}")

all_decompressed_text = []
for idx, s in enumerate(streams):
    try:
        decomp = zlib.decompress(s)
        # Look for text between parentheses (string) or Tj / TJ operators
        tokens = re.findall(rb'\(([^\(\)]{2,})\)', decomp)
        if tokens:
            text = " ".join(t.decode('latin1', errors='ignore') for t in tokens)
            all_decompressed_text.append(text)
    except Exception:
        # maybe uncompressed or different filter
        tokens = re.findall(rb'\(([^\(\)]{2,})\)', s)
        if tokens:
            text = " ".join(t.decode('latin1', errors='ignore') for t in tokens)
            all_decompressed_text.append(text)

combined = "\n--- STREAM ---\n".join(all_decompressed_text)
print(f"Decompressed text streams: {len(all_decompressed_text)}, Total chars: {len(combined)}")
print("Sample extracted content:")
print(combined[:2500])

# Check for markets, commodities, prices
keywords = ['pettah', 'dambulla', 'meegoda', 'keppetipola', 'beans', 'cabbage', 'carrot', 'tomato', 'potato', 'wholesale', 'retail', 'rs.', 'kg']
print("\nKeyword presence check:")
for kw in keywords:
    count = len(re.findall(kw, combined, re.IGNORECASE))
    print(f"  {kw}: {count} occurrences")
