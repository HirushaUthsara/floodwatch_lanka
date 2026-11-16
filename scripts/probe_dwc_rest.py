import urllib.request
import ssl
import json

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

for endpoint in ['pages', 'posts', 'media']:
    url = f"https://www.dwc.gov.lk/index.php?rest_route=/wp/v2/{endpoint}&per_page=50"
    print(f"--- Querying WP REST: {url} ---")
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            print(f"Total returned for {endpoint}: {len(data)}")
            for item in data:
                title = item.get('title', {}).get('rendered', '')
                link = item.get('link', '')
                slug = item.get('slug', '')
                mime = item.get('mime_type', '')
                source_url = item.get('source_url', '')
                if endpoint == 'media':
                    print(f"  [MEDIA] {title} | {mime} | {source_url}")
                else:
                    print(f"  [{endpoint.upper()}] {title} (slug: {slug}) -> {link}")
    except Exception as e:
        print(f"Error querying {endpoint}: {e}")
