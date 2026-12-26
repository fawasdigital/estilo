"""Builds the home, product list and product pages into web/public. Run: python3 scripts/build-pages.py"""
import math, json, pathlib, urllib.parse
from html import escape as e

WEB = pathlib.Path(__file__).resolve().parent.parent
PRODUCTS = json.loads((WEB / "scripts/products.json").read_text())
PHONE, PHONE2 = "919400213500", "919400674005"
COLOURS = json.loads((WEB / "scripts/colours.json").read_text())
# Background and text colour of each product tile
TILES = {"mars-polo": ("#0A3BB5", "#fff"), "mars-contrast": ("#C81A12", "#fff"), "full-sleeve": ("#A9B0BA", "#0B1230"), "saleena": ("#F5C400", "#0B1230")}

def wa(msg="Hi Estilo, I would like a quote for custom polo / t-shirts."):
    return f"https://wa.me/{PHONE}?text=" + urllib.parse.quote(msg)

def quote(label="Get a quote", cls="btn line", msg=None):
    return f'<a class="{cls}" target="_blank" rel="noopener" href="{wa(msg) if msg else wa()}">{label}</a>'

DESIGN = '<button type="button" class="btn" data-design>Design your T-shirt</button>'

def page(path, title, desc, body, scripts="", cls="", full=False):
    out = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="icon" href="/favicon.ico"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,400..700&family=Anton&display=swap"><link rel="stylesheet" href="/estilo.css"><script src="/estilo-designer.js" defer></script><script src="/estilo-ui.js" defer></script></head><body class="{cls}">
<header><div class="wrap"><a class="logo" href="/">Estilo</a>
<nav class="nav"><a href="/">Home</a><a href="/about">About</a><a class="keep" href="/products">Products</a><a href="/contact">Contact</a></nav>
{quote("Get a quote", "btn sm")}<button class="burger" type="button" aria-label="Menu" aria-expanded="false"><i></i><i></i></button></div></header>
<main class="{"" if full else "wrap"}">{body}</main>
<footer><div class="wrap foot">
<div><strong>Estilo Apparels</strong>Makkaraparamba, Malappuram.<br>Custom printed apparel, made in India.</div>
<div><strong>Contact</strong><a href="tel:+{PHONE}">+91 94002 13500</a><a href="tel:+{PHONE2}">+91 94006 74005</a><a href="{wa()}" target="_blank" rel="noopener">WhatsApp</a></div>
<div><strong>Explore</strong><a href="/products">Products</a><a href="/about">About</a><a href="/track">Track order</a><a href="{INSTA_PROFILE}" target="_blank" rel="noopener">Instagram</a></div>
<div><strong>Policies</strong><a href="/privacy-policy">Privacy</a><a href="/refund-policy">Cancellation &amp; refund</a><a href="/terms">Terms</a><a href="/shipping-policy">Shipping</a></div>
</div></footer>
<div class="dock">{DESIGN}{quote("WhatsApp quote")}</div>{scripts}</body></html>
"""
    f = WEB / "public" / path
    f.write_text(out)

# Colour each product page opens on
START = {"mars-polo": "royal-blue", "mars-contrast": "navy-blue", "full-sleeve": "dark-grey", "saleena": "black"}

def cards(skip=None):
    out = ""
    for p in PRODUCTS:
        if p["slug"] == skip: continue
        bg, ink = TILES[p["img"]]
        out += (f'<a class="tile" style="--field:{bg};--on:{ink}" href="/products/{p["slug"]}"><div><h3>{e(p["name"])}</h3><p>{e(p["spec"])}</p></div>'
                f'<img src="/estilo/cut/{p["img"]}.webp" alt="{e(p["name"])}, {e(p["spec"])}" loading="lazy"></a>')
    return f'<div class="tiles{" three" if skip else ""}">{out}</div>'

def dots(default="Royal Blue"):
    return "".join(f'<button type="button" data-color="{c["hex"]}" data-name="{c["name"]}" data-slug="{c["slug"]}" style="background:{c["hex"]}" title="{c["name"]}" aria-label="{c["name"]}"{" class=is-selected" if c["name"] == default else ""}></button>' for c in COLOURS)

CTA = f'<section class="cta"><h2>Ready to brand your team?</h2><div><p>Send us your logo and quantity. Minimum 5 pieces.</p><div class="row">{DESIGN}{quote()}</div></div></section>'

# Paste three Instagram reel/post links here, e.g. "https://www.instagram.com/reel/ABC123/"
INSTAGRAM = ["https://www.instagram.com/reel/DdLnHZmTvwR/", "https://www.instagram.com/reel/DfCa7B7imud/", "https://www.instagram.com/reel/De369EMzf6b/"]
INSTA_PROFILE = "https://www.instagram.com/estilo.apparels/"

def reel(url):
    if url:
        src = url.split("?")[0].rstrip("/") + "/embed"
        return f'<div class="reel"><iframe src="{e(src)}" title="Estilo video on Instagram" loading="lazy" allow="encrypted-media; picture-in-picture" allowfullscreen></iframe></div>'
    return f'<a class="reel empty" href="{INSTA_PROFILE}" target="_blank" rel="noopener"><span>▶</span>Watch on Instagram</a>'

REELS = f'<section class="wrap block"><div class="head"><h2>On Instagram</h2><a href="{INSTA_PROFILE}" target="_blank" rel="noopener">@estilo.apparels</a></div><div class="reels">{"".join(map(reel, INSTAGRAM))}</div></section>'

FAQ = [("What is the minimum order?", "5 pieces."),
       ("How soon do you dispatch?", "In 48–72 hours. We deliver across India."),
       ("How is my logo printed?", "With DTF printing, in unlimited colours, on the front or back."),
       ("How do I pay?", "Pay 50% in advance to start your order. When production is complete, pay the other 50%. We deliver only after the full payment is received."),
       ("Which sizes are available?", "Each product page has its own size chart in inches."),
       ("Will the colour match exactly?", "Shade can vary by 5% to 20% from what you see on screen.")]
faq = "".join(f"<details><summary>{q}</summary><p>{x}</p></details>" for q, x in FAQ)
SHORT = {"mars-polo": "Mars Polo", "mars-contrast": "Mars Polo, contrast collar", "full-sleeve": "Full Sleeve Pocket Polo", "saleena": "Saleena Round Neck"}
picks = "".join(f'<option value="{e(p["name"])} – {e(p["spec"])}">{SHORT[p["img"]]}</option>' for p in PRODUCTS)
spectrum = "".join(f'<a href="/products/estilo-mars-polo?colour={c["slug"]}" style="--field:{c["field"]};--on:{c["ink"]}"><span>{c["name"]}</span><img src="/estilo/cut/mars-polo-{c["slug"]}.webp" alt="Mars Polo in {c["name"]}" loading="lazy"></a>' for c in COLOURS)

# Shirts lined up in the home page hero, left to right. Photos are made by build-images.py.
# (photo, product image key, colour, view, print ink, print centre x, y, print width, largest letter size) on a 640 x 640 canvas
LINEUP = [("front-mars-contrast", "mars-contrast", "black", "front", "#fff", 413, 188, 112, 36),
          ("front-saleena", "saleena", "yellow", "front", "#0B1230", 322, 218, 218, 84),
          ("back-white", "mars-polo", "white", "back", "#0A3BB5", 320, 246, 224, 96),
          ("front-mars-polo", "mars-polo", "red", "front", "#fff", 398, 208, 112, 36),
          ("front-full-sleeve", "full-sleeve", "dark-grey", "front", "#fff", 417, 256, 86, 30)]

def mate(photo, img, slug, view, ink, x, y, w, big):
    p = next(p for p in PRODUCTS if p["img"] == img)
    size = min(big, w / 2.2)
    return (f'<a class="mate" style="--ink-print:{ink}" href="/products/{p["slug"]}?colour={slug}" aria-label="{e(SHORT[img])}, {view} view"><img src="/hero/{photo}.webp" alt="" width="640" height="640">'
            f'<svg viewBox="0 0 640 640" data-x="{x}" data-y="{y}" data-w="{w}" data-max="{big}" aria-hidden="true"><text x="{x}" y="{y - size * .06:.0f}" font-size="{size:.0f}">Your</text><text x="{x}" y="{y + size:.0f}" font-size="{size:.0f}">team</text></svg></a>')

lineup = "".join(mate(*m) for m in LINEUP)

# Home page hero: (product image key, short label, spec, print centre x, y on a 640 canvas). Photos are made by build-images.py.
SHOW = [("mars-contrast", "Contrast Polo", "Different cuff and collar", 413, 186), ("mars-polo", "Mars Polo", "200 GSM semi polyester", 398, 206),
        ("full-sleeve", "Full Sleeve", "With chest pocket", 417, 256), ("saleena", "Round Neck", "160 GSM, lightweight", 400, 158)]
def place(n):
    """Where card n of 8 stands on the ring before any script runs (estilo-ui.js uses the same sums)."""
    t = math.radians(n * 45 - 22.5)
    c = math.cos(t)
    return f"--x:{math.sin(t) - .045 * math.sin(4 * t):.3f};--s:{.52 + .52 * c:.3f};--y:{1 - c:.3f};--o:{min(1, max(0, (c + .1) / .3)):.2f};z-index:{round(c * 10) + 10}"
def card(n):
    k, name, _, x, y = SHOW[n % 4]
    ink = "#0B1230" if k == "saleena" else "#fff"
    slug = next(p["slug"] for p in PRODUCTS if p["img"] == k)
    away = "" if n in (0, 1, 2, 7) else ' tabindex="-1" aria-hidden="true"'
    return (f'<a class="card {k}" href="/products/{slug}" style="{place(n)}"{away}><b>{name}</b><img src="/hero/front-{k}.webp" alt="" width="960" height="960" draggable="false">'
            f'<svg viewBox="0 0 640 640" aria-hidden="true"><text x="{x}" y="{y}" fill="{ink}">YOUR<tspan x="{x}" dy="25">LOGO</tspan></text></svg></a>')
cards_ring = "".join(card(n) for n in range(8))  # each shirt twice, so the ring is always full
ARROW = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M4 12h16m-6-6 6 6-6 6"/></svg>'
WA_ICON = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2c-1.5 0-3-.4-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.200Zm4.500-6.100c-.2-.1-1.500-.7-1.700-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.700 6.700 0 0 1-3.300-2.900c-.3-.4.2-.4.700-1.300.1-.2 0-.3 0-.4l-.8-1.900c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.300c-.2.300-.9.900-.9 2.200s1 2.500 1.100 2.700c.1.200 1.900 2.900 4.600 4.100 1.700.7 2.400.8 3.200.700.500-.1 1.500-.6 1.700-1.200.2-.6.2-1.100.1-1.200l-.5-.3Z"/></svg>'
DOWN_ICON = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M12 4v11m-4.500-4.500L12 15l4.500-4.500M5 20h14"/></svg>'

home = f"""
<section class="hero"><h1>Your logo, on a shirt worth wearing.</h1>
<div class="ring" role="group" aria-label="Our shirts">{cards_ring}</div>
<div class="turn"><button type="button" class="prev" aria-label="Previous shirt">{ARROW}</button><button type="button" class="next" aria-label="Next shirt">{ARROW}</button></div>
<div class="hero-cta"><a class="btn" href="#quote">Request a Bulk Quote <span aria-hidden="true">→</span></a>{quote(WA_ICON + "WhatsApp Us")}<a class="btn line" href="/estilo-catalogue.pdf" download="Estilo-catalogue.pdf">{DOWN_ICON}Download Catalogue</a></div></section>
<section class="wrap statement"><dl><div><dt>Minimum order</dt><dd>5 pieces</dd></div><div><dt>Dispatch</dt><dd>48–72 hrs</dd></div><div><dt>Payment</dt><dd>50% advance</dd></div><div><dt>Delivery</dt><dd>Pan India</dd></div></dl>
<p>Estilo makes custom polos and T-shirts for companies, events and teams. In over 5 years we have delivered more than 3 lakh pieces to 2,000+ customers across India.</p></section>
<section class="wrap"><div class="head"><h2>Four styles to print on</h2><a href="/products">All products</a></div>{cards()}</section>
<section class="tryon"><div class="tryon-top"><h2>Put your team name on it</h2>
<form id="team"><label for="team-name">Type your team or company name</label>
<div class="team-row"><input id="team-name" name="team" maxlength="24" placeholder="Your team" autocomplete="organization" enterkeyhint="done"><button class="btn" type="submit" data-phone="{PHONE}">Get a price</button></div>
<p>On polos and T-shirts, front or back. Have a logo? <button type="button" data-design>Add your logo</button></p></form></div>
<div class="lineup">{lineup}</div></section>
<section class="wrap ask" id="quote"><form id="builder" class="order"><h2>Bulk quote</h2>
<label class="pick">Product<select name="product">{picks}</select></label>
<fieldset><legend>Print side</legend><div class="sides"><label><input type="radio" name="side" value="Front" checked><span>Front</span></label><label><input type="radio" name="side" value="Back"><span>Back</span></label><label><input type="radio" name="side" value="Front and back"><span>Both</span></label></div></fieldset>
<fieldset><legend>Quantity</legend><div class="count"><button type="button" data-step="-1" aria-label="1 fewer">−</button><input name="quantity" type="number" min="5" value="25" inputmode="numeric" aria-label="Quantity" required><button type="button" data-step="1" aria-label="1 more">+</button></div></fieldset>
<button class="btn" type="submit" data-phone="{PHONE}">Send on WhatsApp</button></form></section>
<section class="block"><div class="wrap head"><h2>Twelve colours, ready for your logo</h2><a href="/products/estilo-mars-polo">See the Mars Polo</a></div><div class="spectrum">{spectrum}</div></section>
<section class="wrap block print"><div class="print-stage"><figure><div><img src="/hero/polo-front.webp" alt="" loading="lazy"><img src="/hero/polo-collar-front.webp" alt="" loading="lazy"><i class="chest">Your logo</i></div><figcaption>Front</figcaption></figure><figure><div><img src="/hero/polo-back.webp" alt="" loading="lazy"><img src="/hero/polo-collar-back.webp" alt="" loading="lazy"><i class="back">Your logo</i></div><figcaption>Back</figcaption></figure></div>
<div><h2>See it before you order it</h2><ol><li><h3>Design</h3><p>Pick a colour and upload your logo on the front or back.</p></li><li><h3>Confirm</h3><p>Send it on WhatsApp with your sizes and quantity. We reply with a quote, and a 50% advance starts your order.</p></li><li><h3>Receive</h3><p>When production is complete, pay the other 50% and we deliver, anywhere in India.</p></li></ol>{DESIGN}</div></section>
{REELS}
<section class="wrap block faq"><h2>Before you order</h2><div>{faq}</div></section>"""
page("index.html", "Estilo – Custom polos and T-shirts for teams", "Custom printed polos and T-shirts for companies, events and teams.", home, cls="home", full=True)

# Products page: the plain front of each shirt, and the colour that photo is in (see build-images.py)
SHOWN = {"mars-polo": "red", "mars-contrast": "black", "full-sleeve": "dark-grey", "saleena": "yellow"}

def item(p):
    k = p["img"]
    return (f'<a class="item" href="/products/{p["slug"]}?colour={SHOWN[k]}"><span class="shot"><img src="/hero/front-{k}.webp" alt="" width="960" height="960"></span>'
            f'<h2>{e(p["name"])}</h2><p>{e(p["spec"])}</p></a>')

page("products/index.html", "Products | Estilo", "Estilo polos and round neck T-shirts.",
     f'<section class="intro"><h1>Products</h1></section><div class="shop">{"".join(map(item, PRODUCTS))}</div>', cls="catalog")

for p in PRODUCTS:
    cut = next((i for i, b in enumerate(p["bullets"]) if b.startswith("Suitable for all")), len(p["bullets"]))
    rows = "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in p["sizes"])
    start = next(c for c in COLOURS if c["slug"] == START[p["img"]])
    body = f"""
<div class="pdp" data-stage><div class="stage" data-shirt="{p["img"]}" data-name="{e(p["name"])}"><img src="/estilo/cut/{p["img"]}-{start["slug"]}.webp" alt="{e(p["name"])} in {start["name"]}" fetchpriority="high"></div>
<div class="info"><div class="crumbs"><a href="/products">Products</a> / {e(p["name"])}</div><h1>{e(p["name"])}</h1><p class="spec">{e(p["spec"])}</p><p class="lead">{e(p["desc"])}</p>
<p class="colour">Colour: <b data-label aria-live="polite">{start["name"]}</b></p><div class="estilo-dots">{dots(start["name"])}</div>
<div class="row">{DESIGN}{quote("Request a quote", msg=f"Hi Estilo, I would like a quote for {p['name']}.")}</div>
<ul>{"".join(f"<li>{e(b)}</li>" for b in p["bullets"][:cut])}<li>DTF printing for your logo, in unlimited colours</li></ul>
<p class="note">The logo on the photo is a sample print. Shade can vary by 5% to 20%. Questions? <a class="link" href="tel:+{PHONE}">Call Estilo</a></p></div></div>
<div class="wrap"><section class="block sizes"><div><h2>Size chart</h2><p class="note">Measurements in inches.</p></div>
<div class="scroll"><table><thead><tr><th>Size</th><th>Full chest</th><th>Half chest</th><th>Height</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section class="block"><div class="head"><h2>Other styles</h2><a href="/products">All products</a></div>{cards(skip=p["slug"])}</section></div>"""
    page(f'products/{p["slug"]}/index.html', f'{p["name"]} | {p["spec"]} | Estilo', p["desc"], body, cls="product", full=True)

# ---- Remaining pages ----
SUPABASE_URL = "https://zphbyomezpwsczpcofjb.supabase.co"
SUPABASE_KEY = "sb_publishable_EjydrElykSSL-AyUuziwsw_oZ6Vo5IN"  # publishable key, safe in the browser
CALL = f'<a class="btn line" href="tel:+{PHONE}">Call Estilo</a>'

def intro(eyebrow, title, lead=""):
    return f'<section class="intro"><h1>{title}</h1>' + (f'<p class="lead">{lead}</p>' if lead else "") + "</section>"

# Under Our Story: Estilo's own factory photo once that file exists, until then a generated stitching picture.
OWN = "about_us/estilo-stitching.jpg"
PHOTO, ALT = (OWN, "Stitching at Estilo Apparels") if (WEB / "public" / OWN).exists() else ("about_us/tshirt-stitching.webp", "Sewing machine stitching a royal blue T-shirt")
STITCHING = f'<img src="/{PHOTO}" alt="{ALT}" width="1616" height="1080">'

about = intro("About", "Your Trusted Custom Apparel Partner in South India", "Over 5 years of experience. 2,000+ customers served. 3 Lakh+ products delivered. ESTILO brings quality custom apparel, reliable manufacturing, and competitive pricing to businesses across India.") + f"""
<div class="facts"><div><b>2,000+</b><strong>Customers Served</strong><br>Businesses, brands &amp; organizations</div><div><b>3 Lakh+</b><strong>Products Delivered</strong><br>Quality apparel across India</div><div><b>5+</b><strong>Years of Experience</strong><br>Expertise in custom apparel</div><div><b>Pan India</b><strong>Delivery Available</strong><br>Serving businesses across India</div></div>
<section class="block story"><div><h2>Our Story</h2>{STITCHING}</div>
<p>ESTILO was built with a passion for quality clothing and custom apparel. With over 5 years of industry experience, we have helped more than 2,000 customers bring their clothing ideas to life through reliable products and professional service.</p>
<p>With our manufacturing network in Tiruppur, Tamil Nadu — one of India's leading textile and garment manufacturing hubs — we focus on delivering quality apparel at competitive prices.</p>
<p>From custom T-shirts and corporate uniforms to promotional clothing and bulk apparel orders, we serve startups, businesses, organizations, and established brands with solutions tailored to their needs.</p>
<p>With over 3 Lakh products delivered, our focus remains on quality, customer satisfaction, and dependable delivery. Whether you need a small custom order or large-scale bulk production, we are ready to support your requirements.</p>
<p>Based in Makkaraparamba, Malappuram, Kerala, ESTILO serves customers across India with special pricing and offers for bulk purchases.</p>
<p><strong>ESTILO — Quality Apparel. Reliable Service. Better Value.</strong></p></section>{CTA}"""
page("about/index.html", "About | Estilo", "Estilo Apparels, Makkaraparamba, Malappuram. Custom printed polos and T-shirts.", about)

options = "".join(f'<option>{e(p["name"])} – {e(p["spec"])}</option>' for p in PRODUCTS) + "<option>Other</option>"
contact = intro("Contact", "Request a quote.", "Tell us what you need. Send your logo or design reference to us on WhatsApp.") + f"""
<div class="split"><form id="quote" class="form">
<label>Your name<input name="name" autocomplete="name" required maxlength="200"></label>
<label>Email<input name="email" type="email" autocomplete="email" required maxlength="320"></label>
<label>Phone<input name="phone" type="tel" autocomplete="tel" required minlength="5" maxlength="40"></label>
<label>Product<select name="product" required>{options}</select></label>
<label>Quantity<input name="quantity" type="number" min="5" placeholder="Minimum 5" required></label>
<label class="wide">Message (optional)<textarea name="message" rows="4" maxlength="4000"></textarea></label>
<div class="wide"><button class="btn" type="submit">Send request</button><p id="status" class="note" role="status"></p></div>
</form>
<aside><h3>Talk to us</h3><p class="note">+91 94002 13500<br>+91 94006 74005</p><div class="row">{quote("WhatsApp")}{CALL}</div></aside></div>"""
CONTACT_JS = """<script>
(function(){var f=document.getElementById("quote"),s=document.getElementById("status"),b=f.querySelector("button");
var wanted=new URLSearchParams(location.search).get("product");
if(wanted)[].forEach.call(f.product.options,function(o){if(o.text.indexOf(wanted)===0&&!f.dataset.set){o.selected=true;f.dataset.set=1}});
f.addEventListener("submit",function(ev){ev.preventDefault();b.disabled=true;s.textContent="Sending…";
fetch("%s/rest/v1/quotes",{method:"POST",headers:{apikey:"%s","Content-Type":"application/json",Prefer:"return=minimal"},body:JSON.stringify(Object.fromEntries(new FormData(f)))})
.then(function(r){if(!r.ok)throw 0;f.reset();s.textContent="Request sent. We will contact you on this number."})
.catch(function(){s.textContent="Could not send. Please message us on WhatsApp or call."})
.finally(function(){b.disabled=false})})})();
</script>""" % (SUPABASE_URL, SUPABASE_KEY)
page("contact/index.html", "Contact | Estilo", "Request a quote for custom printed polos and T-shirts.", contact, CONTACT_JS)

track = intro("Track order", "Track your shipment.", "Enter the tracking number we sent you.") + f"""
<form id="track" class="trackbar"><input name="code" required minlength="3" maxlength="100" autocomplete="off" aria-label="Tracking number" placeholder="Tracking number"><button class="btn" type="submit">Track</button></form>
<p id="msg" class="note" role="status"></p>
<div id="result" class="result" hidden><div class="who"><div><span>Name</span><strong id="who"></strong></div><div><span>Consignment no.</span><strong id="num"></strong></div></div>
<table><thead><tr><th>Date</th><th>Time</th><th>Transit status</th></tr></thead><tbody id="events"></tbody></table></div>
"""
TRACK_JS = """<script>
(function(){var f=document.getElementById("track"),m=document.getElementById("msg"),list=document.getElementById("events"),box=document.getElementById("result"),who=document.getElementById("who"),num=document.getElementById("num"),b=f.querySelector("button");
function clean(t){return String(t||"").replace(new RegExp("gokul"+"am|sp"+"eed\\\\W*(and|n)?\\\\W*sa"+"fe","gi"),"").replace(/\\s+/g," ").trim()}
function get(path,code){return fetch(path+"?consignmentno="+encodeURIComponent(code),{credentials:"omit"}).then(function(r){if(!r.ok)throw 0;return r.json()})}
function run(code){list.textContent="";box.hidden=true;m.textContent="Checking…";b.disabled=true;
Promise.all([get("/api/track",code),get("/api/consignee",code).catch(function(){return null})])
.then(function(res){var rows=res[0]&&res[0].data||[];if(!rows.length){m.textContent="No shipment found for this number. Please check it and try again.";return}
var c=res[1]&&res[1].data&&res[1].data[0];who.textContent=clean(String(c&&c.consignee||"").split("!")[0])||"—";num.textContent=code;
rows.forEach(function(r){var p=String(r.processdate||"").split(/[ T]/),tr=document.createElement("tr");
var place=r.transit==="M"?" to "+clean(r.dest):r.transit==="I"?" at "+clean(r.dest):"";
[(p[0]||"").split("-").reverse().join("/"),(p[1]||"").slice(0,5),clean(r.status)+place].forEach(function(t){var td=document.createElement("td");td.textContent=t;tr.appendChild(td)});
list.appendChild(tr)});
m.textContent="";box.hidden=false})
.catch(function(){m.textContent="Tracking is not available right now. Please try again, or contact us."})
.finally(function(){b.disabled=false})}
f.addEventListener("submit",function(e){e.preventDefault();var c=f.elements.namedItem("code").value.trim();if(c.length>=3)run(c)})})();
</script>"""
page("track/index.html", "Track order | Estilo", "Track your Estilo shipment.", track, TRACK_JS)

page("cart/index.html", "Your design | Estilo", "Design your T-shirt with Estilo.",
     intro("Your design", "Start a design.", "Designs are not saved on this site. Create one, download the preview and send it to us on WhatsApp.") + f'<div class="row">{DESIGN}{quote()}</div>')

for slug, d in json.loads((WEB / "scripts/policies.json").read_text()).items():
    secs = "".join(f"<div><h3>{e(t)}</h3><p>{e(x)}</p></div>" for t, x in d["sections"])
    page(f"{slug}/index.html", f'{d["title"]} | Estilo', d["intro"],
         intro("Legal", e(d["title"]), e(d["intro"])) + f'<p class="note">{e(d["updated"])}</p><div class="legal">{secs}</div><div class="row">{quote("Ask on WhatsApp")}{CALL}</div>')
