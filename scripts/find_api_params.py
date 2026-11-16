import urllib.request
import ssl
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
headers = {'User-Agent': 'Mozilla/5.0'}

base_url = "https://gendata.pucsl.gov.lk"
req = urllib.request.Request(base_url, headers=headers)
html = urllib.request.urlopen(req, context=ctx).read().decode('utf-8')

chunks = re.findall(r'src=[\'"]([^\'"]+\.js)[\'"]', html)

for c in chunks:
    c_url = base_url + c if c.startswith('/') else c
    try:
        content = urllib.request.urlopen(urllib.request.Request(c_url, headers=headers), context=ctx).read().decode('utf-8', errors='ignore')
        for route in ['actual-system-dispatch', 'daily-generation-statistics', 'reservoir/storage-rainfall']:
            if route in content:
                print(f"\nFound '{route}' in chunk {c}:")
                # find around 200 chars around the match
                idx = 0
                while True:
                    idx = content.find(route, idx)
                    if idx == -1: break
                    snippet = content[max(0, idx-150): min(len(content), idx+200)]
                    print("  Snippet:", snippet.replace('\n', ' '))
                    idx += len(route)
    except Exception as e:
        pass
