import urllib.request
import re

url = "https://data.chc.ucsb.edu/products/"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=15) as resp:
    html = resp.read().decode('utf-8', errors='ignore')

# Extract all directory links
dirs = re.findall(r'<a href="([^"]+/)">', html)
print("Directories in /products/:", dirs)

for d in dirs:
    if 'chirp' in d.lower():
        sub_url = url + d
        print(f"\nChecking: {sub_url}")
        try:
            req_sub = urllib.request.Request(sub_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req_sub, timeout=10) as r_sub:
                sub_html = r_sub.read().decode('utf-8', errors='ignore')
                sub_dirs = re.findall(r'<a href="([^"]+/)">', sub_html)
                print(f"  Subdirectories in {d}:", sub_dirs[:10])
                for sd in sub_dirs:
                    if any(k in sd.lower() for k in ['daily', 'pentad', 'monthly', 'global', 'v2.0', '2.0']):
                        ssd_url = sub_url + sd
                        print(f"    Checking: {ssd_url}")
                        req_ssd = urllib.request.Request(ssd_url, headers={"User-Agent": "Mozilla/5.0"})
                        with urllib.request.urlopen(req_ssd, timeout=10) as r_ssd:
                            ssd_html = r_ssd.read().decode('utf-8', errors='ignore')
                            sample_files = re.findall(r'<a href="([^"]+\.(?:tif|nc|gz|tar))">', ssd_html)
                            print(f"      Sample files in {sd} ({len(sample_files)} found):", sample_files[:5])
        except Exception as e:
            print(f"  Error checking {d}: {e}")
