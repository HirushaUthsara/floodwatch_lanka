import urllib.request
import urllib.parse
import ssl
import json
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

def probe_url(url):
    print(f"--- Probing: {url} ---")
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15, context=ctx) as response:
            status = response.status
            content_type = response.headers.get('Content-Type', '')
            content_length = response.headers.get('Content-Length', 'unknown')
            body = response.read()
            actual_len = len(body)
            print(f"Status: {status}")
            print(f"Content-Type: {content_type}")
            print(f"Content-Length Header: {content_length}, Actual Bytes: {actual_len}")
            
            # Look for keywords in body
            text = body.decode('utf-8', errors='ignore')
            keywords = ['elephant', 'corridor', 'incident', 'collision', 'railway', 'statistic', 'fatality', 'death', 'casualty', 'fence', 'gis', 'shapefile', 'download', 'report']
            found_kw = [k for k in keywords if k.lower() in text.lower()]
            print(f"Keywords found: {found_kw}")
            
            # Look for pdf links or dataset links
            pdf_links = re.findall(r'href=[\'"]([^\'"]+\.pdf)[\'"]', text, re.IGNORECASE)
            print(f"PDF links count: {len(pdf_links)}")
            if pdf_links:
                print(f"Sample PDF links: {pdf_links[:5]}")
            return {
                "status": status,
                "content_type": content_type,
                "length": actual_len,
                "pdf_links": pdf_links,
                "text_snippet": text[:500].replace('\n', ' ')
            }
    except Exception as e:
        print(f"Error: {e}")
        return {"error": str(e)}

if __name__ == '__main__':
    targets = [
        "http://www.dwc.gov.lk",
        "https://www.dwc.gov.lk",
        "http://www.dwc.gov.lk/publications/",
        "http://www.dwc.gov.lk/statistics/",
        "http://www.dwc.gov.lk/human-elephant-conflict/",
        "https://data.gov.lk/api/3/action/package_search?q=elephant",
        "https://data.gov.lk/api/3/action/package_search?q=wildlife"
    ]
    results = {}
    for t in targets:
        results[t] = probe_url(t)
        print()
