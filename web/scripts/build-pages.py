"""Builds the home, product list and product pages into web/public. Run: python3 scripts/build-pages.py"""
import json, pathlib, urllib.parse
from html import escape as e

WEB = pathlib.Path(__file__).resolve().parent.parent
PRODUCTS = json.loads((WEB / "scripts/products.json").read_text())
PHONE, PHONE2 = "919400213500", "919400674005"
COLOURS = [("Red","#E10600"),("Dark Grey","#4B5563"),("Navy Blue","#0B1F6B"),("White","#FFFFFF"),("Maroon","#7A1F2B"),("Peacock Green","#0F7A45"),("Yellow","#F5C400"),("Black","#111111"),("Ice Green","#7ED9C3"),("Royal Blue","#004CEC"),("Olive Green","#4A5220"),("Violet","#6D28D9")]

def wa(msg="Hi Estilo, I would like a quote for custom polo / t-shirts."):
    return f"https://wa.me/{PHONE}?text=" + urllib.parse.quote(msg)

def quote(label="Get a quote", cls="btn line", msg=None):
    return f'<a class="{cls}" target="_blank" rel="noopener" href="{wa(msg) if msg else wa()}">{label}</a>'

DESIGN = '<button type="button" class="btn" data-design>Design your T-shirt</button>'

def page(path, title, desc, body, scripts=""):
    out = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="icon" href="/favicon.ico"><link rel="stylesheet" href="/estilo.css"><script src="/estilo-designer.js" defer></script></head><body>
<header><div class="wrap"><a class="logo" href="/">Estilo</a>
<nav class="nav"><a class="keep" href="/products">Products</a><a href="/about">About</a><a href="/contact">Contact</a><a href="/track">Track order</a></nav>
{quote("WhatsApp", "btn sm")}</div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap foot">
<div><strong>Estilo Apparels</strong>Makkaraparamba, Malappuram.<br>Custom printed apparel, made in India.</div>
<div><strong>Contact</strong><a href="tel:+{PHONE}">+91 94002 13500</a><a href="tel:+{PHONE2}">+91 94006 74005</a><a href="{wa()}" target="_blank" rel="noopener">WhatsApp</a></div>
<div><strong>Policies</strong><a href="/privacy-policy">Privacy</a><a href="/refund-policy">Cancellation &amp; refund</a><a href="/terms">Terms</a><a href="/shipping-policy">Shipping</a></div>
</div></footer>{scripts}</body></html>
"""
    f = WEB / "public" / path
    f.write_text(out)

def cards(skip=None):
    return '<div class="grid">' + "".join(
        f'<a class="card" href="/products/{p["slug"]}"><div class="shot"><img src="/estilo/{p["img"]}.jpg" alt="{e(p["name"])}" loading="lazy"></div>'
        f'<h3>{e(p["name"])}</h3><p>{e(p["spec"])}</p></a>' for p in PRODUCTS if p["slug"] != skip) + "</div>"

CTA = f'<section class="cta"><h2>Ready to brand your team?</h2><p>Send us your logo and quantity. Minimum 5 pieces.</p><div class="row">{DESIGN}{quote()}</div></section>'

# Paste three Instagram reel/post links here, e.g. "https://www.instagram.com/reel/ABC123/"
INSTAGRAM = ["https://www.instagram.com/reel/DdLnHZmTvwR/", "https://www.instagram.com/reel/DfCa7B7imud/", "https://www.instagram.com/reel/De369EMzf6b/"]
INSTA_PROFILE = "https://www.instagram.com/estilo.apparels/"

def reel(url):
    if url:
        src = url.split("?")[0].rstrip("/") + "/embed"
        return f'<div class="reel"><iframe src="{e(src)}" title="Estilo video on Instagram" loading="lazy" allow="encrypted-media; picture-in-picture" allowfullscreen></iframe></div>'
    return f'<a class="reel empty" href="{INSTA_PROFILE}" target="_blank" rel="noopener"><span>▶</span>Watch on Instagram</a>'

REELS = f'<section class="block"><div class="head"><h2>On Instagram</h2><a href="{INSTA_PROFILE}" target="_blank" rel="noopener">@estilo.apparels</a></div><div class="reels">{"".join(map(reel, INSTAGRAM))}</div></section>'

home = f"""
<section class="hero"><div><p class="eyebrow">Custom apparel · Made in India</p><h1>Polos your team will actually wear.</h1>
<p class="lead">Printed with your logo for companies, events and teams. Choose a colour, place your logo and send it to us.</p>
<div class="row">{DESIGN}{quote()}</div></div>
<div class="shot"><img src="/estilo/mars-polo.jpg" alt="Royal blue Mars Polo with a printed chest logo"></div></section>
<div class="facts"><div><b>5 pieces</b>Minimum order</div><div><b>48–72 hrs</b>Dispatch</div><div><b>Partial COD</b>Pay the balance later</div><div><b>Pan India</b>Delivery</div></div>
<section class="block"><div class="head"><h2>Our polos &amp; tees</h2><a href="/products">View all</a></div>{cards()}</section>
<section class="block"><div class="head"><h2>How it works</h2></div><div class="steps">
<div><span>01</span><h3>Design</h3><p>Pick a colour and upload your logo on the front or back.</p></div>
<div><span>02</span><h3>Confirm</h3><p>Send it on WhatsApp with your sizes and quantity. We reply with a quote.</p></div>
<div><span>03</span><h3>Receive</h3><p>We print and dispatch, with delivery across India.</p></div></div></section>
{REELS}
{CTA}"""
page("index.html", "Estilo – Custom polos and T-shirts for teams", "Custom printed polos and T-shirts for companies, events and teams.", home)

page("products/index.html", "Products | Estilo", "Estilo polos and round neck T-shirts.",
     f'<section class="block"><p class="eyebrow">{len(PRODUCTS)} styles</p><div class="head"><h1>Products</h1></div>{cards()}</section>{CTA}')

for p in PRODUCTS:
    cut = next((i for i, b in enumerate(p["bullets"]) if b.startswith("Suitable for all")), len(p["bullets"]))
    dots = "".join(f'<button type="button" data-color="{h}" data-name="{n}" style="background:{h}" title="{n}" aria-label="{n}"></button>' for n, h in COLOURS)
    rows = "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in p["sizes"])
    body = f"""
<div class="crumbs"><a href="/">Home</a> / <a href="/products">Products</a> / {e(p["name"])}</div>
<div class="pdp"><div class="stage"><div class="shot"><img id="estilo-photo" src="/estilo/{p["img"]}.jpg" alt="{e(p["name"])}"><canvas id="estilo-mockup" role="img"></canvas></div></div>
<div><p class="eyebrow">{e(p["spec"])}</p><h1>{e(p["name"])}</h1><p class="lead">{e(p["desc"])}</p>
<p class="colour">Colour: <span id="estilo-color-label">Royal Blue</span></p><div class="estilo-dots estilo-picker" data-default="#004CEC">{dots}</div>
<ul>{"".join(f"<li>{e(b)}</li>" for b in p["bullets"][:cut])}<li>DTF printing for your logo, in unlimited colours</li></ul>
<div class="row">{DESIGN}{quote("Request a quote", msg=f"Hi Estilo, I would like a quote for {p['name']}.")}<a class="btn line" href="tel:+{PHONE}">Call Estilo</a></div>
<p class="note">The logo on the photo is a sample print. Shade can vary by 5% to 20%.</p></div></div>
<section class="block"><div class="head"><h2>Size chart</h2></div><p class="note">Measurements in inches.</p>
<table><thead><tr><th>Size</th><th>Full chest</th><th>Half chest</th><th>Height</th></tr></thead><tbody>{rows}</tbody></table></section>
<section class="block"><div class="head"><h2>More styles</h2></div>{cards(skip=p["slug"])}</section>"""
    page(f'products/{p["slug"]}/index.html', f'{p["name"]} | {p["spec"]} | Estilo', p["desc"], body, '<script src="/estilo/mockup.js" defer></script>')

# ---- Remaining pages ----
SUPABASE_URL = "https://zphbyomezpwsczpcofjb.supabase.co"
SUPABASE_KEY = "sb_publishable_EjydrElykSSL-AyUuziwsw_oZ6Vo5IN"  # publishable key, safe in the browser
CALL = f'<a class="btn line" href="tel:+{PHONE}">Call Estilo</a>'

def intro(eyebrow, title, lead=""):
    return f'<section class="intro"><p class="eyebrow">{eyebrow}</p><h1>{title}</h1>' + (f'<p class="lead">{lead}</p>' if lead else "") + "</section>"

about = intro("About", "Your Trusted Custom Apparel Partner in South India", "Over 5 years of experience. 2,000+ customers served. 3 Lakh+ products delivered. ESTILO brings quality custom apparel, reliable manufacturing, and competitive pricing to businesses across India.") + f"""
<p class="tags">5+ Years of Experience | Bulk Order Specialists | Pan India Delivery | Special Bulk Pricing</p>
<div class="facts"><div><b>2,000+</b><strong>Customers Served</strong><br>Businesses, brands &amp; organizations</div><div><b>3 Lakh+</b><strong>Products Delivered</strong><br>Quality apparel across India</div><div><b>5+</b><strong>Years of Experience</strong><br>Expertise in custom apparel</div><div><b>Pan India</b><strong>Delivery Available</strong><br>Serving businesses across India</div></div>
<section class="block story"><h2>Our Story</h2>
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
