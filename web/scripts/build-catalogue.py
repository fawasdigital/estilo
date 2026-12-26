"""Makes the downloadable catalogue PDF from products.json and colours.json.
Run: python3 scripts/build-catalogue.py  (needs Google Chrome; run build-images.py first for the photos)"""
import json, pathlib, subprocess, tempfile
from html import escape as e

WEB = pathlib.Path(__file__).resolve().parent.parent
PRODUCTS = json.loads((WEB / "scripts/products.json").read_text())
COLOURS = json.loads((WEB / "scripts/colours.json").read_text())
OUT = WEB / "public/estilo-catalogue.pdf"
CHROME = next(p for p in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                          "/Applications/Google Chrome Beta.app/Contents/MacOS/Google Chrome Beta") if pathlib.Path(p).exists())
photo = lambda name: (WEB / f"public/hero/front-{name}.webp").as_uri()
TINT = {"mars-polo": "#F3E4E2", "mars-contrast": "#E9EAEE", "full-sleeve": "#E3E7EC", "saleena": "#F6EFD3"}

def sheet(n, p):
    swatches = "".join(f'<li><i style="background:{c["hex"]}"></i>{c["name"]}</li>' for c in COLOURS)
    rows = "".join("<tr>" + "".join(f"<td>{e(x)}</td>" for x in r) + "</tr>" for r in p["sizes"])
    return f'''<section><div class="shot" style="background:{TINT[p["img"]]}"><img src="{photo(p["img"])}"></div>
<div class="cols"><div><h2>{e(p["name"])}</h2><h3>{e(p["spec"])}</h3><p>{e(p["desc"])}</p><ul class="pts">{"".join(f"<li>{e(b)}</li>" for b in p["bullets"][:4])}</ul></div>
<div><table><tr><th>Size</th><th>Full chest</th><th>Half chest</th><th>Height</th></tr>{rows}</table><small>Measurements in inches</small></div></div>
<ul class="sw">{swatches}</ul><footer><b>Estilo</b><span>{n}</span></footer></section>'''

html = f'''<!doctype html><meta charset="utf-8"><title>Estilo Apparels catalogue</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,400..700&display=block">
<style>@page{{size:A4;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}body{{font:400 10.5pt/1.5 Archivo;color:#0B1230;-webkit-print-color-adjust:exact}}
section{{width:210mm;height:297mm;padding:16mm;position:relative;overflow:hidden;break-after:page}}section:last-child{{break-after:auto}}
h1,h2{{font-stretch:118%;font-weight:600;letter-spacing:-.035em;line-height:1}}h1{{font-size:50pt}}h2{{font-size:25pt}}h3{{font-size:11.5pt;font-weight:500;color:#5A6178;margin:2mm 0 4mm}}
.blue{{background:#2838B5;color:#fff}}.blue b{{font-size:20pt;font-stretch:125%;letter-spacing:-.05em}}.blue h1{{margin-top:22mm}}.blue p{{font-size:13pt;margin-top:7mm;max-width:120mm}}
.pair img{{position:absolute;width:150mm;bottom:-6mm}}.pair img:first-child{{left:-14mm}}.pair img:last-child{{right:-18mm;bottom:-22mm}}
.shot{{height:128mm;margin:-16mm -16mm 10mm;display:grid;place-items:center}}.shot img{{height:122mm}}
.cols{{display:grid;grid-template-columns:1fr 1fr;gap:12mm}}ul{{list-style:none}}.pts li{{border-top:.2mm solid #DDE0E8;padding:1.6mm 0;font-size:9.5pt}}.pts{{margin-top:4mm}}
table{{width:100%;border-collapse:collapse;font-size:9.5pt}}th,td{{text-align:left;padding:2mm 0;border-bottom:.2mm solid #DDE0E8}}th{{font-weight:600}}small{{color:#5A6178;display:block;margin-top:2mm}}
.sw{{display:grid;grid-template-columns:repeat(12,1fr);gap:1mm;position:absolute;left:16mm;right:16mm;bottom:25mm;font-size:6.6pt;text-align:center;line-height:1.2}}.sw i{{display:block;width:9mm;height:9mm;border-radius:50%;margin:0 auto 1.5mm;border:.2mm solid #c5c9d4}}
footer{{position:absolute;left:16mm;right:16mm;bottom:10mm;display:flex;justify-content:space-between;font-size:9pt}}
.how{{margin-top:16mm;max-width:150mm}}.how div{{border-top:.3mm solid rgba(255,255,255,.4);padding:5mm 0;display:grid;grid-template-columns:48mm 1fr;font-size:12pt}}.how strong{{font-weight:600}}</style>
<section class="blue"><b>Estilo</b><h1>Custom polos<br>and T-shirts</h1><p>Printed with your logo for companies, events and teams.</p><div class="pair"><img src="{photo("mars-polo")}"><img src="{photo("mars-contrast")}"></div></section>
{"".join(sheet(i + 2, p) for i, p in enumerate(PRODUCTS))}
<section class="blue"><b>Estilo</b><h1>How to order</h1><div class="how">
<div><strong>Minimum order</strong><span>5 pieces</span></div><div><strong>Printing</strong><span>DTF, in unlimited colours, on the front or back</span></div>
<div><strong>Dispatch</strong><span>48–72 hours</span></div><div><strong>Delivery</strong><span>Across India</span></div><div><strong>Payment</strong><span>50% advance to start your order.<br>50% when production is complete.<br>Delivery only after full payment.</span></div>
<div><strong>Call or WhatsApp</strong><span>+91 94002 13500<br>+91 94006 74005</span></div><div><strong>Instagram</strong><span>@estilo.apparels</span></div><div><strong>Address</strong><span>Makkaraparamba, Malappuram, Kerala</span></div></div>
<p>Shade can vary by 5% to 20% from what you see here.</p></section>'''

with tempfile.TemporaryDirectory() as tmp:
    src = pathlib.Path(tmp) / "catalogue.html"
    src.write_text(html)
    subprocess.run([CHROME, "--headless=new", f"--user-data-dir={tmp}/profile", "--no-first-run", "--no-pdf-header-footer", "--virtual-time-budget=8000",
                    f"--print-to-pdf={OUT}", src.as_uri()], check=True, capture_output=True, timeout=90)
print(OUT, OUT.stat().st_size // 1024, "KB")
