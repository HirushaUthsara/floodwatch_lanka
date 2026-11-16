import urllib.request
import ssl
import openpyxl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = "https://data.humdata.org/dataset/0bedcaf3-88cd-4591-b9d5-5d3220e26abf/resource/89f5e8ba-4385-48ad-a328-2006ab717ab3/download/lka_admin_boundaries.xlsx"
xlsx_path = "C:/Users/hirushau/.gemini/antigravity/scratch/sri_lanka_civic_data/scripts/hdx_admin.xlsx"

print("Downloading HDX XLSX...")
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=30, context=ctx) as resp:
    data = resp.read()
    with open(xlsx_path, "wb") as f:
        f.write(data)
print(f"Downloaded {len(data)} bytes to {xlsx_path}")

wb = openpyxl.load_workbook(xlsx_path, read_only=True)
print("Sheet names in workbook:", wb.sheetnames)

for sheet_name in wb.sheetnames:
    ws = wb[sheet_name]
    rows = list(ws.iter_rows(max_row=5, values_only=True))
    if rows:
        print(f"\n--- Sheet: {sheet_name} ---")
        print("Header row:", rows[0])
        if len(rows) > 1:
            print("Sample row 1:", rows[1])
            if len(rows) > 2:
                print("Sample row 2:", rows[2])
