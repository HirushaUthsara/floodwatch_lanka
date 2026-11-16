import urllib.request
import ssl
import json
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {'User-Agent': 'Mozilla/5.0'}

# 1. Fetch www.dwc.gov.lk
req = urllib.request.Request("http://www.dwc.gov.lk", headers=headers)
try:
    with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
        html = r.read().decode('utf-8', errors='ignore')
        print(f"DWC Homepage Length: {len(html)}")
        links = re.findall(r'href=[\'"]([^\'"]+)[\'"]', html)
        print(f"Total links on DWC homepage: {len(links)}")
        interesting = [l for l in links if any(k in l.lower() for k in ['stat', 'pub', 'eleph', 'report', 'conflict', 'doc', 'download', 'zone', 'wildlife', 'service'])]
        print("Interesting links on DWC homepage:")
        for l in set(interesting):
            print("  ", l)
except Exception as e:
    print(f"Error fetching DWC: {e}")

# 2. Check data.gov.lk/data.json
print("\n--- Checking data.gov.lk/data.json ---")
req2 = urllib.request.Request("https://data.gov.lk/data.json", headers=headers)
try:
    with urllib.request.urlopen(req2, timeout=20, context=ctx) as r:
        data = json.loads(r.read().decode('utf-8', errors='ignore'))
        dataset = data.get('dataset', [])
        print(f"Total datasets in data.gov.lk: {len(dataset)}")
        elephant_matches = []
        for d in dataset:
            title = d.get('title', '')
            desc = d.get('description', '')
            kw = str(d.get('keyword', ''))
            pub = str(d.get('publisher', ''))
            full_text = f"{title} {desc} {kw} {pub}".lower()
            if any(term in full_text for term in ['elephant', 'wildlife', 'dwc', 'conflict', 'corridor', 'railway', 'animal']):
                elephant_matches.append({
                    'title': title,
                    'publisher': pub,
                    'modified': d.get('modified'),
                    'distribution': [dist.get('downloadURL') or dist.get('accessURL') for dist in d.get('distribution', [])]
                })
        print(f"Matches related to elephant/wildlife: {len(elephant_matches)}")
        for m in elephant_matches:
            print(json.dumps(m, indent=2))
except Exception as e:
    print(f"Error fetching data.gov.lk: {e}")
