import urllib.request
import json
import ssl
import datetime

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products?$filter=Collection/Name%20eq%20'SENTINEL-1'%20and%20Attributes/OData.CSC.StringAttribute/any(att:att/Name%20eq%20'productType'%20and%20att/OData.CSC.StringAttribute/Value%20eq%20'GRD')&$top=5&$orderby=ContentDate/Start%20desc"

req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
    data = json.loads(resp.read().decode('utf-8'))
    items = data.get('value', [])
    print(f"Retrieved {len(items)} Sentinel-1 products from CDSE:")
    for it in items:
        name = it.get('Name')
        start = it.get('ContentDate', {}).get('Start')
        pub = it.get('PublicationDate')
        size_mb = round(it.get('ContentLength', 0) / (1024*1024), 1)
        if start and pub:
            # parse iso
            t_start = datetime.datetime.fromisoformat(start.replace('Z', '+00:00'))
            t_pub = datetime.datetime.fromisoformat(pub.replace('Z', '+00:00'))
            delay_hours = round((t_pub - t_start).total_seconds() / 3600, 2)
            print(f"Product: {name}")
            print(f"  Acquisition: {start}")
            print(f"  Published:   {pub}")
            print(f"  Pipeline Latency: {delay_hours} hours | Size: {size_mb} MB")
