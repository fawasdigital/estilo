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
