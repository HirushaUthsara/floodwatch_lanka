import urllib.request
import ssl
import json

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

for page in [1, 2, 3]:
    url = f"https://www.dwc.gov.lk/index.php?rest_route=/wp/v2/posts&per_page=100&page={page}"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
            posts = json.loads(r.read().decode('utf-8'))
            print(f"Page {page}: {len(posts)} posts")
            for p in posts:
                title = p.get('title', {}).get('rendered', '')
                content = p.get('content', {}).get('rendered', '')
                link = p.get('link', '')
                for term in ['elephant', 'railway', 'train', 'collision', 'fatality', 'death', 'collar', 'gps', 'corridor', 'hec', 'conflict']:
                    if term in (title + ' ' + content).lower():
                        print(f"  Match [{term}]: {title} ({link})")
    except Exception as e:
        print(f"Page {page} error: {e}")
