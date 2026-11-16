import urllib.request
import ssl
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
headers = {'User-Agent': 'Mozilla/5.0'}

url = "https://www.pucsl.gov.lk/information-seeker/generation-information/"
req = urllib.request.Request(url, headers=headers)

with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
    html = r.read().decode('utf-8', errors='ignore')
    pdf_links = re.findall(r'href=[\'"]([^\'"]+\.pdf[^\'"]*)[\'"]', html, re.IGNORECASE)
    xlsx_links = re.findall(r'href=[\'"]([^\'"]+\.xlsx?[^\'"]*)[\'"]', html, re.IGNORECASE)

    # Search for year occurrences
    for year in ['2026', '2025', '2024', '2023', '2022']:
        p_yr = [l for l in pdf_links if year in l]
        x_yr = [l for l in xlsx_links if year in l]
        print(f"Year {year}: {len(p_yr)} PDFs, {len(x_yr)} Excel files")
        if p_yr:
            print(f"  Sample {year} PDF: {p_yr[0]}")
        if x_yr:
            print(f"  Sample {year} Excel: {x_yr[0]}")
