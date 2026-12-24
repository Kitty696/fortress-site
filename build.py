#!/usr/bin/env python3
"""Builds the Fortress Finances site.

  python3 build.py --site   the published site, into ./site (clean addresses, headers, sitemap)
  python3 build.py          a preview copy, into ./dist (links end in .html so it opens anywhere)
  python3 build.py --cards  redraw the link-preview images in src/assets/og (needs Chrome and Playwright)
"""
import hashlib, html, json, os, re, shutil, sys
sys.dont_write_bytecode = True
from content import SERVICES, STEPS, USPS, VALUES, FAQ_GROUPS, HOME_FAQS
from calcs import CALCS, GROUPS, CALC_TITLES, EXPLAIN
from more import SPECIALIST, LOCATIONS, GUIDES, TITLES, PHOTOS, CHECKED, HEADINGS, IN_SHORT

ROOT = os.path.dirname(os.path.abspath(__file__))
PRETTY = "--site" in sys.argv
SRC, OUT = os.path.join(ROOT, "src"), os.path.join(ROOT, "site" if PRETTY else "dist")

# ---- Business details: change once here ----
SITE = "https://fortressfinances.com"
PHONE, TEL = "0497 899 685", "+61497899685"
EMAIL = "enquiries@fortressfinances.com"
BOOK = "https://calendly.com/enquiries-fortressfinances/30min"
ENTITY, ABN = "Fortress Finances Brokerage Pty Ltd", "79 700 380 310"
CRN, ACL, LICENSEE = "570448", "377517", "Vault Mortgage Corporation Pty Ltd"
ADDR1, ADDR2 = "Level 21, 207 Kent Street", "Sydney NSW 2000"
HOURS = "Monday to Friday, 8.30am to 6.00pm, Sydney time"
FORM_ACTION, FORM_KEY = "https://api.web3forms.com/submit", "7f586144-2dd0-4545-b619-20526eaa7a7d"
LICENCE = f"{ENTITY} ABN {ABN}. Credit Representative {CRN} is authorised under Australian Credit Licence {ACL} ({LICENSEE})."
YEAR = "2026"

UPDATED = "2026-12-24"  # shown to search engines as the date the pages last changed

BY_SLUG = {s["slug"]: s for s in SERVICES + SPECIALIST + LOCATIONS + GUIDES}
CALC_BY_SLUG = {c["slug"]: c for c in CALCS}


def seo_title(text):
    """Add the firm's name where the whole title still fits in a search result."""
    full = f"{text} | Fortress Finances"
    return full if len(full) <= 65 else text


def t(s):
    """Escape text and set typographic quotes."""
    s = html.escape(s, quote=False)
    s = re.sub(r"(^|[\s(])'", "\\1\u2018", s)
    return s.replace("'", "\u2019")


ARROW = '<svg class="icon" viewBox="0 0 18 18" aria-hidden="true"><path d="M2 9h13M10 4l5 5-5 5"/></svg>'
CARET = '<svg class="icon caret" viewBox="0 0 10 10" aria-hidden="true"><path d="M1 3l4 4 4-4"/></svg>'
MENU = '<svg class="icon" viewBox="0 0 22 22" aria-hidden="true"><path d="M2 6h18M2 11h18M2 16h18"/></svg>'
CLOSE = '<svg class="icon" viewBox="0 0 18 18" aria-hidden="true"><path d="M3 3l12 12M15 3L3 15"/></svg>'
STITCH = '<span class="stitch" aria-hidden="true"></span>'
EMBED = BOOK + "?embed_domain=fortressfinances.com&embed_type=Inline&background_color=faf7ee&text_color=0e1a35&primary_color=1f3d2e"
BOOK_ATTR = 'href="book.html" data-book'

NAV = [("approach.html", "Approach"), ("calculators.html", "Calculators"), ("guides.html", "Guides"), ("about.html", "About"), ("faq.html", "Questions"), ("contact.html", "Contact")]


def calendar(page=False):
    """The Calendly calendar in a frame. In the dialog it loads on first open; on the booking page it loads with the page."""
    src = f'src="{html.escape(EMBED)}" data-autosize' if page else f'data-src="{html.escape(EMBED)}"'
    ident = ' id="calendar"' if page else ""
    return f'''<div class="booker__frame"{ident}>
      <p class="booker__wait">Loading the calendar</p>
      <iframe title="Choose a time for your consultation" {src}></iframe>
    </div>
    <p class="booker__foot">Calendar not showing? <a href="{BOOK}" target="_blank" rel="noopener">Open it in a new tab</a> or call <a href="tel:{TEL}">{PHONE}</a>.</p>'''
LENDING_PAGES = {"lending.html"} | {s["slug"] + ".html" for s in SERVICES + SPECIALIST + LOCATIONS}


def prettify(doc):
    """Clean addresses for the published site: /lending in place of /lending.html."""
    doc = doc.replace('href="index.html"', 'href="./"')
    doc = re.sub(r'href="([a-z0-9][a-z0-9-]*)\.html', r'href="\1', doc)
    return re.sub(re.escape(SITE) + r"/([a-z0-9][a-z0-9-]*)\.html", SITE + r"/\1", doc)


HEADERS = """/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: SAMEORIGIN
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  Content-Security-Policy: default-src 'self'; script-src 'self' https://static.cloudflareinsights.com; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self' https://api.web3forms.com https://cloudflareinsights.com; frame-src https://calendly.com; form-action 'self' https://api.web3forms.com; base-uri 'self'; object-src 'none'; frame-ancestors 'self'; upgrade-insecure-requests

/fonts/*
  Cache-Control: public, max-age=31536000, immutable

/css/*
  Cache-Control: public, max-age=31536000, immutable

/js/*
  Cache-Control: public, max-age=31536000, immutable

/assets/*
  Cache-Control: public, max-age=604800
"""


def version():
    """Changes whenever the styles or scripts do, so browsers can keep each version for a year."""
    h = hashlib.md5()
    for f in ("site.css", "site.js", "calc.js"):
        with open(os.path.join(SRC, f), "rb") as fh:
            h.update(fh.read())
    return h.hexdigest()[:8]


V = version()


def cur(href, current):
    return ' aria-current="page"' if href == current else ""


def nav(current, label):
    items = "".join(
        f'<a href="{s["slug"]}.html"{cur(s["slug"] + ".html", current)}>{t(s["short"])}<small>{t(s["menu"])}</small></a>' for s in SERVICES
    )
    special = "".join(f'<a href="{s["slug"]}.html"{cur(s["slug"] + ".html", current)}>{t(s["short"])}</a>' for s in SPECIALIST)
    lending_cur = ' aria-current="true"' if current in LENDING_PAGES else ""
    rest = "".join(f'<li><a href="{h}"{cur(h, current)}>{n}</a></li>' for h, n in NAV)
    return f'''<nav class="nav" aria-label="{label}">
      <ul>
        <li class="drop">
          <button type="button" aria-expanded="false" aria-haspopup="true"{lending_cur}>Lending {CARET}</button>
          <div class="drop__panel">
            <div class="drop__grid">{items}</div>
            <div class="drop__more">{special}</div>
            <a class="drop__all" href="lending.html">All lending</a>
          </div>
        </li>
        {rest}
      </ul>
    </nav>'''


def masthead(current):
    return f'''<header class="masthead">
  <div class="wrap masthead__in">
    <a class="brand" href="index.html" aria-label="Fortress Finances home">
      <img src="assets/logo-horizontal-reversed.svg" width="225" height="82" alt="Fortress Finances Mortgage Brokers">
    </a>
    {nav(current, "Primary")}
    <div class="masthead__cta">
      <a class="tel" href="tel:{TEL}">{PHONE}</a>
      <a class="btn btn--line btn--small" href="https://partners.fortressfinances.com/">Partner login</a>
      <a class="btn btn--gold btn--small" {BOOK_ATTR}>Book a consultation</a>
    </div>
    <button class="menu-btn" type="button" data-dialog="menu" aria-haspopup="dialog">{MENU}<span class="sr-only">Open menu</span></button>
  </div>
</header>'''


def chrome(current):
    """Condensed bar, floating booking bar and small-screen menu."""
    subs = "".join(f'<a href="{s["slug"]}.html">{t(s["short"])}</a>' for s in SERVICES + SPECIALIST)
    rest = "".join(f'<li><a href="{h}">{n}</a></li>' for h, n in NAV)
    return f'''<div class="dock on-dark" inert>
  <div class="wrap dock__in">
    <a class="brand" href="index.html" aria-label="Fortress Finances home"><img src="assets/crest.svg" width="48" height="46" alt=""></a>
    {nav(current, "Primary, condensed")}
    <a class="tel" href="tel:{TEL}">{PHONE}</a>
    <button class="menu-btn" type="button" data-dialog="menu" aria-haspopup="dialog">{MENU}<span class="sr-only">Open menu</span></button>
  </div>
</div>

<div class="floatbar on-dark" inert>
  <div class="floatbar__text"><span>Speak with a broker</span><a href="tel:{TEL}">{PHONE}</a></div>
  <a class="btn btn--gold" {BOOK_ATTR}>Book a consultation {ARROW}</a>
</div>

<dialog class="drawer on-dark" id="menu" aria-label="Menu">
  <div class="wrap">
    <div class="drawer__head">
      <img src="assets/crest.svg" width="48" height="46" alt="Fortress Finances">
      <button class="close" type="button" data-close>{CLOSE}<span class="sr-only">Close menu</span></button>
    </div>
    <nav aria-label="Menu">
      <ul>
        <li><a href="lending.html">Lending</a><div class="sub">{subs}</div></li>
        {rest}
      </ul>
    </nav>
    <div class="drawer__foot">
      <a class="tel" href="tel:{TEL}">{PHONE}</a>
      <a class="tel" href="mailto:{EMAIL}">{EMAIL}</a>
      <a class="btn btn--gold btn--block" {BOOK_ATTR}>Book a consultation</a>
      <a class="btn btn--line btn--block" href="https://partners.fortressfinances.com/">Partner login</a>
    </div>
  </div>
</dialog>

<dialog class="booker" id="book" aria-labelledby="book-title">
  <div class="booker__head">
    <div>
      <h2 id="book-title">Book a consultation</h2>
      <p class="label">30 minutes by phone or video</p>
    </div>
    <button class="close close--ink" type="button" data-close>{CLOSE}<span class="sr-only">Close</span></button>
  </div>
  {calendar()}
</dialog>'''


def footer():
    lending = "".join(f'<li><a href="{s["slug"]}.html">{t(s["short"])}</a></li>' for s in SERVICES)
    special = "".join(f'<li><a href="{s["slug"]}.html">{t(s["short"])}</a></li>' for s in SPECIALIST)
    places = "".join(f'<li><a href="{s["slug"]}.html">{t(s["short"])}</a></li>' for s in LOCATIONS)
    firm = "".join(f'<li><a href="{h}">{n}</a></li>' for h, n in NAV) + '<li><a href="book.html">Book a consultation</a></li><li><a href="https://partners.fortressfinances.com/">Partner login</a></li>'
    return f'''<footer class="footer on-dark">
  <div class="wrap">
    <div class="footer__top">
      <div class="footer__brand">
        <img src="assets/logo-horizontal-reversed.svg" width="241" height="88" alt="Fortress Finances Mortgage Brokers">
        <p>Mortgage brokers structuring residential, construction, SMSF and commercial lending. Based in Sydney, acting Australia-wide.</p>
      </div>
      <div><h2>Lending</h2><ul>{lending}</ul></div>
      <div><h2>Specialist</h2><ul>{special}</ul><h2 style="margin-top:28px">Where we act</h2><ul>{places}</ul></div>
      <div><h2>The firm</h2><ul>{firm}</ul></div>
      <div>
        <h2>Contact</h2>
        <address>
          <a href="tel:{TEL}">{PHONE}</a><br>
          <a href="mailto:{EMAIL}">{EMAIL}</a><br><br>
          {ADDR1}<br>{ADDR2}
        </address>
        <h2 style="margin-top:28px">Legal</h2>
        <ul>
          <li><a href="privacy-policy.html">Privacy Policy</a></li>
          <li><a href="credit-guide.html">Credit Guide</a></li>
          <li><a href="complaints.html">Complaints</a></li>
          <li><a href="website-terms.html">Website terms</a></li>
        </ul>
      </div>
    </div>
    <div class="footer__rule"><img src="assets/ornament-rule.svg" width="220" height="16" alt=""></div>
    <div class="footer__base">
      <p>{t(LICENCE)}</p>
      <p>The information on this website is general in nature and is provided for illustrative and discussion purposes. It does not take into account your objectives, financial situation or needs, and it is not a recommendation or an offer of credit. Make your own enquiries and seek professional advice before relying on it. All applications are subject to lender assessment and approval. Lending criteria, terms and conditions, fees and charges apply, and interest rates are subject to change. We do not provide tax, legal or financial product advice.</p>
      <p>We acknowledge the Traditional Custodians of the lands on which we live and work, and pay our respects to Elders past and present.</p>
      <p>&copy; {YEAR} {ENTITY}. All rights reserved.</p>
    </div>
  </div>
</footer>'''


def closing():
    return f'''<section class="closing on-dark">
  <div class="wrap closing__in">
    <p class="eyebrow">Begin</p>
    <h2>Begin with a <em>conversation.</em></h2>
    <p>Tell us what you are looking to finance. We reply within one business day, and the first consultation carries no obligation.</p>
    <div class="actions">
      <a class="btn btn--gold" {BOOK_ATTR}>Book a consultation {ARROW}</a>
      <a class="btn btn--line" href="contact.html#enquiry">Send an enquiry</a>
    </div>
  </div>
</section>'''


def photo(name, cls="shot", eager=True):
    """A brand photograph in two sizes."""
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    sizes = "(max-width: 900px) calc(100vw - 48px), 460px"
    return f'''<figure class="{cls}"><img src="assets/photo/{name}-640.webp" srcset="assets/photo/{name}-640.webp 640w, assets/photo/{name}-900.webp 900w, assets/photo/{name}-1200.webp 1200w" sizes="{sizes}" width="1200" height="800" alt="{html.escape(PHOTOS[name])}" {load} decoding="async"></figure>'''


def phero(crumbs, h1, lede, actions=True, enquiry=None, image=None):
    trail = '<li><a href="index.html">Home</a></li>' + "".join(
        f'<li><a href="{h}">{t(n)}</a></li>' if h else f'<li aria-current="page">{t(n)}</li>' for h, n in crumbs
    )
    enq = f' data-enquiry="{enquiry}"' if enquiry else ""
    act = f'''
    <div class="actions">
      <a class="btn btn--gold" {BOOK_ATTR}>Book a consultation {ARROW}</a>
      <a class="btn btn--line" href="contact.html#enquiry"{enq}>Send an enquiry</a>
    </div>''' if actions else ""
    text = f'''<h1>{t(h1)}</h1>
    {STITCH}
    <p class="lede">{t(lede)}</p>{act}'''
    if image:
        text = f'''<div class="phero__grid"><div>
    {text}
    </div>{photo(image)}</div>'''
    return f'''<section class="phero">
  <div class="wrap">
    <nav aria-label="Breadcrumb"><ol class="crumbs">{trail}</ol></nav>
    {text}
  </div>
</section>'''


def faq_items(items, first_open=False):
    out = []
    for i, (q, a) in enumerate(items):
        op = " open" if first_open and i == 0 else ""
        out.append(f'<details class="q"{op}><summary>{t(q)}</summary><p>{t(a)}</p></details>')
    return "\n".join(out)


def jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"


ORG_ID = SITE + "/#organization"


def faq_ld(items):
    return jsonld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]})


def service_ld(name, desc, slug, area="Australia"):
    kind = "Country" if area == "Australia" else "State"
    return jsonld({"@context": "https://schema.org", "@type": "Service", "name": name, "serviceType": name, "description": desc,
                   "url": f"{SITE}/{slug}.html", "areaServed": {"@type": kind, "name": area}, "provider": {"@id": ORG_ID, "@type": "FinancialService", "name": "Fortress Finances", "url": SITE + "/"}})


def sources_block(items):
    if not items:
        return ""
    lis = "".join(f'<li><a class="textlink" href="{u}" target="_blank" rel="noopener">{t(n)}</a></li>' for n, u in items)
    return f'''<div class="block" id="sources">
        <h2>Sources</h2>
        <ul class="sources">{lis}</ul>
        <p class="meta">Checked {CHECKED}. Rules and thresholds change, so confirm them before you rely on them.</p>
      </div>'''


def crumbs_ld(crumbs, slug):
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"}]
    for i, (h, n) in enumerate(crumbs, start=2):
        items.append({"@type": "ListItem", "position": i, "name": n, "item": f"{SITE}/{h or slug + '.html'}"})
    return jsonld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items})


# Link-preview images: slug -> (headline, small line). Pages not listed use the home card.
CARDS = {"home": ("Capital, structured.", "Mortgage brokers \u00b7 Sydney")}
for _s in SERVICES:
    CARDS[_s["slug"]] = (_s["name"], " \u00b7 ".join(_s["tags"]))
CARDS.update({
    "lending": ("What we structure.", "Seven kinds of lending"),
    "approach": ("How an engagement runs.", "Position \u00b7 Structure \u00b7 Application \u00b7 Settlement"),
    "calculators": ("Indicative figures, before we speak.", "Ten calculators"),
    "about": ("Built once. Built well.", "About the firm"),
    "faq": ("Questions clients ask first.", "Fees \u00b7 Lenders \u00b7 Documents \u00b7 Timeframes"),
    "contact": ("Begin with a conversation.", PHONE),
    "book": ("Book a consultation.", "30 minutes by phone or video"),
})
for _s in SPECIALIST + LOCATIONS:
    CARDS[_s["slug"]] = (_s["name"], " \u00b7 ".join(_s["tags"]))
for _g in GUIDES:
    CARDS[_g["slug"]] = (_g["name"], "Guide")
CARDS["guides"] = ("Lending, explained.", "Guides")
for _c in CALCS:
    CARDS[_c["slug"]] = (_c["name"], "Calculator \u00b7 indicative figures")


def build_cards():
    """Draws each 1200 x 630 link-preview image with Chrome, from the brand fonts and artwork in src/."""
    from playwright.sync_api import sync_playwright
    out = os.path.join(SRC, "assets", "og")
    os.makedirs(out, exist_ok=True)
    css = """
@font-face{font-family:"Cormorant Garamond";font-style:normal;font-weight:300 700;src:url(fonts/cormorant-garamond-latin-wght-normal.woff2)}
@font-face{font-family:"Cormorant Garamond";font-style:italic;font-weight:300 700;src:url(fonts/cormorant-garamond-latin-wght-italic.woff2)}
@font-face{font-family:"JetBrains Mono";font-weight:100 800;src:url(fonts/jetbrains-mono-latin-wght-normal.woff2)}
html,body{margin:0;background:#0E1A35}
.card{position:relative;width:1200px;height:630px;overflow:hidden;display:grid;place-items:center;background:#0E1A35;color:#F5F1E8}
.card::before{content:"";position:absolute;inset:0;background:url(assets/heraldic-pattern-tile.svg) center/120px;opacity:.08}
.glow{position:absolute;inset:0;background:radial-gradient(880px 520px at 50% 42%,rgba(31,61,46,.95),transparent 72%)}
.frame{position:absolute;inset:26px;border:1px solid rgba(201,162,76,.55)}
.in{position:relative;display:grid;justify-items:center;gap:24px;padding:0 110px;text-align:center}
.logo{height:128px;width:auto}
.home .logo{height:286px}
.stitch{width:150px;height:1px;background:repeating-linear-gradient(90deg,#C9A24C 0 4px,transparent 4px 7px)}
h1{margin:0;max-width:590px;font:500 80px/1.02 "Cormorant Garamond",serif;letter-spacing:-.015em;text-wrap:balance}
h1.long{font-size:68px}
.home h1{max-width:none;font-size:62px;font-style:italic;color:#C9A24C}
.home .in{gap:30px}
p{margin:0;font:500 13px/1.4 "JetBrains Mono",monospace;letter-spacing:.2em;text-transform:uppercase;color:#C9A24C;white-space:nowrap}
"""
    tmp = os.path.join(SRC, "_card.html")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--no-sandbox"])
        page_ = browser.new_page(viewport={"width": 1200, "height": 630})
        for slug, (head, small) in CARDS.items():
            home = slug == "home"
            logo = "logo-stacked-reversed.svg" if home else "logo-horizontal-reversed.svg"
            long_ = " class=\"long\"" if len(head) > 24 else ""
            small_html = "" if home else f"<p>{html.escape(small)}</p>"
            stitch = "" if home else '<span class="stitch"></span>'
            doc = f"""<!doctype html><meta charset="utf-8"><style>{css}</style>
<div class="card{' home' if home else ''}"><div class="glow"></div><div class="frame"></div>
<div class="in"><img class="logo" src="assets/{logo}" alt="">{stitch}<h1{long_}>{t(head)}</h1>{small_html}</div></div>"""
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(doc)
            page_.goto("file://" + tmp)
            page_.evaluate("document.fonts.ready")
            page_.wait_for_timeout(150)
            page_.screenshot(path=os.path.join(out, slug + ".jpg"), type="jpeg", quality=90, clip={"x": 0, "y": 0, "width": 1200, "height": 630})
        browser.close()
    os.remove(tmp)
    print(len(CARDS), "link-preview images ->", os.path.relpath(out, ROOT))


# Addresses from the previous website that people or search results may still follow.
REDIRECTS = """/services /lending 301
/services/first-home-buyers /first-home-buyers 301
/services/investment-property /investment-lending 301
/services/refinancing /refinancing 301
/services/commercial-loans /commercial-lending 301
/services/construction-loans /construction-finance 301
/services/* /lending 301
/team /about 301
/calculators/borrowing-power /borrowing-power-calculator 301
/calculators/loan-repayment /repayment-calculator 301
/calculators/stamp-duty /stamp-duty-calculator 301
/calculators/* /calculators 301
/resources/loan-calculator /repayment-calculator 301
/security-privacy /privacy-policy 301
"""

PAGES = []


def page(slug, title, desc, top, body, current=None, extra_head="", robots=None, scripts=""):
    fname = slug + ".html"
    current = current or fname
    canon = SITE + "/" + ("" if slug == "index" else fname)
    card = slug if slug in CARDS else "home"
    card_url = f"{SITE}/assets/og/{card}.jpg"
    card_alt = html.escape(f"Fortress Finances, mortgage brokers, Sydney: {CARDS[card][0]}" if card != "home" else "Fortress Finances, mortgage brokers, Sydney")
    robots_tag = f'\n<meta name="robots" content="{robots}">' if robots else ""
    doc = f'''<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t(title)}</title>
<meta name="description" content="{html.escape(desc)}">{robots_tag}
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#0E1A35">
<meta property="og:type" content="website">
<meta property="og:locale" content="en_AU">
<meta property="og:site_name" content="Fortress Finances">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{card_url}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{card_alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{card_url}">
<meta name="twitter:image:alt" content="{card_alt}">
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/favicon-96.png" type="image/png" sizes="96x96">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<link rel="preload" href="fonts/cormorant-garamond-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/cormorant-garamond-latin-wght-italic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/site.css?v={V}">
{extra_head}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>

<div class="top on-dark">
{masthead(current)}
{top}
</div>

{chrome(current)}

<main id="main">
{body}
</main>

{footer()}
<script src="js/site.js?v={V}" defer></script>{scripts}
</body>
</html>
'''
    if PRETTY and slug != "404":
        doc = prettify(doc)
    elif PRETTY:
        # the not-found page can be served at any depth, so its own links start from the root
        doc = prettify(doc).replace('href="./"', 'href="/"')
        doc = re.sub(r'(?<![-\w])(href|src)="(?!https?:|/|#|tel:|mailto:|data:)', r'\1="/', doc)
    with open(os.path.join(OUT, fname), "w", encoding="utf-8") as f:
        f.write(doc)
    if not robots:
        PAGES.append(fname)


# ---------------------------------------------------------------- hero drawing
def hero_art():
    """An architectural elevation in gold line, drawn on load. Decorative."""
    d = []

    def el(tag, delay, **a):
        attrs = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())
        d.append(f'<{tag} pathLength="1" style="--d:{delay:.2f}s" {attrs}/>')

    el("line", 0, x1=10, y1=500, x2=510, y2=500)
    el("rect", .10, x=40, y=482, width=440, height=18)
    el("rect", .18, x=56, y=466, width=408, height=16)
    el("rect", .26, x=72, y=450, width=376, height=16)
    centres = [104 + i * 62.4 for i in range(6)]
    for i, cx in enumerate(centres):
        dl = .40 + i * .09
        el("rect", dl, x=round(cx - 17, 1), y=442, width=34, height=8)
        el("line", dl + .05, x1=round(cx - 12, 1), y1=442, x2=round(cx - 10, 1), y2=258)
        el("line", dl + .05, x1=round(cx + 12, 1), y1=442, x2=round(cx + 10, 1), y2=258)
        el("line", dl + .12, x1=round(cx - 4, 1), y1=442, x2=round(cx - 3.4, 1), y2=258)
        el("line", dl + .12, x1=round(cx + 4, 1), y1=442, x2=round(cx + 3.4, 1), y2=258)
        el("rect", dl + .2, x=round(cx - 15, 1), y=250, width=30, height=8)
        el("rect", dl + .24, x=round(cx - 18, 1), y=244, width=36, height=6)
    el("rect", 1.15, x=80, y=220, width=360, height=24)
    el("line", 1.22, x1=80, y1=232, x2=440, y2=232)
    el("rect", 1.28, x=80, y=198, width=360, height=22)
    tri = centres + [(centres[i] + centres[i + 1]) / 2 for i in range(5)]
    for x in sorted(tri):
        el("rect", 1.36, x=round(x - 5, 1), y=201, width=10, height=16)
    el("rect", 1.44, x=70, y=188, width=380, height=10)
    el("polygon", 1.55, points="70,188 260,104 450,188")
    el("polygon", 1.72, points="104,182 260,114 416,182")
    # dimension lines
    el("line", 1.95, x1=486, y1=104, x2=486, y2=500)
    el("line", 2.0, x1=480, y1=104, x2=492, y2=104)
    el("line", 2.0, x1=480, y1=500, x2=492, y2=500)
    el("line", 1.95, x1=40, y1=528, x2=480, y2=528)
    el("line", 2.0, x1=40, y1=522, x2=40, y2=534)
    el("line", 2.0, x1=480, y1=522, x2=480, y2=534)
    el("line", 1.95, x1=62, y1=172, x2=252, y2=88)
    faint = (
        '<line x1="260" y1="40" x2="260" y2="548"/>'
        '<line x1="10" y1="244" x2="470" y2="244"/>'
        '<line x1="10" y1="450" x2="470" y2="450"/>'
        '<path d="M110 188 A150 150 0 0 1 410 188"/>'
    )
    return f'''<svg class="art" viewBox="0 30 520 530" role="img" aria-label="Line drawing of a classical portico with dimension lines marked capital, risk and time">
          <g class="faint">{faint}</g>
          <g class="draw">{"".join(d)}</g>
          <polygon class="solid" points="260,140 269,150 260,160 251,150"/>
          <text x="503" y="302" text-anchor="middle" transform="rotate(90 503 302)">CAPITAL</text>
          <text x="260" y="550" text-anchor="middle">TIME</text>
          <text x="150" y="118" text-anchor="middle" transform="rotate(-23.8 150 118)">RISK</text>
        </svg>'''


# ---------------------------------------------------------------- calculators
def calc_equity():
    return f'''<div class="calc__inputs">
        <p class="sample">Example figures shown. Replace them with your own.</p>
        <div class="field field--full">
          <label for="eq-value">Property value</label>
          <div class="affix"><span aria-hidden="true">$</span><input id="eq-value" type="text" inputmode="numeric" autocomplete="off" value="1,200,000"></div>
        </div>
        <div class="field field--full">
          <label for="eq-balance">Current loan balance</label>
          <div class="affix"><span aria-hidden="true">$</span><input id="eq-balance" type="text" inputmode="numeric" autocomplete="off" value="620,000"></div>
        </div>
        <div class="field field--full">
          <label for="eq-lvr">Lending ratio to test</label>
          <select id="eq-lvr">
            <option value="60">60% of value</option>
            <option value="70">70% of value</option>
            <option value="80" selected>80% of value</option>
            <option value="90">90% of value</option>
          </select>
        </div>
      </div>
      <div class="result" aria-live="polite">
        <p class="label">Indicative usable equity</p>
        <strong class="result__figure" id="eq-usable">$340,000</strong>
        <span class="result__unit" id="eq-unit">at 80% of the property value</span>
        <p class="result__msg" id="eq-msg" hidden></p>
        <div class="bar" aria-hidden="true"><i class="bar__loan" id="eq-bar-loan" style="width:51.7%"></i><i class="bar__usable" id="eq-bar-usable" style="width:28.3%"></i></div>
        <ul class="key" aria-hidden="true"><li>Current loan</li><li>Usable equity</li><li>Retained in the property</li></ul>
        <dl>
          <div><dt>Current loan-to-value ratio</dt><dd id="eq-current">51.7%</dd></div>
          <div><dt>Total equity</dt><dd id="eq-total">$580,000</dd></div>
        </dl>
        <a class="btn btn--gold result__cta" href="contact.html#enquiry" data-figures="equity">Send these figures with an enquiry</a>
      </div>'''


def calc_repay():
    return '''<div class="calc__inputs">
        <p class="sample">Example figures shown. Replace them with your own.</p>
        <div class="field field--full">
          <label for="rp-amount">Loan amount</label>
          <div class="affix"><span aria-hidden="true">$</span><input id="rp-amount" type="text" inputmode="numeric" autocomplete="off" value="750,000"></div>
        </div>
        <div class="field">
          <label for="rp-rate">Your assumed rate</label>
          <div class="affix"><input id="rp-rate" type="text" inputmode="decimal" autocomplete="off" value="6.50"><span class="after" aria-hidden="true">% p.a.</span></div>
        </div>
        <div class="field">
          <label for="rp-term" id="rp-term-label">Loan term</label>
          <div class="affix"><input id="rp-term" type="text" inputmode="numeric" autocomplete="off" value="30"><span class="after" aria-hidden="true">years</span></div>
        </div>
        <div class="field">
          <label for="rp-type">Repayment type</label>
          <select id="rp-type">
            <option value="pi" selected>Principal and interest</option>
            <option value="io">Interest only</option>
          </select>
        </div>
        <div class="field">
          <label for="rp-freq">Frequency</label>
          <select id="rp-freq">
            <option value="12" selected>Monthly</option>
            <option value="26">Fortnightly</option>
            <option value="52">Weekly</option>
          </select>
        </div>
      </div>
      <div class="result" aria-live="polite">
        <p class="label">Indicative repayment</p>
        <strong class="result__figure" id="rp-pay">$4,741</strong>
        <span class="result__unit" id="rp-unit">per month, principal and interest</span>
        <p class="result__msg" id="rp-msg" hidden></p>
        <dl>
          <div><dt id="rp-a-label">Total interest over the term</dt><dd id="rp-a">$956,584</dd></div>
          <div><dt id="rp-b-label">Total repaid</dt><dd id="rp-b">$1,706,584</dd></div>
        </dl>
        <a class="btn btn--gold result__cta" href="contact.html#enquiry" data-figures="repay">Send these figures with an enquiry</a>
      </div>'''


CALC_TERMS_EQ = "<p>Equity position: usable equity is the property value multiplied by the lending ratio, less the current loan balance. The amount a lender will advance depends on its own valuation, its lending criteria and your capacity to service the loan. Lenders mortgage insurance may apply above 80%.</p>"
CALC_TERMS_RP = "<p>Repayments: the rate is your own assumption and is not a rate offered by any lender. Estimates assume the rate stays constant for the whole period, interest is charged each repayment period at the annual rate divided by the number of repayments in a year, and no fees or charges apply. Interest-only estimates assume no principal is repaid during the period.</p>"
CALC_TERMS_GEN = "<p>Results are estimates for illustration only. They are not a quote, a loan offer or a pre-qualification, and they do not take your objectives, financial situation or needs into account. The terms of any loan are set out in the lender\u2019s credit contract.</p>"


def principal_card():
    return f'''<aside class="principal" aria-label="Principal">
      <svg class="principal__mono" viewBox="0 0 100 100" role="img" aria-label="FF monogram">
        <circle cx="50" cy="50" r="48" fill="none" stroke="#C9A24C" stroke-width="1"/>
        <circle cx="50" cy="50" r="44" fill="none" stroke="#C9A24C" stroke-width=".5" opacity=".5"/>
        <text x="50" y="62" text-anchor="middle" font-family="Cormorant Garamond, Georgia, serif" font-weight="500" font-size="42" fill="#0E1A35" letter-spacing="-2">FF</text>
      </svg>
      <h3>Evan Misra</h3>
      <span class="label">Managing Director</span>
      {STITCH}
      <p>Evan is your broker from the first analysis to settlement. He holds a Bachelor of Commerce in Finance and Econometrics from the University of Sydney and is a Juris Doctor candidate at Sydney Law School.</p>
      <ul>
        <li><a href="tel:{TEL}">{PHONE}</a></li>
        <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
      </ul>
    </aside>'''


def steps_cards():
    lis = "".join(
        f'<li><span class="label">{i:02d}</span><h3>{t(n)}</h3>{STITCH}<p>{t(s)}</p></li>' for i, (n, s, _, _) in enumerate(STEPS, start=1)
    )
    return f'<ol class="steps">{lis}</ol>'


BID_NOTE = '''<div class="note">
      <p class="label">Best interests duty</p>
      <p>When we provide credit assistance for consumer lending, the law requires us to act in your best interests and to give priority to your interests if a conflict arises. We record the basis for every recommendation we make.</p>
    </div>'''


# ---------------------------------------------------------------- pages
def build_home():
    rot = ["for investors.", "for SMSF trustees.", "for builders.", "for business owners.", "for home buyers."]
    rot_html = "".join('<span class="rot__item' + (" is-on" if i == 0 else "") + f'">{r}</span>' for i, r in enumerate(rot))
    top = f'''<section class="hero">
  <div class="wrap">
    <div class="hero__grid">
      <div>
        <h1><span class="eyebrow">Mortgage brokers &middot; Sydney</span> Capital, structured <span class="rot" aria-hidden="true">{rot_html}</span><span class="sr-only">for investors, SMSF trustees, builders, business owners and home buyers.</span></h1>
        {STITCH}
        <p class="lede">We structure residential, construction, SMSF and commercial lending for clients whose requirements sit beyond conventional parameters.</p>
        <div class="actions hero__actions">
          <a class="btn btn--gold" {BOOK_ATTR}>Book a consultation {ARROW}</a>
          <a class="btn btn--line" href="lending.html">Explore lending</a>
        </div>
      </div>
      <div class="hero__art">
        {hero_art()}
      </div>
    </div>
    <div class="creds">
      <ul aria-label="Licensing and membership">
        <li>Credit Representative {CRN}</li>
        <li>Authorised under Australian Credit Licence {ACL}</li>
        <li>Bank and non-bank lenders</li>
        <li>Member of AFCA</li>
      </ul>
    </div>
  </div>
</section>'''

    tabs, panels = [], []
    for i, s in enumerate(SERVICES):
        sel = "true" if i == 0 else "false"
        ti = "" if i == 0 else ' tabindex="-1"'
        hid = "" if i == 0 else " hidden"
        short = "SMSF lending" if s["slug"] == "smsf-lending" else s["short"].lower()
        tabs.append(f'<button type="button" role="tab" id="pick-tab-{s["slug"]}" aria-controls="pick-{s["slug"]}" aria-selected="{sel}"{ti}>{t(s["tab"])}</button>')
        ticks = "".join(f"<li>{t(x)}</li>" for x in s["pick"])
        panels.append(f'''<div class="pick" role="tabpanel" id="pick-{s["slug"]}" aria-labelledby="pick-tab-{s["slug"]}"{hid}>
      <div class="pick__main">
        <p class="label">{t(s["tab"])}</p>
        <h3>{t(s["name"])}</h3>
        <p>{t(s["intro"][0])}</p>
        <div class="actions">
          <a class="btn" href="{s["slug"]}.html">Read the detail<span class="sr-only"> on {t(short)}</span> {ARROW}</a>
          <a class="link" href="contact.html#enquiry" data-enquiry="{s["enquiry"]}">Enquire</a>
        </div>
      </div>
      <div class="pick__side on-dark">
        <p class="label">Where we are typically engaged</p>
        <ul class="ticks">{ticks}</ul>
        <p class="pick__note">{t(s["pick_note"])}</p>
      </div>
    </div>''')

    usps = "".join(f"<div><h3>{t(a)}</h3><p>{t(b)}</p></div>" for a, b in USPS)
    body = f'''<section class="section" id="financing">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">Lending</p>
      <h2>What are you financing?</h2>
      {STITCH}
      <p class="lede">Choose one. Each facility is analysed against the whole position: entities, security, serviceability and exit.</p>
    </div>
    <div class="pills" role="tablist" aria-label="Lending types">
      {"".join(tabs)}
    </div>
    {"".join(panels)}
  </div>
</section>

<section class="section band on-dark" aria-labelledby="position-title">
  <div class="wrap">
    <figure class="statement">
      <h2 class="sr-only" id="position-title">Our position</h2>
      <img class="statement__crest" src="assets/crest.svg" width="84" height="81" alt="">
      <blockquote data-read>We architect complex mortgage structures for sophisticated investors who require specialised lending solutions beyond conventional parameters.</blockquote>
      <figcaption>
        {STITCH}
        <strong>Evan Misra</strong>
        <span class="label">Managing Director</span>
      </figcaption>
    </figure>
    <div class="usp">{usps}</div>
  </div>
</section>

<section class="section section--paper">
  <div class="wrap">
    <div class="head head--row">
      <div>
        <p class="eyebrow">Approach</p>
        <h2>How an engagement runs.</h2>
        {STITCH}
        <p class="lede">Four stages, each documented, so you know what has been recommended and why.</p>
      </div>
      <a class="link" href="approach.html">How we work in detail {ARROW}</a>
    </div>
    {steps_cards()}
    {BID_NOTE}
  </div>
</section>

<section class="section calc on-dark" id="equity">
  <div class="wrap">
    <div class="head head--row">
      <div>
        <p class="eyebrow">Calculators</p>
        <h2>Indicative figures, before we speak.</h2>
        {STITCH}
        <p class="lede">An early view of the equity in a property you own. It does not replace a lender&rsquo;s assessment.</p>
      </div>
      <a class="link" href="calculators.html">All ten calculators {ARROW}</a>
    </div>
    <div class="calc__panel">
      {calc_equity()}
    </div>
    <div class="calc__terms">{CALC_TERMS_GEN}{CALC_TERMS_EQ}</div>
  </div>
</section>

<section class="section">
  <div class="wrap about">
    <div>
      <div class="head">
        <p class="eyebrow">The firm</p>
        <h2>Built once. Built well.</h2>
        {STITCH}
        <p class="lede">For clients operating at the limit of conventional lending, finance is an architectural problem. Capital must be structured. Risk must be positioned. Time must be respected.</p>
      </div>
      <div class="prose" style="margin-top:26px">
        <p>Fortress Finances was founded for clients whose requirements outgrew the volume broker: SMSF acquisitions, construction facilities, multi-entity portfolios and cross-collateralised security.</p>
        <p><a class="link" href="about.html">About the firm {ARROW}</a></p>
      </div>
    </div>
    {principal_card()}
  </div>
</section>

<section class="section" aria-labelledby="home-guides">
  <div class="wrap">
    <div class="head head--row">
      <div>
        <p class="eyebrow">Guides</p>
        <h2 id="home-guides">Lending, explained.</h2>
        {STITCH}
      </div>
      <a class="link" href="guides.html">All guides {ARROW}</a>
    </div>
    <div class="cards">{"".join(guide_card(g) for g in GUIDES[:3])}</div>
  </div>
</section>

<section class="section section--paper">
  <div class="wrap faq">
    <div class="head">
      <p class="eyebrow">Questions</p>
      <h2>Questions clients ask first.</h2>
      {STITCH}
      <p><a class="link" href="faq.html">All questions {ARROW}</a></p>
    </div>
    <div class="faq__list">
      {faq_items(HOME_FAQS, first_open=True)}
    </div>
  </div>
</section>

{closing()}'''

    site_ld = jsonld({"@context": "https://schema.org", "@type": "WebSite", "name": "Fortress Finances", "alternateName": "Fortress Finances Mortgage Brokers", "url": SITE + "/"})
    org = jsonld({
        "@context": "https://schema.org", "@type": "FinancialService", "@id": ORG_ID, "name": "Fortress Finances", "legalName": ENTITY,
        "description": "Mortgage brokers structuring residential, construction, SMSF, commercial and asset finance.",
        "url": SITE + "/", "logo": SITE + "/assets/logo-stacked.svg", "image": SITE + "/assets/og/home.jpg",
        "telephone": TEL, "email": EMAIL,
        "address": {"@type": "PostalAddress", "streetAddress": ADDR1, "addressLocality": "Sydney", "addressRegion": "NSW", "postalCode": "2000", "addressCountry": "AU"},
        "areaServed": "AU", "openingHours": "Mo-Fr 08:30-18:00",
        "founder": {"@type": "Person", "@id": SITE + "/about.html#evan-misra", "name": "Evan Misra", "jobTitle": "Managing Director"},
    })
    page("index", "Mortgage Brokers Sydney | Fortress Finances",
         f"Sydney mortgage brokers structuring investment, construction, SMSF, refinance, home, commercial and asset finance. Credit Representative {CRN}.",
         top, body, extra_head=site_ld + "\n" + org)


def guide_card(g):
    return f'''<a class="card" href="{g["slug"]}.html">
        <h3>{t(g["name"])}</h3>
        <p>{t(g["blurb"])}</p>
        <span class="card__go">Read the guide {ARROW}</span>
      </a>'''


def any_card(slug):
    """A card for a page of any kind: lending, location, guide or calculator."""
    if slug in CALC_BY_SLUG:
        return calc_card(CALC_BY_SLUG[slug])
    item = BY_SLUG[slug]
    return guide_card(item) if item in GUIDES else service_card(item)


def service_card(s, feature=False):
    cls = "card card--feature" if feature else "card"
    tags = "".join(f"<li>{t(x)}</li>" for x in s["tags"])
    return f'''<a class="{cls}" href="{s["slug"]}.html">
        <h3>{t(s["name"])}</h3>
        <p>{t(s["blurb"])}</p>
        <ul class="tags">{tags}</ul>
        <span class="card__go">Read more {ARROW}</span>
      </a>'''


def build_lending():
    cards = service_card(SERVICES[0], feature=True) + "".join(service_card(s) for s in SERVICES[1:])
    cards += f'''<div class="card" style="background:var(--forest);border-color:var(--forest);color:var(--on-dark)">
        <h3 style="color:var(--ivory)">Not sure where your scenario sits?</h3>
        <p>Describe it in a sentence and we will tell you which facility fits, or whether it needs more than one.</p>
        <a class="link" style="color:var(--ivory);margin-top:6px" href="contact.html#enquiry">Send an enquiry {ARROW}</a>
      </div>'''
    usps = "".join(f'<div class="card"><h3>{t(a)}</h3>{STITCH}<p>{t(b)}</p></div>' for a, b in USPS)
    crumbs = [(None, "Lending")]
    top = phero(crumbs, "Home, investment and business lending.", "Seven kinds of lending, each analysed against the whole position: entities, security, serviceability and exit.")
    body = f'''<section class="section">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">Lending</p>
      <h2>Choose the facility closest to your scenario.</h2>
      {STITCH}
    </div>
    <div class="cards">
      {cards}
    </div>
    <p class="meta" style="margin-top:22px">All applications are subject to lender assessment and approval. Lending criteria, terms and conditions, fees and charges apply.</p>
  </div>
</section>

<section class="section section--paper">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">Specialist</p>
      <h2>Particular situations.</h2>
      {STITCH}
    </div>
    <div class="cards">{"".join(service_card(s) for s in SPECIALIST)}</div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">Where we act</p>
      <h2>Based in Sydney, acting Australia-wide.</h2>
      {STITCH}
    </div>
    <div class="cards">{"".join(service_card(s) for s in LOCATIONS)}</div>
  </div>
</section>

<section class="section section--paper">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">Why Fortress</p>
      <h2>The same discipline on every facility.</h2>
      {STITCH}
    </div>
    <div class="cards">{usps}</div>
  </div>
</section>

{closing()}'''
    page("lending", "Home, Investment and Business Lending | Fortress Finances",
         "Investment, construction, SMSF, refinancing, home, commercial and asset finance arranged by Fortress Finances, Sydney mortgage brokers.",
         top, body, extra_head=crumbs_ld(crumbs, "lending"))


# The calculator each lending page points to
SERVICE_CALC = {
    "investment-lending": "investment-property-calculator", "construction-finance": "construction-interest-calculator",
    "smsf-lending": "repayment-calculator", "refinancing": "refinance-calculator", "home-loans": "borrowing-power-calculator",
    "commercial-lending": "commercial-serviceability-calculator", "asset-finance": "asset-finance-calculator",
}


def build_service(s):
    parent = BY_SLUG[s["parent"]] if s.get("parent") else None
    crumbs = [("lending.html", "Lending")] + ([(parent["slug"] + ".html", parent["name"])] if parent else []) + [(None, s["name"])]
    top = phero(crumbs, HEADINGS.get(s["slug"], s["name"]), s["lede"], enquiry=s["enquiry"], image=s["slug"] if s["slug"] in PHOTOS else None)
    intro = "".join(f"<p>{t(p)}</p>" for p in s["intro"])
    scen = "".join(f'<div class="card"><h3>{t(a)}</h3><p>{t(b)}</p></div>' for a, b in s["scenarios"])
    rows = "".join(f"<div><dt>{t(a)}</dt><dd>{t(b)}</dd></div>" for a, b in s["considerations"])
    note = f'<p class="callout">{t(s["note"])}</p>' if s.get("note") else ""
    docs = "".join(f"<li>{t(x)}</li>" for x in s["documents"])
    related = "".join(any_card(r) for r in s["related"])
    table = table_block(s["table"]) if s.get("table") else ""
    children = [x for x in SPECIALIST if x.get("parent") == s["slug"]]
    guides = [g for g in GUIDES if s["slug"] in g["related"]]
    more = "".join(f'<li><a href="{x["slug"]}.html">{t(x["name"])}</a></li>' for x in children + guides)
    more = f'<nav class="toc" aria-label="Further reading"><p class="label">Further reading</p><ul>{more}</ul></nav>' if more else ""
    calc = CALC_BY_SLUG[s.get("calc") or SERVICE_CALC[s["slug"]]]
    short = "SMSF lending" if s["slug"] == "smsf-lending" else s["short"].lower()
    body = f'''<section class="section">
  <div class="wrap split">
    <div class="stack">
      <div class="block" id="overview">
        <p class="eyebrow">Overview</p>
        <div class="prose" style="font-size:17px">{intro}</div>
      </div>
      <div class="block" id="scenarios">
        <h2>Where we are typically engaged</h2>
        <div class="cards cards--2">{scen}</div>
      </div>
      {table}
      <div class="block" id="assessment">
        <h2>How lenders assess it</h2>
        <dl class="rows">{rows}</dl>
        {note}
      </div>
      <div class="block" id="documents">
        <h2>What we need from you</h2>
        <ul class="checks">{docs}</ul>
        <p class="meta">We send a checklist for your scenario after the first conversation.</p>
      </div>
      <div class="block" id="questions">
        <h2>Common questions</h2>
        <div class="faq__list">
          {faq_items(s["faqs"])}
        </div>
      </div>
      {sources_block(s.get("sources"))}
    </div>
    <aside class="aside">
      <div class="sidecard on-dark">
        <p class="label">Speak with a broker</p>
        <h2>Discuss {t(short)}</h2>
        <p>A 30-minute consultation by phone or video, with no obligation.</p>
        <a class="tel" href="tel:{TEL}">{PHONE}</a>
        <a class="btn btn--gold btn--block" {BOOK_ATTR}>Book a consultation</a>
        <a class="link" href="contact.html#enquiry" data-enquiry="{s["enquiry"]}">Send an enquiry {ARROW}</a>
      </div>
      <a class="toolcard" href="{calc["slug"]}.html">
        <span class="label">Calculator</span>
        <strong>{t(calc["name"])}</strong>
        <span>{t(calc["blurb"])}</span>
      </a>
      <nav class="toc" aria-label="On this page">
        <p class="label">On this page</p>
        <ul>
          <li><a href="#overview">Overview</a></li>
          <li><a href="#scenarios">Where we are engaged</a></li>
          <li><a href="#assessment">How lenders assess it</a></li>
          <li><a href="#documents">What we need from you</a></li>
          <li><a href="#questions">Common questions</a></li>
        </ul>
      </nav>
      {more}
    </aside>
  </div>
</section>

<section class="section section--paper section--tight">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">Related lending</p>
      <h2>Often structured alongside.</h2>
    </div>
    <div class="cards">{related}</div>
  </div>
</section>

{closing()}'''
    page(s["slug"], seo_title(s.get("title") or TITLES[s["slug"]]), s["meta"], top, body,
         extra_head="\n".join([crumbs_ld(crumbs, s["slug"]), service_ld(s["name"], s["meta"], s["slug"]), faq_ld(s["faqs"])]))


def table_block(spec):
    title, heads, rows, note = spec
    th = "".join(f'<th scope="col">{t(h)}</th>' for h in heads)
    tr = "".join("<tr>" + f'<th scope="row">{t(r[0])}</th>' + "".join(f"<td>{t(c)}</td>" for c in r[1:]) + "</tr>" for r in rows)
    return f'''<div class="block" id="figures">
        <h2>{t(title)}</h2>
        <div class="tablewrap" tabindex="0" role="region" aria-label="{html.escape(title)}"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>
        <p class="meta">{t(note)}</p>
      </div>'''


def article_body(sections, faqs, sources, side, related, related_title, intro=""):
    """Shared layout for the location pages and guides."""
    ids = [re.sub(r"[^a-z0-9]+", "-", h.lower()).strip("-") for h, _ in sections]
    blocks = "".join(f'''<div class="block" id="{i}">
        <h2>{t(h)}</h2>
        <div class="prose">{"".join(f"<p>{t(p)}</p>" for p in ps)}</div>
      </div>''' for i, (h, ps) in zip(ids, sections))
    toc = "".join(f'<li><a href="#{i}">{t(h)}</a></li>' for i, (h, _) in zip(ids, sections))
    return f'''<section class="section">
  <div class="wrap split">
    <div class="stack stack--read">
      {intro}
      {blocks}
      <div class="block" id="questions">
        <h2>Common questions</h2>
        <div class="faq__list">{faq_items(faqs)}</div>
      </div>
      {sources_block(sources)}
    </div>
    <aside class="aside">
      {side}
      <nav class="toc" aria-label="On this page">
        <p class="label">On this page</p>
        <ul>{toc}<li><a href="#questions">Common questions</a></li></ul>
      </nav>
    </aside>
  </div>
</section>

<section class="section section--paper section--tight">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">{t(related_title)}</p>
      <h2>Where to go next.</h2>
    </div>
    <div class="cards">{"".join(any_card(r) for r in related)}</div>
  </div>
</section>

{closing()}'''


def talk_card(title):
    return f'''<div class="sidecard on-dark">
        <p class="label">Speak with a broker</p>
        <h2>{t(title)}</h2>
        <p>A 30-minute consultation by phone or video, with no obligation.</p>
        <a class="tel" href="tel:{TEL}">{PHONE}</a>
        <a class="btn btn--gold btn--block" {BOOK_ATTR}>Book a consultation</a>
        <a class="link" href="contact.html#enquiry">Send an enquiry {ARROW}</a>
      </div>'''


def tool_card(slug):
    c = CALC_BY_SLUG[slug]
    return f'''<a class="toolcard" href="{slug}.html">
        <span class="label">Calculator</span>
        <strong>{t(c["name"])}</strong>
        <span>{t(c["blurb"])}</span>
      </a>'''


REGION = {"mortgage-broker-perth": "Western Australia", "mortgage-broker-adelaide": "South Australia", "mortgage-broker-regional-nsw": "New South Wales"}


def build_location(p):
    crumbs = [("lending.html", "Lending"), (None, p["name"])]
    top = phero(crumbs, HEADINGS[p["slug"]], p["lede"], image=p["slug"])
    intro = f'''<div class="block"><p class="eyebrow">Overview</p><div class="prose" style="font-size:17px">{"".join(f"<p>{t(x)}</p>" for x in p["intro"])}</div></div>'''
    body = article_body(p["sections"], p["faqs"], p["sources"], talk_card("Discuss your position") + tool_card(p["calc"]), p["related"], "Related lending", intro)
    page(p["slug"], seo_title(p["title"]), p["meta"], top, body,
         extra_head="\n".join([crumbs_ld(crumbs, p["slug"]), service_ld("Mortgage broking", p["meta"], p["slug"], REGION[p["slug"]]), faq_ld(p["faqs"])]))


def in_short(g):
    pts = "".join(f"<li>{t(x)}</li>" for x in IN_SHORT[g["slug"]])
    return f'''<div class="readbar" aria-hidden="true"></div>
      <div class="block short">
        <h2>In short</h2>
        <ul class="ticks">{pts}</ul>
        <p class="meta">Published by <a href="about.html">Fortress Finances</a>. Updated <time datetime="{UPDATED}">{CHECKED}</time>. General information only.</p>
      </div>'''


def build_guides():
    crumbs = [(None, "Guides")]
    top = phero(crumbs, "Home loan and lending guides.", "Short, plain guides to the parts of a loan that are easiest to misread.", actions=False, image="guides")
    body = f'''<section class="section">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">Guides</p>
      <h2>Read before you sign.</h2>
      {STITCH}
    </div>
    <div class="cards">{"".join(guide_card(g) for g in GUIDES)}</div>
    <p class="meta" style="margin-top:22px">General information only. It does not take your objectives, financial situation or needs into account.</p>
  </div>
</section>

{closing()}'''
    page("guides", "Home Loan and Lending Guides | Fortress Finances",
         "Plain guides to home, investment, construction and SMSF lending: borrowing rules, mortgage insurance, progress payments and the cost of refinancing.",
         top, body, extra_head=crumbs_ld(crumbs, "guides"))
    for g in GUIDES:
        crumbs = [("guides.html", "Guides"), (None, g["name"])]
        top = phero(crumbs, HEADINGS.get(g["slug"], g["name"]), g["lede"], actions=False, image=g["image"])
        body = article_body(g["sections"], g["faqs"], g.get("sources"), talk_card("Apply this to your own position"), g["related"], "Related", in_short(g))
        article = jsonld({"@context": "https://schema.org", "@type": "Article", "headline": g["title"], "description": g["meta"],
                          "mainEntityOfPage": f"{SITE}/{g['slug']}.html", "image": f"{SITE}/assets/og/{g['slug']}.jpg",
                          "datePublished": UPDATED, "dateModified": UPDATED, "inLanguage": "en-AU",
                          "author": {"@type": "Organization", "@id": ORG_ID, "name": "Fortress Finances", "url": SITE + "/"},
                          "publisher": {"@type": "Organization", "@id": ORG_ID, "name": "Fortress Finances", "logo": {"@type": "ImageObject", "url": SITE + "/assets/apple-touch-icon.png"}}})
        page(g["slug"], seo_title(g["title"]), g["meta"], top, body, current="guides.html",
             extra_head="\n".join([crumbs_ld(crumbs, g["slug"]), article, faq_ld(g["faqs"])]))


def build_approach():
    crumbs = [(None, "Approach")]
    top = phero(crumbs, "How our mortgage broking works.", "Four stages, each documented, so you know what has been recommended and why.")
    rows = "".join(f'''<li>
        <span class="label">Stage {i:02d}</span>
        <div><h3>{t(n)}</h3>{STITCH}<p>{t(detail)}</p></div>
        <div><p class="label">What you receive</p><p>{t(get)}</p></div>
      </li>''' for i, (n, _, detail, get) in enumerate(STEPS, start=1))
    paid = FAQ_GROUPS[0][1][0][1]
    begin = ["Identification for each borrower", "Recent payslips, or tax returns and financial statements if self-employed",
             "Statements for existing loans and other debts", "A summary of what you own and what you owe",
             "Trust deeds and company documents, where an entity is involved", "The contract of sale, if you have one"]
    body = f'''<section class="section">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">The four stages</p>
      <h2>From first conversation to settled facility.</h2>
      {STITCH}
    </div>
    <ol class="steps steps--long">
      {rows}
    </ol>
    {BID_NOTE}
  </div>
</section>

<section class="section section--paper">
  <div class="wrap split">
    <div class="stack">
      <div class="block">
        <h2>How we are paid</h2>
        <div class="prose"><p>{t(paid)}</p><p>Our <a href="credit-guide.html">Credit Guide</a> sets this out in full.</p></div>
      </div>
      <div class="block">
        <h2>What we need to begin</h2>
        <ul class="checks">{"".join(f"<li>{t(x)}</li>" for x in begin)}</ul>
      </div>
      <div class="block">
        <h2>Working with your advisers</h2>
        <div class="prose"><p>Lending structure affects tax, asset protection and, for a super fund, compliance. We do not advise on those matters. We work alongside your accountant, solicitor and licensed financial adviser so the lending fits the structure they recommend.</p></div>
      </div>
    </div>
    <aside class="aside">
      <div class="sidecard on-dark">
        <p class="label">Speak with a broker</p>
        <h2>Start with stage one</h2>
        <p>A 30-minute consultation by phone or video, with no obligation.</p>
        <a class="tel" href="tel:{TEL}">{PHONE}</a>
        <a class="btn btn--gold btn--block" {BOOK_ATTR}>Book a consultation</a>
      </div>
    </aside>
  </div>
</section>

{closing()}'''
    page("approach", "How Our Mortgage Broking Works | Fortress Finances",
         "How Fortress Finances works: position, structure, application, settlement and review, with every recommendation documented.",
         top, body, extra_head=crumbs_ld(crumbs, "approach"))


def calc_card(c):
    tags = "".join(f"<li>{t(x)}</li>" for x in c["tags"])
    return f'''<a class="card" href="{c["slug"]}.html">
        <h3>{t(c["name"])}</h3>
        <p>{t(c["blurb"])}</p>
        <ul class="tags">{tags}</ul>
        <span class="card__go">Open {ARROW}</span>
      </a>'''


def build_calculators():
    """The calculators page (a card for each one), then a page for each calculator."""
    crumbs = [(None, "Calculators")]
    top = phero(crumbs, "Home loan and property calculators.", "Ten calculators for an early view of your position. Each states its assumptions, and none replaces a lender's assessment.", actions=False)
    sections = ""
    for n, (gid, title, sub) in enumerate(GROUPS):
        group = [c for c in CALCS if c["group"] == gid]
        cols = " cards--4" if len(group) == 4 else ""
        sections += f'''<section class="section{" section--paper" if n % 2 else ""}">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">{t(title)}</p>
      <h2>{t(sub)}</h2>
      {STITCH}
    </div>
    <div class="cards{cols}">
      {"".join(calc_card(c) for c in group)}
    </div>
  </div>
</section>

'''
    body = sections + f'''<section class="section section--tight">
  <div class="wrap">
    <p class="meta">{CALC_TERMS_GEN[3:-4]}</p>
  </div>
</section>

{closing()}'''
    page("calculators", "Home Loan and Property Calculators | Fortress Finances",
         "Ten calculators from Fortress Finances: borrowing power, stamp duty, repayments, refinancing, equity, investment, construction, asset and commercial lending.",
         top, body, extra_head=crumbs_ld(crumbs, "calculators"))

    for c in CALCS:
        crumbs = [("calculators.html", "Calculators"), (None, c["name"])]
        top = phero(crumbs, CALC_TITLES[c["slug"]].split(":")[0].split(" by ")[0].capitalize(), c["h1"] + " " + c["lede"], actions=False)
        if c["slug"] == "equity-calculator":
            panel, terms, scripts = f'<div class="calc__panel" style="margin-top:0">{calc_equity()}</div>', CALC_TERMS_GEN + CALC_TERMS_EQ, ""
        elif c["slug"] == "repayment-calculator":
            panel, terms, scripts = f'<div class="calc__panel" style="margin-top:0">{calc_repay()}</div>', CALC_TERMS_GEN + CALC_TERMS_RP, ""
        else:
            panel, terms = c["html"], CALC_TERMS_GEN + "".join(f"<p>{x}</p>" for x in c["terms"])
            scripts = f'\n<script src="js/calc.js?v={V}" defer></script>'
        others = "".join(f'<li><a class="link" href="{o["slug"]}.html">{t(o["name"])}</a></li>' for o in CALCS if o is not c)
        notes, links = EXPLAIN[c["slug"]]
        explain = "".join(f'''<div class="block"><h2>{t(h)}</h2><div class="prose">{"".join(f"<p>{t(x)}</p>" for x in ps)}</div></div>''' for h, ps in notes)
        body = f'''<section class="section calc on-dark" style="padding-top:clamp(40px,5vw,64px)">
  <div class="wrap">
    {panel}
    <div class="calc__terms">{terms}</div>
  </div>
</section>

<section class="section" aria-label="How to read the result">
  <div class="wrap">
    <div class="explain">{explain}</div>
    <div class="cards">{"".join(any_card(x) for x in links)}</div>
  </div>
</section>

<section class="section section--paper section--tight">
  <div class="wrap">
    <p class="eyebrow">Other calculators</p>
    <ul class="toollinks">{others}</ul>
  </div>
</section>

{closing()}'''
        page(c["slug"], seo_title(CALC_TITLES[c["slug"]]), c["meta"], top, body, current="calculators.html",
             extra_head=crumbs_ld(crumbs, c["slug"]), scripts=scripts)


def build_about():
    crumbs = [(None, "About")]
    top = phero(crumbs, "About Fortress Finances.", "Built once. Built well. For clients operating at the limit of conventional lending, finance is an architectural problem. Capital must be structured. Risk must be positioned. Time must be respected.", image="about")
    values = "".join(f'<div><dt><img src="assets/submark.svg" width="30" height="30" alt="">{t(a)}</dt><dd>{t(b)}</dd></div>' for a, b in VALUES)
    body = f'''<section class="section">
  <div class="wrap">
    <div class="about">
      <div>
        <div class="head">
          <p class="eyebrow">The firm</p>
          <h2>A brokerage for lending that needs structure.</h2>
          {STITCH}
        </div>
        <div class="prose" style="margin-top:26px">
          <p>Fortress Finances was founded for clients whose requirements outgrew the volume broker: SMSF acquisitions, construction facilities, multi-entity portfolios and cross-collateralised security. That work calls for a partner who can read a balance sheet and an architect&rsquo;s drawings with equal fluency.</p>
          <p>We apply institutional-grade analysis to a single client&rsquo;s position, with intent. The same discipline applies whether the brief is a first home, a refinance or a ten-property portfolio.</p>
          <p>We arrange lending across a panel of bank, non-bank and private lenders, and we work alongside your accountant, solicitor and financial adviser.</p>
        </div>
      </div>
      {principal_card()}
    </div>
    <dl class="values">{values}</dl>
  </div>
</section>

<section class="section section--paper">
  <div class="wrap split">
    <div class="block">
      <div class="head">
        <p class="eyebrow">Licensing</p>
        <h2>Who authorises us.</h2>
        {STITCH}
      </div>
      <dl class="rows">
        <div><dt>Company</dt><dd>{ENTITY}, ABN {ABN}</dd></div>
        <div><dt>Credit representative</dt><dd>Credit Representative {CRN}, authorised under Australian Credit Licence {ACL}</dd></div>
        <div><dt>Licensee</dt><dd>{LICENSEE}</dd></div>
        <div><dt>Dispute resolution</dt><dd>Member of the Australian Financial Complaints Authority. See <a class="textlink" href="complaints.html">Complaints</a>.</dd></div>
        <div><dt>Disclosure</dt><dd>Our <a class="textlink" href="credit-guide.html">Credit Guide</a> sets out our commissions, our lenders and how we handle complaints.</dd></div>
      </dl>
    </div>
    <aside class="aside">
      <div class="sidecard on-dark">
        <p class="label">Office</p>
        <h2>{ADDR1}</h2>
        <p>{ADDR2}<br>{HOURS}</p>
        <a class="tel" href="tel:{TEL}">{PHONE}</a>
        <a class="btn btn--gold btn--block" {BOOK_ATTR}>Book a consultation</a>
      </div>
    </aside>
  </div>
</section>

{closing()}'''
    page("about", "About Our Sydney Mortgage Brokerage | Fortress Finances",
         "Fortress Finances is a Sydney mortgage brokerage led by Evan Misra, founded for lending that needs structure: SMSF, construction and multi-entity portfolios.",
         top, body, extra_head=crumbs_ld(crumbs, "about") + "\n" + jsonld(PERSON))


PERSON = {"@context": "https://schema.org", "@type": "Person", "@id": SITE + "/about.html#evan-misra", "name": "Evan Misra", "jobTitle": "Managing Director",
          "url": SITE + "/about.html", "worksFor": {"@id": ORG_ID}, "alumniOf": {"@type": "CollegeOrUniversity", "name": "University of Sydney"}}


def build_faq():
    crumbs = [(None, "Questions")]
    top = phero(crumbs, "Mortgage broker questions, answered.", "How we are paid, which lenders we use, what we need from you and how long it takes.", actions=False)
    groups = "".join(f'<div class="faq__group"><h2>{t(g)}</h2><div class="faq__list">{faq_items(items)}</div></div>' for g, items in FAQ_GROUPS)
    body = f'''<section class="section">
  <div class="wrap split">
    <div>{groups}</div>
    <aside class="aside">
      <div class="sidecard on-dark">
        <p class="label">Speak with a broker</p>
        <h2>A question not covered here?</h2>
        <p>Ask us directly. We reply within one business day.</p>
        <a class="tel" href="tel:{TEL}">{PHONE}</a>
        <a class="btn btn--gold btn--block" href="contact.html#enquiry">Send an enquiry</a>
      </div>
    </aside>
  </div>
</section>

{closing()}'''
    allq = [qa for _, items in FAQ_GROUPS for qa in items]
    page("faq", "Mortgage Broker Questions and Answers | Fortress Finances",
         "Answers to common questions about working with Fortress Finances: how we are paid, our lender panel, documents, timeframes and credit files.",
         top, body, extra_head=crumbs_ld(crumbs, "faq") + "\n" + faq_ld(allq))


def build_contact():
    crumbs = [(None, "Contact")]
    top = phero(crumbs, "Contact our Sydney mortgage brokers.", "Tell us what you are looking to finance. We reply within one business day, and the first consultation carries no obligation.", actions=False)
    opts = "".join(f"<option>{t(s['enquiry'])}</option>" for s in SERVICES)
    body = f'''<section class="section">
  <div class="wrap contact__grid">
    <div>
      <div class="head">
        <p class="eyebrow">Contact</p>
        <h2>Speak with a broker.</h2>
        {STITCH}
      </div>
      <dl class="details" style="margin-top:32px">
        <div><dt class="label">Telephone</dt><dd><a href="tel:{TEL}">{PHONE}</a></dd></div>
        <div><dt class="label">Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
        <div><dt class="label">Office</dt><dd>{ADDR1}<br>{ADDR2}</dd></div>
        <div><dt class="label">Hours</dt><dd>{HOURS}</dd></div>
      </dl>
      <div class="actions" style="margin-top:32px">
        <a class="btn btn--line" {BOOK_ATTR}>Book a 30-minute consultation {ARROW}</a>
      </div>
    </div>

    <form class="form" id="enquiry" action="{FORM_ACTION}" method="POST" novalidate>
      <input type="hidden" name="access_key" value="{FORM_KEY}">
      <input type="hidden" name="from_name" value="Fortress Finances website">
      <input type="hidden" name="subject" value="Website enquiry">
      <input class="hp" type="checkbox" name="botcheck" tabindex="-1" autocomplete="off" aria-hidden="true">
      <div class="field">
        <label for="f-name">Full name</label>
        <input id="f-name" name="name" type="text" autocomplete="name" required>
      </div>
      <div class="field">
        <label for="f-phone">Phone</label>
        <input id="f-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" required>
      </div>
      <div class="field field--full">
        <label for="f-email">Email</label>
        <input id="f-email" name="email" type="email" autocomplete="email" required>
      </div>
      <div class="field">
        <label for="f-type">Type of lending</label>
        <select id="f-type" name="lending_type">
          <option value="">Select one</option>
          {opts}
          <option>Something else</option>
        </select>
      </div>
      <div class="field">
        <label for="f-amount">Approximate amount</label>
        <select id="f-amount" name="approximate_amount">
          <option value="">Select one</option>
          <option>Under $500,000</option>
          <option>$500,000 to $1 million</option>
          <option>$1 million to $2 million</option>
          <option>$2 million to $5 million</option>
          <option>Over $5 million</option>
          <option>Not sure yet</option>
        </select>
      </div>
      <div class="field field--full">
        <label for="f-message">What are you looking to finance?</label>
        <textarea id="f-message" name="message" rows="5"></textarea>
      </div>
      <label class="check field--full" for="f-consent">
        <input id="f-consent" name="consent" type="checkbox" value="Agreed" required>
        <span>I agree to be contacted about this enquiry and have read the collection notice below.</span>
      </label>
      <p class="collect field--full">{ENTITY} collects this information to respond to your enquiry and, if you proceed, to provide credit assistance. We may share it with lenders, our licensee {LICENSEE} and service providers involved in your application. Our <a href="privacy-policy.html">Privacy Policy</a> explains how to access or correct your information.</p>
      <div class="form__foot field--full">
        <button class="btn" type="submit" id="f-submit">Send enquiry</button>
        <p class="status" id="f-status" role="status" aria-live="polite"></p>
      </div>
    </form>
  </div>
</section>'''
    page("contact", "Contact Our Sydney Mortgage Brokers | Fortress Finances",
         f"Call {PHONE}, email {EMAIL} or send an enquiry to Fortress Finances, Sydney mortgage brokers. We reply within one business day.",
         top, body, extra_head=crumbs_ld(crumbs, "contact"))


def build_book():
    crumbs = [(None, "Book a consultation")]
    top = phero(crumbs, "Book a consultation.", "Choose a time that suits you. Thirty minutes by phone or video, with no obligation.", actions=False)
    expect = ["A conversation about what you are looking to finance", "An early view of how lenders would read your position", "A checklist of what we need from you to proceed"]
    body = f'''<section class="section">
  <div class="wrap bookpage">
    <div class="block">
      <div class="head">
        <p class="eyebrow">What to expect</p>
        <h2>Thirty minutes, with your broker.</h2>
        {STITCH}
      </div>
      <ul class="checks" style="grid-template-columns:minmax(0,1fr)">{"".join(f"<li>{t(x)}</li>" for x in expect)}</ul>
      <dl class="details">
        <div><dt class="label">Telephone</dt><dd><a href="tel:{TEL}">{PHONE}</a></dd></div>
        <div><dt class="label">Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
        <div><dt class="label">Hours</dt><dd>{HOURS}</dd></div>
      </dl>
      <p><a class="link" href="contact.html#enquiry">Send a written enquiry instead {ARROW}</a></p>
    </div>
    <div class="bookcard">
      {calendar(page=True)}
    </div>
  </div>
</section>'''
    page("book", "Book a Mortgage Broker Consultation | Fortress Finances",
         "Book a 30-minute consultation with Fortress Finances, Sydney mortgage brokers, by phone or video.",
         top, body, extra_head=crumbs_ld(crumbs, "book"))


def legal_page(slug, title, lede, desc, inner):
    crumbs = [(None, title)]
    top = phero(crumbs, title, lede, actions=False)
    body = f'''<section class="section">
  <div class="wrap">
    <div class="legaldoc">
{inner}
    </div>
  </div>
</section>'''
    page(slug, f"{title} | Fortress Finances", desc, top, body, extra_head=crumbs_ld(crumbs, slug))


def build_legal():
    legal_page("privacy-policy", "Privacy Policy", "How we collect, use, share and protect personal and credit-related information.",
               "The Fortress Finances Privacy Policy: what personal and credit-related information we collect, why, who we share it with and how to access or correct it.", f'''
      <p class="meta">Last updated December {YEAR}</p>
      <p>{ENTITY} ABN {ABN} (we, us) is bound by the Privacy Act 1988 (Cth) and the Australian Privacy Principles. This policy explains how we handle personal and credit-related information.</p>
      <h2>What we collect</h2>
      <ul>
        <li>Identity and contact details, including identification documents.</li>
        <li>Financial information: income, expenses, assets, liabilities and employment.</li>
        <li>Credit-related information, including existing facilities and repayment history.</li>
        <li>Details of the property, the entities involved and your lending objectives.</li>
        <li>Tax file numbers only where a lender requires them and the law permits.</li>
        <li>What you send through this website&rsquo;s enquiry form and booking calendar.</li>
      </ul>
      <h2>How we collect it</h2>
      <p>We collect information from you directly, by form, phone, email and in meetings. With your consent we also collect it from your accountant, employer, lenders and credit reporting bodies.</p>
      <h2>Why we collect it</h2>
      <p>To respond to enquiries, assess your requirements and objectives, provide credit assistance, prepare and lodge applications, verify your identity, meet our legal obligations and manage our relationship with you. We may contact you about our services; you can opt out at any time.</p>
      <h2>Who we share it with</h2>
      <ul>
        <li>Lenders, lenders mortgage insurers and other credit providers you apply to.</li>
        <li>Our licensee, {LICENSEE}, and the systems it provides for lodging applications.</li>
        <li>Valuers, solicitors, conveyancers, accountants and referrers involved in your matter.</li>
        <li>Credit reporting bodies and identity verification services.</li>
        <li>Technology providers who host our data, forms and scheduling, some of whom store information outside Australia.</li>
        <li>Regulators, dispute resolution bodies and others where the law requires it.</li>
      </ul>
      <p>We do not sell personal information.</p>
      <h2>Security and retention</h2>
      <p>We take reasonable steps to protect information from misuse, loss and unauthorised access. We keep records for as long as the law requires, generally seven years after we last act for you, and then destroy or de-identify them.</p>
      <h2>Access, correction and complaints</h2>
      <p>You may ask for access to the information we hold about you, or ask us to correct it, by emailing <a href="mailto:{EMAIL}">{EMAIL}</a>. We respond within 30 days. If you have a privacy complaint, contact us first. If we do not resolve it, you may contact the Office of the Australian Information Commissioner at <a href="https://www.oaic.gov.au" target="_blank" rel="noopener">oaic.gov.au</a> or on 1300 363 992.</p>''')

    legal_page("credit-guide", "Credit Guide", "The document that sets out who we are, how we are paid and how complaints are handled.",
               "How to obtain the Fortress Finances Credit Guide, which sets out our licensee, lenders, commissions and complaints process.", f'''
      <p>Our Credit Guide sets out who we are, the licensee that authorises us, the lenders we most commonly place loans with, the commissions we receive and how complaints are handled.</p>
      <p>We give you the Credit Guide as soon as it becomes apparent that we are likely to provide you with credit assistance.</p>
      <h2>Request a copy</h2>
      <p>To receive a copy now, email <a href="mailto:{EMAIL}?subject=Credit%20Guide%20request">{EMAIL}</a> or call <a href="tel:{TEL}">{PHONE}</a>.</p>
      <h2>Our licensing</h2>
      <p>{t(LICENCE)}</p>''')

    legal_page("complaints", "Complaints", "If we have not met your expectations, tell us. This is how we handle it.",
               "How to make a complaint to Fortress Finances and how to refer it to the Australian Financial Complaints Authority.", f'''
      <h2>1. Contact us</h2>
      <p>Call <a href="tel:{TEL}">{PHONE}</a>, email <a href="mailto:{EMAIL}?subject=Complaint">{EMAIL}</a> or write to us at {ADDR1}, {ADDR2}. Tell us what happened and what outcome you are seeking.</p>
      <h2>2. What we do</h2>
      <p>We acknowledge complaints within one business day and aim to resolve them within 30 days. If we need longer, we tell you why and when to expect a response.</p>
      <h2>3. If you are not satisfied</h2>
      <p>You may refer the matter to the Australian Financial Complaints Authority (AFCA). We are a member. AFCA&rsquo;s service is provided to consumers at no cost.</p>
      <ul>
        <li>Website: <a href="https://www.afca.org.au" target="_blank" rel="noopener">afca.org.au</a></li>
        <li>Telephone: 1800 931 678</li>
        <li>Email: info@afca.org.au</li>
        <li>Post: GPO Box 3, Melbourne VIC 3001</li>
      </ul>
      <p>Time limits apply to complaints made to AFCA, so check its website or call it to confirm when your time expires.</p>''')

    legal_page("website-terms", "Website terms", "The terms on which this website is provided.",
               "Terms of use for the Fortress Finances website, including general information, calculators and liability.", f'''
      <p class="meta">Last updated December {YEAR}</p>
      <p>This website is operated by {ENTITY} ABN {ABN}. By using it you accept these terms.</p>
      <h2>General information</h2>
      <p>The content is general information for illustrative and discussion purposes. It is not credit, financial, tax or legal advice, and it is not an offer of credit. Make your own enquiries before relying on it.</p>
      <h2>Calculators</h2>
      <p>Calculator results are estimates based on the figures you enter and the assumptions stated beside them. They are not quotes or pre-qualifications.</p>
      <h2>Accuracy</h2>
      <p>We take care to keep this website current, but lender policy, rates and regulation change, and we do not warrant that every statement is complete or up to date.</p>
      <h2>Links and third-party services</h2>
      <p>This website links to other websites and embeds a booking calendar provided by Calendly. We are not responsible for their content or their handling of your information.</p>
      <h2>Intellectual property</h2>
      <p>The Fortress Finances name, crest and the content of this website belong to us or our licensors and may not be reproduced without written permission.</p>
      <h2>Liability</h2>
      <p>To the extent the law permits, we exclude liability for loss arising from reliance on this website. Nothing in these terms excludes rights you have under the Australian Consumer Law. These terms are governed by the law of New South Wales.</p>''')


def build_404():
    top = phero([(None, "Page not found")], "That page is not here.", "The address may have changed. The links below will take you where you need to go.", actions=False)
    body = f'''<section class="section">
  <div class="wrap">
    <div class="actions">
      <a class="btn" href="index.html">Go to the home page</a>
      <a class="btn btn--line" href="lending.html">See our lending</a>
      <a class="btn btn--line" href="contact.html">Contact us</a>
    </div>
  </div>
</section>'''
    page("404", "Page not found | Fortress Finances", "Page not found.", top, body, current="404.html", robots="noindex")


def main():
    if "--cards" in sys.argv:
        build_cards()
        return
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "css"))
    os.makedirs(os.path.join(OUT, "js"))
    shutil.copytree(os.path.join(SRC, "assets"), os.path.join(OUT, "assets"))
    shutil.copytree(os.path.join(SRC, "fonts"), os.path.join(OUT, "fonts"))
    shutil.copy(os.path.join(SRC, "site.css"), os.path.join(OUT, "css", "site.css"))
    shutil.copy(os.path.join(SRC, "site.js"), os.path.join(OUT, "js", "site.js"))
    shutil.copy(os.path.join(SRC, "calc.js"), os.path.join(OUT, "js", "calc.js"))
    shutil.copy(os.path.join(SRC, "favicon.ico"), os.path.join(OUT, "favicon.ico"))
    build_home()
    build_lending()
    for s in SERVICES:
        build_service(s)
    for s in SPECIALIST:
        build_service(s)
    for p in LOCATIONS:
        build_location(p)
    build_guides()
    build_approach()
    build_calculators()
    build_about()
    build_faq()
    build_contact()
    build_book()
    build_legal()
    build_404()
    urls = "".join(f"  <url><loc>{SITE}/{'' if p == 'index.html' else (p[:-5] if PRETTY else p)}</loc><lastmod>{UPDATED}</lastmod></url>\n" for p in PAGES)
    with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    with open(os.path.join(OUT, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    if PRETTY:
        with open(os.path.join(OUT, "_headers"), "w") as f:
            f.write(HEADERS)
        with open(os.path.join(OUT, "_redirects"), "w") as f:
            f.write(REDIRECTS)
    print(len(PAGES), "pages ->", os.path.relpath(OUT, ROOT))


if __name__ == "__main__":
    main()
