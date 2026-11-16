import urllib.request
import ssl
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

url = "https://www.pucsl.gov.lk/information-seeker/generation-information/"
req = urllib.request.Request(url, headers=headers)

try:
    with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
        html = r.read().decode('utf-8', errors='ignore')
        # Find all PDF links
        pdf_links = re.findall(r'href=[\'"]([^\'"]+\.pdf[^\'"]*)[\'"]', html, re.IGNORECASE)
        print(f"Total PDF links on PUCSL Generation Information page: {len(pdf_links)}")
        
        # Sort or display top 20 links
        print("\nFirst 20 PDF links found:")
        for pl in pdf_links[:20]:
            print(" ", pl)
            
        # Also find any other links (like excel, csv, or subpages)
        other_links = re.findall(r'href=[\'"]([^\'"]+(?:\.xlsx?|\.csv))[\'"]', html, re.IGNORECASE)
        print(f"\nSpreadsheet links found: {len(other_links)}")
        for ol in other_links[:10]:
            print(" ", ol)
except Exception as e:
    print(f"Error fetching PUCSL page: {e}")
