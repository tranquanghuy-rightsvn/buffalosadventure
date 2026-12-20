"""Inject SEO head block (meta, canonical, OG, JSON-LD) + GTM into every page,
and write robots.txt, sitemap.xml, llms.txt. Idempotent: re-running replaces the block.
Usage: python3 seo.py <html-root>"""
import html as H, json, os, re, sys

ROOT = sys.argv[1]
SITE = "https://buffalosadventures.com"
NAME = "Buffalo's Adventures"
GTM = "GTM-WCN3Q85N"
LASTMOD = "2026-12-18"
LOGO = SITE + "/assets/img/logo.jpg"
B0, B1 = "<!-- SEO:BEGIN -->", "<!-- SEO:END -->"
G0, G1 = "<!-- GTM:BEGIN -->", "<!-- GTM:END -->"

# Duplicate URLs -> canonical primary
DUP = {"/home/": "/", "/tin-30/about-us/": "/about-us/", "/tin-34/contact-us/": "/contact-us/"}
NOINDEX = {"/404.html", "/docs/research/buffalo-home.html"}

DESC = {
    "/": "Hoi An bike tours with local experts: countryside, island, family and e-bike rides, plus cycling trips to My Son, Hue and the Mekong Delta. Book your ride today.",
    "/about-us/": "Buffalo's Adventures is a local tour operator in Hoi An, Vietnam: bike tours, custom trips, family holidays and national parks, led by the team that plans them.",
    "/contact-us/": "Plan your Hoi An bike tour with Buffalo's Adventures. Send an enquiry, email info@buffalosadventures.com or WhatsApp +84 854 645 129 for a fast, free quote.",
    "/photos/": "See photos from our Vietnam bike tours: Hoi An countryside and islands, My Son, Hai Van Pass, Hue, the Mekong Delta and national park trekking adventures.",
    "/testimonials/": "Read reviews of Buffalo's Adventures Hoi An bike tours from real travellers on Tripadvisor: friendly local guides, quality bikes and safe countryside routes.",
    "/tin-28/our-bicycle/": "Ride quality bikes in Hoi An: TREK, GIANT and ASAMA mountain bikes, comfy town bikes and e-bikes, cleaned, tuned and checked by our full-time mechanics.",
    "/tin-29/our-team/": "Meet our professionally trained local cycling and trekking guides in Hoi An, Hue and the Mekong Delta, who tailor every tour to your pace, interests and budget.",
    "/tin-31/bike-hire/": "Mountain bike hire in Hoi An: TREK and GIANT bikes fitted to your height, serviced by full-time mechanics, with toolkit, pump and spare tube. Book today.",
    "/tin-35/family-cycling/": "Family bike tours in Hoi An for kids of all ages: quiet routes away from traffic, children's bikes, baby seats and child helmets. Safe and fun for all.",
    "/tin-36/hoi-an-e-bike-/": "Hoi An e-bike tours: ride the countryside, My Son, Hai Van Pass, Lang Co and Hue with ease on quality electric bikes with a local guide. No pro fitness needed.",
    "/tour-options/join-in-group-tours/": "Join a small-group bike tour in Hoi An with fellow travellers and a friendly local guide. Half-day, full-day and multi-day rides at the best local price.",
    "/tour-options/private-tours/": "Private bike tours in Vietnam with your own local guide and a route built for your group. Tailor-made cycling from Hoi An to My Son, Hue and the Mekong Delta.",
    "/tour-options/self-guided-tours/": "Self-guided cycling in Hoi An: quality rental bikes, route tips and local support from Buffalo's Adventures, then explore the countryside at your own pace.",
    "/tour-options/solo-tours/": "Solo bike tours in Hoi An: a one-to-one ride with your own local guide at your own speed, or join a small group and meet fellow travellers. Book with us.",
    "/tour-xem-7/hoi-an-countryside--island-discovery/": "Half-day Hoi An countryside bike tour to rural islands: charming villages, rice fields, local food and no tourist crowds. Small group from 36 USD per person.",
    "/tour-xem-10/hoi-an---hue-cycling/": "Cycle from Hoi An to Hue in one day over the Hai Van Pass, with Lang Co seafood lunch and coastal views. Challenging 45–98 km ride from 126 USD per person.",
    "/tour-xem-30/mekong-deltaexperience--/": "3-day Mekong Delta cycling tour from Saigon: ride rice paddies and canal paths, take sampan trips and stay in a homestay on Binh Hoa Phuoc island. Ask for a price.",
    "/tour-xem-36/hoi-an-beyond-the-ordinary/": "Full-day Hoi An bike tour: about 65 km of quiet village roads, country lanes and trails off the tourist trail, with lunch at a local restaurant. From 65 USD.",
    "/tour-xem-38/hoi-an-lang-co-hue-cycling-/": "2-day Hoi An to Hue cycling tour via Marble Mountains, Hai Van Pass and Lang Co: mountain roads, beaches, rivers and farms with support van. From 296 USD.",
    "/tour-xem-40/hoi-an-morning-family-bike-tour/": "Hoi An morning family bike tour: hotel pickup, a boat to a quiet island and easy rides past rice fields and villages, away from traffic. Kids welcome, 38 USD.",
    "/tour-xem-41/my-son-sanctuary-by-bike/": "Cycle from Hoi An to My Son Sanctuary, a UNESCO World Heritage site, on 22–42 km of quiet village roads. Guide, lunch, tickets and support van, from 80 USD.",
    "/tour-xem-50/hoi-an-countryside--sunset-/": "Hoi An afternoon bike tour through countryside and villages, then riverside dinner at sunset and a lantern boat cruise on the Thu Bon River. From 42 USD.",
    "/tour-xem-66/hoi-an-afternoon-family-bike-tour/": "Easy afternoon family bike tour in Hoi An for young children: green rice fields, quiet villages and farm animals, far from busy streets. From 20 USD per person.",
    "/tour-xem-67/hue-e-bike-tour/": "2-day Hue to Hoi An e-bike tour: Lang Co lagoon, the Hai Van Pass made easy, An Bang beach swim and a sunset boat ride on the Thu Bon River. 316 USD per person.",
    "/tour-xem-68/hoi-an-bicycle--basket-boat-/": "Half-day Hoi An bike tour and basket boat ride in Cam Thanh coconut village: easy cycling, real local life and a Thu Bon River boat trip. 38 USD per person.",
    "/tour-xem-69/hoi-an-mountain-bike-ride/": "Hoi An mountain bike tour on 34–47 km of flat village roads and dirt trails, with lunch and an optional Thu Bon River boat trip back. Small group, 65 USD.",
    "/blog/": "Hoi An cycling stories, travel tips and route notes from Buffalo's Adventures: what to see, when to ride and how to plan a bike tour in Central Vietnam.",
    "/404.html": "Page not found on Buffalo's Adventures.",
}
_home = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
for _u, _d in re.findall(r'<h3 class="tour__title"><a href="([^"]+)">.*?</h3>\s*<p class="tour__desc">(.*?)</p>', _home, re.S):
    DESC.setdefault(_u, H.unescape(_d))
CRUMB_PARENT = {  # url prefix -> (name, url) for the middle breadcrumb
    "/tour-xem-": ("Tours", "/#tours"),
    "/tour-options/": ("Tour Options", "/#styles"),
    "/blog/": ("Blog", "/blog/"),
}


def url_of(rel):
    rel = "/" + rel.replace(os.sep, "/")
    return rel[:-len("index.html")] if rel.endswith("/index.html") else rel


def text(s):
    return H.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def clip(s, n=158):
    s = re.sub(r"\s+", " ", s).strip().strip("“”\"")
    if len(s) <= n:
        return s
    return s[:n].rsplit(" ", 1)[0].rstrip(",.;:!-–") + "…"


def first(pat, src):
    m = re.search(pat, src, re.S)
    return m.group(1) if m else None


def absu(u):
    return u if u.startswith("http") else SITE + u


def tag(attr, key, val):
    return f'<meta {attr}="{key}" content="{H.escape(val, quote=True)}">'


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"


ORG = {
    "@type": "TravelAgency", "@id": SITE + "/#organization", "name": NAME,
    "url": SITE + "/", "logo": LOGO, "image": LOGO,
    "email": "info@buffalosadventures.com", "telephone": "+84854645129",
    "address": {"@type": "PostalAddress", "streetAddress": "21DH", "addressLocality": "Hoi An",
                "addressRegion": "Quang Nam", "addressCountry": "VN"},
    "areaServed": ["Hoi An", "Hue", "Da Nang", "My Son", "Mekong Delta", "Vietnam"],
    "description": DESC["/"], "priceRange": "$$",
    "sameAs": ["https://wa.me/84854645129"],
}


def tour_ld(src, url, title, desc, img):
    price = text(first(r'class="book__price">(.*?)</p>', src) or "")
    dur = text(first(r'class="phero__sub">(.*?)</p>', src) or "")
    trip = {"@type": "TouristTrip", "@id": SITE + url + "#trip", "name": title, "description": desc,
            "url": SITE + url, "image": img, "touristType": ["Cyclists", "Families", "Adventure travellers"],
            "provider": {"@id": SITE + "/#organization"}}
    m = re.search(r"(\d+)\s*USD", price)
    if m:
        trip["offers"] = {"@type": "Offer", "price": m.group(1), "priceCurrency": "USD",
                          "availability": "https://schema.org/InStock", "url": SITE + url,
                          "description": price}
    if dur:
        trip["additionalProperty"] = {"@type": "PropertyValue", "name": "Duration", "value": dur}
    return trip


def build(rel, src):
    url = url_of(rel)
    canon_path = DUP.get(url, url)
    canon = SITE + canon_path
    raw_title = first(r"<title>(.*?)</title>", src) or NAME
    title = text(raw_title)
    page_name = text(first(r'class="(?:phero|hero)__title">(.*?)</h1>', src) or re.split(r' [-|] ' + re.escape(NAME), title)[0])
    is_tour = url.startswith("/tour-xem-")
    desc = DESC.get(canon_path)
    if not desc and is_tour:
        desc = text(first(r'<main>.*?<h2 class="prose__h">.*?</h2>\s*<p>(.*?)</p>', src) or "")
    desc = clip(desc or title)
    img = first(r'class="(?:phero|hero)__bg" src="([^"]+)"', src)
    img = absu(img) if img else LOGO
    noindex = url in NOINDEX

    out = [B0,
           tag("name", "description", desc),
           tag("name", "robots", "noindex, follow" if noindex else
               "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1"),
           tag("name", "author", NAME),
           tag("name", "theme-color", "#3f6e0c")]
    if not noindex:
        out.append(f'<link rel="canonical" href="{canon}">')
        out.append(f'<link rel="alternate" hreflang="en" href="{canon}">')
        out.append(f'<link rel="alternate" hreflang="x-default" href="{canon}">')
    out += [tag("property", "og:type", "website" if canon_path == "/" else "article"),
            tag("property", "og:site_name", NAME),
            tag("property", "og:locale", "en_US"),
            tag("property", "og:title", title),
            tag("property", "og:description", desc),
            tag("property", "og:url", canon),
            tag("property", "og:image", img),
            tag("property", "og:image:alt", page_name),
            tag("name", "twitter:card", "summary_large_image"),
            tag("name", "twitter:title", title),
            tag("name", "twitter:description", desc),
            tag("name", "twitter:image", img),
            tag("name", "geo.region", "VN-QNA"),
            tag("name", "geo.placename", "Hoi An"),
            '<link rel="alternate" type="text/plain" title="LLM summary" href="/llms.txt">']

    if not noindex:
        graph = [ORG, {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": NAME,
                       "inLanguage": "en", "publisher": {"@id": SITE + "/#organization"}}]
        page = {"@type": "WebPage", "@id": canon + "#webpage", "url": canon, "name": title,
                "description": desc, "inLanguage": "en", "isPartOf": {"@id": SITE + "/#website"},
                "primaryImageOfPage": {"@type": "ImageObject", "url": img}}
        if canon_path == "/contact-us/":
            page["@type"] = "ContactPage"
        elif canon_path in ("/about-us/", "/tin-29/our-team/"):
            page["@type"] = "AboutPage"
        elif canon_path == "/photos/":
            page["@type"] = "CollectionPage"
        if canon_path != "/":
            crumbs = [("Home", "/")]
            for pre, mid in CRUMB_PARENT.items():
                if canon_path.startswith(pre) and canon_path != mid[1]:
                    crumbs.append(mid)
            crumbs.append((page_name, canon_path))
            page["breadcrumb"] = {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u}
                for i, (n, u) in enumerate(crumbs)]}
        else:
            items = re.findall(r'<h3 class="tour__title"><a href="([^"]+)">(.*?)</a>', src)
            page["mainEntity"] = {"@type": "ItemList", "name": "Our Tours", "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": SITE + u, "name": text(n)}
                for i, (u, n) in enumerate(items)]}
        graph.append(page)
        if is_tour:
            trip = tour_ld(src, canon_path, page_name, desc, img)
            page["mainEntity"] = {"@id": trip["@id"]}
            graph.append(trip)
        out.append(ld({"@context": "https://schema.org", "@graph": graph}))
    out.append(B1)
    return "\n  ".join(out), noindex, canon_path, title, desc


GTM_HEAD = f"""{G0}
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    dataLayer.push({{'gtm.start': new Date().getTime(), event: 'gtm.js'}});
  </script>
  <script async src="https://www.googletagmanager.com/gtm.js?id={GTM}"></script>
  {G1}"""
GTM_BODY = (f'{G0}<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM}" '
            f'height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>{G1}')

pages = []
for dp, _, fs in os.walk(ROOT):
    if os.path.relpath(dp, ROOT).split(os.sep)[0] in ("admin", "vendor"):
        continue  # CMS admin shell (noindex, hand-written) + TinyMCE
    for f in fs:
        if f.endswith(".html"):
            pages.append(os.path.relpath(os.path.join(dp, f), ROOT))

info = []
for rel in sorted(pages):
    p = os.path.join(ROOT, rel)
    src = open(p, encoding="utf-8", newline="").read()
    src = re.sub(r"\s*" + re.escape(B0) + r".*?" + re.escape(B1), "", src, flags=re.S)
    src = re.sub(r"\s*" + re.escape(G0) + r".*?" + re.escape(G1), "", src, flags=re.S)
    block, noindex, canon_path, title, desc = build(rel, src)
    if rel.startswith("docs/"):
        # research snapshot of the old site: drop its stale robots/canonical, mark noindex
        src = re.sub(r'\s*<meta name="robots"[^>]*>', "", src)
        src = re.sub(r'\s*<link rel="canonical"[^>]*>', "", src)
        src = src.replace("</head>", "\n" + B0 + '<meta name="robots" content="noindex, nofollow">' + B1 + "\n</head>", 1)
    else:
        # head: GTM as high as possible, SEO block right after <title>
        src = re.sub(r"(<meta charset=\"utf-8\">)", r"\1\n  " + GTM_HEAD.replace("\\", "\\\\"), src, count=1)
        src = re.sub(r"(</title>)", lambda m: m.group(1) + "\n  " + block, src, count=1)
        src = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + GTM_BODY, src, count=1)
    open(p, "w", encoding="utf-8", newline="").write(src)
    if not noindex and canon_path == url_of(rel):
        info.append((canon_path, title, desc, src))

# sitemap.xml
def prio(u):
    if u == "/": return "1.0", "weekly"
    if u.startswith("/tour-xem-"): return "0.9", "monthly"
    if u.startswith("/tour-options/") or u in ("/tin-35/family-cycling/", "/tin-36/hoi-an-e-bike-/"): return "0.8", "monthly"
    if u == "/contact-us/": return "0.7", "yearly"
    return "0.6", "monthly"

order = sorted(info, key=lambda x: (-float(prio(x[0])[0]), x[0]))
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
for u, t, d, src in order:
    pr, cf = prio(u)
    img = first(r'class="(?:phero|hero)__bg" src="([^"]+)"', src)
    sm.append(f"  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{LASTMOD}</lastmod>\n    <changefreq>{cf}</changefreq>\n    <priority>{pr}</priority>"
              + (f"\n    <image:image><image:loc>{H.escape(absu(img))}</image:loc></image:image>" if img else "")
              + "\n  </url>")
sm.append("</urlset>\n")
open(os.path.join(ROOT, "sitemap.xml"), "w").write("\n".join(sm))

open(os.path.join(ROOT, "robots.txt"), "w").write(f"""User-agent: *
Allow: /
Disallow: /docs/
Disallow: /server.py
Disallow: /404.html

# AI / LLM crawlers are welcome (see /llms.txt)
User-agent: GPTBot
Allow: /
Disallow: /docs/

User-agent: OAI-SearchBot
Allow: /
Disallow: /docs/

User-agent: ClaudeBot
Allow: /
Disallow: /docs/

User-agent: PerplexityBot
Allow: /
Disallow: /docs/

User-agent: Google-Extended
Allow: /
Disallow: /docs/

Sitemap: {SITE}/sitemap.xml
""")

# llms.txt
def sec(pred):
    return "\n".join(f"- [{re.split(r' [-|] ' + re.escape(NAME), t)[0]}]({SITE}{u}): {d}" for u, t, d, _ in order if pred(u))

tours = []
for u, t, d, src in sorted(info):
    if u.startswith("/tour-xem-"):
        price = text(first(r'class="book__price">(.*?)</p>', src) or "")
        dur = text(first(r'class="phero__sub">(.*?)</p>', src) or "")
        tours.append(f"- [{re.split(r' [-|] ' + re.escape(NAME), t)[0]}]({SITE}{u}): {dur}, {price}. {d}")

open(os.path.join(ROOT, "llms.txt"), "w").write(f"""# {NAME}

> {DESC['/']}

Buffalo's Adventures is based in Hoi An (Quang Nam, Vietnam). The same local team that designs each tour also guides it. Tours run on TREK/GIANT mountain bikes, town bikes and e-bikes, with support vans on longer rides. Children are welcome: kids' bikes, child seats and helmets are available and family rides avoid heavy traffic. Prices are in USD per person and fall as group size grows; itineraries can be customised.

- Address: 21DH, Hoi An, Vietnam
- Email: info@buffalosadventures.com
- WhatsApp / phone: +84 854 645 129
- Booking: send an enquiry via {SITE}/contact-us/ or WhatsApp

## Tours

{chr(10).join(tours)}

## Tour styles

{sec(lambda u: u.startswith('/tour-options/') or u in ('/tin-35/family-cycling/', '/tin-36/hoi-an-e-bike-/'))}

## About

{sec(lambda u: u in ('/', '/about-us/', '/tin-29/our-team/', '/tin-28/our-bicycle/', '/tin-31/bike-hire/', '/testimonials/', '/contact-us/'))}

## Optional

{sec(lambda u: u == '/photos/' or u.startswith('/blog/'))}
- [Sitemap]({SITE}/sitemap.xml)
""")
print(len(pages), "pages processed;", len(info), "URLs in sitemap")
