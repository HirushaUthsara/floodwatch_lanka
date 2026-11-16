import urllib.request
import re
from collections import Counter

url = "http://www.harti.gov.lk/daily-price.php"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=15) as resp:
    html = resp.read().decode('utf-8', errors='ignore')

pdf_links = re.findall(r'href=[\x27\x22]([^\x27\x22]+\.pdf)[\x27\x22]', html, re.I)
print(f"Total PDF links on daily-price.php: {len(pdf_links)}")

years = []
for l in pdf_links:
    m = re.search(r'/(20\d\d)/', l)
    if m:
        years.append(m.group(1))

c = Counter(years)
print("Distribution by year in daily-price archive:", sorted(c.items()))
print("Sample links from different years:")
for yr in sorted(c.keys())[-4:]:
    sample = [l for l in pdf_links if f"/{yr}/" in l][:2]
    print(f"  {yr}: {sample}")
