"""
Lumesova website builder, turns tools/pages/*.html fragments into the final static site.

Run from anywhere:   python tools/build.py
Output: index.html, <page>/index.html, 404.html, sitemap.xml, robots.txt, site.webmanifest

Edit business details in SITE below, page content in tools/pages/, styles in assets/css/style.css.
No dependencies, plain Python 3.8+.
"""
import datetime
import hashlib
import html
import json
import urllib.parse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "tools" / "pages"

# ---------------------------------------------------------------------------
# Business details, UPDATE THESE (see GUIDE.md). Used on every page + in SEO schema.
# ---------------------------------------------------------------------------
SITE = {
    "url": "https://lumesova.com",
    "name": "Lumesova Lighting Studio",
    "short": "Lumesova",
    "tagline": "Design. Supply. Illumination.",
    "phone": "+971 54 406 6780",
    "whatsapp": "971544066780",          # digits only, with country code
    "email": "info@lumesova.com",
    "street": "Business Center, Sharjah Publishing City Free Zone",
    "city": "Sharjah",
    "region": "Sharjah",
    "country": "AE",
    "country_name": "United Arab Emirates",
    "geo": None,   # exact map pin (lat, lng) once known; the address is used meanwhile
    "hours": "Mo-Fr 09:00-18:00",
    "hours_human": "Monday to Friday, 9:00 to 18:00",
    "support_human": "24/7 on WhatsApp and phone",
    "areas": ["Dubai", "Abu Dhabi", "Sharjah", "Ras Al Khaimah", "Saudi Arabia", "Qatar", "Oman", "Kuwait", "Bahrain"],
    # Social profiles. These are PLACEHOLDER links (expected handles) shown in the footer and phone menu.
    # When an account is created, paste its real URL here and add its key to "socials_live" so Google
    # also links it to the business. An empty value hides that icon.
    "instagram": "https://www.instagram.com/lumesova",
    "linkedin": "https://www.linkedin.com/company/lumesova",
    "facebook": "https://www.facebook.com/lumesova",
    "pinterest": "https://www.pinterest.com/lumesova",
    "socials_live": [],   # e.g. ["linkedin"] once that page really exists
    "map_query": "Sharjah Publishing City Free Zone, Sharjah",
    "og_default": "/assets/img/og-image.jpg",
}

NAV = [
    ("services", "Services", "Design"),
    ("products", "Products", "Brand & essentials"),
    ("projects", "Inspiration", "Ideas"),
    ("about", "About", "Company"),
    ("contact", "Book a consultation", "Contact"),
]

# ---------------------------------------------------------------------------
ICONS = {
    "arrow": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M4 12h15M13 6l6 6-6 6"/></svg>',
    "whatsapp": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.4-.5c.2-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.2-.7.2-1.3.2-1.4-.1-.2-.3-.3-.6-.4zM12 21.8c-1.8 0-3.5-.5-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4C2.7 15.6 2.2 13.8 2.2 12 2.2 6.6 6.6 2.2 12 2.2c2.6 0 5.1 1 6.9 2.9 1.8 1.8 2.9 4.3 2.9 6.9 0 5.4-4.4 9.8-9.8 9.8zm8.3-18.1C18.1 1.5 15.1.3 12 .3 5.5.3.3 5.5.3 12c0 2.1.5 4.1 1.6 5.9L.2 23.7l6-1.6c1.7.9 3.7 1.4 5.7 1.4 6.5 0 11.7-5.2 11.7-11.7.1-3.1-1.1-6-3.3-8.1z"/></svg>',
    "instagram": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.2c3.2 0 3.6 0 4.8.1 3.3.1 4.8 1.7 4.9 4.9.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 3.2-1.7 4.8-4.9 4.9-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-3.3-.1-4.8-1.7-4.9-4.9C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8C2.4 3.9 3.9 2.4 7.2 2.3 8.4 2.2 8.8 2.2 12 2.2zM12 0C8.7 0 8.3 0 7.1.1 2.7.3.3 2.7.1 7.1 0 8.3 0 8.7 0 12s0 3.7.1 4.9c.2 4.4 2.6 6.8 7 7 1.2.1 1.6.1 4.9.1s3.7 0 4.9-.1c4.4-.2 6.8-2.6 7-7 .1-1.2.1-1.6.1-4.9s0-3.7-.1-4.9c-.2-4.4-2.6-6.8-7-7C15.7 0 15.3 0 12 0zm0 5.8a6.2 6.2 0 1 0 0 12.4 6.2 6.2 0 0 0 0-12.4zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.4-11.8a1.4 1.4 0 1 0 0 2.9 1.4 1.4 0 0 0 0-2.9z"/></svg>',
    "linkedin": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.75h4v11.5H3V9.75zm6.5 0h3.8v1.6h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6.1v5.8h-4v-5.1c0-1.2 0-2.8-1.7-2.8s-2 1.3-2 2.7v5.2h-4V9.75z"/></svg>',
    "pinterest": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 0a12 12 0 0 0-4.4 23.2c-.1-.9-.2-2.4 0-3.4l1.4-6s-.3-.7-.3-1.8c0-1.7 1-2.9 2.2-2.9 1 0 1.5.8 1.5 1.7 0 1-.7 2.6-1 4-.3 1.2.6 2.2 1.8 2.2 2.1 0 3.8-2.2 3.8-5.5 0-2.9-2.1-4.9-5-4.9-3.4 0-5.4 2.6-5.4 5.2 0 1 .4 2.1.9 2.7.1.1.1.2.1.4l-.3 1.4c-.1.2-.2.3-.4.2-1.5-.7-2.4-2.9-2.4-4.6 0-3.8 2.7-7.2 7.9-7.2 4.1 0 7.3 2.9 7.3 6.9 0 4.1-2.6 7.5-6.2 7.5-1.2 0-2.4-.6-2.8-1.4l-.7 2.9c-.3 1-1 2.3-1.5 3.1A12 12 0 1 0 12 0z"/></svg>',
    "quote": '<svg viewBox="0 0 48 36" aria-hidden="true" fill="currentColor"><path d="M0 36V22.3C0 9.9 6.4 2.5 19.2 0l1.9 4.3C14 6.2 10.4 10.1 10.1 16h9.1v20H0zm26.8 0V22.3C26.8 9.9 33.2 2.5 46 0l2 4.3c-7.1 1.9-10.8 5.8-11.1 11.7H46v20H26.8z"/></svg>',
    "facebook": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 22v-8.2h2.8l.4-3.2h-3.2V8.5c0-.9.3-1.6 1.6-1.6h1.7V4.1c-.3 0-1.3-.1-2.5-.1-2.5 0-4.2 1.5-4.2 4.3v2.4H7.3v3.2h2.8V22h3.4z"/></svg>',
    # service icons (line style)
    "plans": '<svg viewBox="0 0 48 48" aria-hidden="true"><rect x="6" y="6" width="36" height="36"/><path d="M6 22h14v20M20 6v10M30 22h12M30 22v8"/><circle cx="13" cy="14" r="2"/><circle cx="36" cy="14" r="2"/><circle cx="36" cy="36" r="2"/></svg>',
    "calc": '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M24 6l-12 16h24z"/><path d="M14 30l-4 12M24 30v12M34 30l4 12"/></svg>',
    "design": '<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="20" r="9"/><path d="M19 32h10M20 36h8M24 4v4M8 20H4M44 20h-4M12.7 8.7l2.8 2.8M35.3 8.7l-2.8 2.8"/></svg>',
    "consult": '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M6 10h36v22H20l-8 7v-7H6z"/><path d="M14 18h20M14 24h12"/></svg>',
    "supply": '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M6 15l18-9 18 9-18 9z"/><path d="M6 15v18l18 9 18-9V15M24 24v18"/></svg>',
    "controls": '<svg viewBox="0 0 48 48" aria-hidden="true"><rect x="10" y="4" width="28" height="40" rx="3"/><circle cx="24" cy="18" r="6"/><path d="M17 32h14M17 37h14"/></svg>',
    "install": '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M28 6l-6 10 10 10 10-6M22 16L6 32l10 10 16-16"/></svg>',
    "care": '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M24 4l16 6v12c0 10-7 18-16 22C15 40 8 32 8 22V10z"/><path d="M17 24l5 5 9-10"/></svg>',
}

SIZES = (480, 800, 1200, 1600, 2200)


def unsplash(photo_id, w, q=72):
    return f"https://images.unsplash.com/photo-{photo_id}?auto=format&fit=crop&w={w}&q={q}"


def render_img(spec):
    """[[img ID | alt | sizes | flags]]  flags: eager, lazyslide, class=..."""
    parts = [p.strip() for p in spec.split("|")]
    pid = parts[0]
    alt = parts[1] if len(parts) > 1 else ""
    sizes = parts[2] if len(parts) > 2 and parts[2] else "100vw"
    flags = parts[3] if len(parts) > 3 else ""
    if pid.startswith("local:"):  # our own photos: assets/img/photos/<name>-<width>.jpg
        name = pid[6:]
        widths = [w for w in SIZES if (ROOT / "assets" / "img" / "photos" / f"{name}-{w}.jpg").exists()]
        if not widths:
            raise SystemExit(f"missing photo files for {name}")
        src = f"/assets/img/photos/{name}-{widths[-1] if widths[-1] <= 1600 else 1600}.jpg"
        srcset = ", ".join(f"/assets/img/photos/{name}-{w}.jpg {w}w" for w in widths)
    elif pid.startswith("/"):  # local image
        src, srcset = pid, ""
    else:
        src = unsplash(pid, 1600)
        srcset = ", ".join(f"{unsplash(pid, w)} {w}w" for w in SIZES)
    a = html.escape(alt, quote=True)
    if "lazyslide" in flags:  # hero slides after the first, loaded by JS
        return f'<img data-src="{src}" data-srcset="{srcset}" sizes="{sizes}" alt="{a}" decoding="async">'
    loading = 'loading="eager" fetchpriority="high"' if "eager" in flags else 'loading="lazy"'
    ss = f' srcset="{srcset}" sizes="{sizes}"' if srcset else ""
    return f'<img src="{src}"{ss} alt="{a}" {loading} decoding="async">'


def file_hash(rel):
    return hashlib.md5((ROOT / rel).read_bytes()).hexdigest()[:10]


def page_url(slug):
    return SITE["url"] + ("/" if not slug else f"/{slug}/")


def org_schema():
    s = SITE
    return {
        "@context": "https://schema.org",
        "@type": ["LocalBusiness", "HomeAndConstructionBusiness"],
        "@id": s["url"] + "/#business",
        "name": s["name"],
        "alternateName": s["short"],
        "description": "Premium lighting design consultancy in Dubai: lighting design, consultancy, smart controls, installation supervision and aftercare, with supply of premium architectural and decorative lighting across the UAE and GCC.",
        "url": s["url"] + "/",
        "logo": s["url"] + "/assets/img/logo-512.png",
        "image": s["url"] + s["og_default"],
        "telephone": s["phone"],
        "email": s["email"],
        "priceRange": "$$$",
        "address": {
            "@type": "PostalAddress",
            **({"streetAddress": s["street"]} if s["street"] else {}),
            "addressLocality": s["city"],
            "addressRegion": s["region"],
            "addressCountry": s["country"],
        },
        **({"geo": {"@type": "GeoCoordinates", "latitude": s["geo"][0], "longitude": s["geo"][1]}} if s.get("geo") else {}),
        "openingHours": s["hours"],
        "contactPoint": {
            "@type": "ContactPoint",
            "telephone": s["phone"],
            "email": s["email"],
            "contactType": "customer support",
            "areaServed": "AE",
            "availableLanguage": ["English"],
        },
        "areaServed": [{"@type": "Place", "name": a} for a in s["areas"]],
        **({"sameAs": socials} if (socials := [s[k] for k in s["socials_live"] if s.get(k)]) else {}),
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": "Lighting design & supply",
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": n}}
                for n in ("Lighting design", "Lighting consultancy", "Decorative lighting supply", "Architectural lighting supply",
                          "Outdoor & landscape lighting", "Lighting control systems", "Installation supervision & commissioning", "Lighting maintenance")
            ],
        },
        "knowsAbout": ["Lighting design", "Architectural lighting", "Decorative lighting", "Lighting controls", "LED lighting", "Facade lighting", "Landscape lighting"],
    }


def website_schema():
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": SITE["url"] + "/#website",
        "url": SITE["url"] + "/",
        "name": SITE["name"],
        "alternateName": ["Lumesova", "lumesova.com"],
        "publisher": {"@id": SITE["url"] + "/#business"},
        "inLanguage": "en",
    }


def breadcrumb_schema(slug, crumb, trail=None):
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": page_url("")}]
    for name, s in (trail or ([[crumb, slug]] if slug else [])):
        items.append({"@type": "ListItem", "position": len(items) + 1, "name": name, "item": page_url(s)})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def head(meta, css_v, js_v):
    slug = meta.get("slug", "")
    title = meta["title"]
    desc = meta["description"]
    canonical = page_url(slug) if not meta.get("noindex") else ""
    og = meta.get("og_image")
    if og and og.startswith("local:"):
        og_url = SITE["url"] + f"/assets/img/photos/{og[6:]}-1200.jpg"
    else:
        og_url = unsplash(og, 1200).replace("&w=1200", "&w=1200&h=630") if og else SITE["url"] + SITE["og_default"]
    schemas = []
    if slug == "":
        schemas += [org_schema(), website_schema()]
    elif not meta.get("noindex"):
        schemas.append(breadcrumb_schema(slug, meta.get("crumb", title), meta.get("crumbs")))
    schemas += meta.get("schema", [])
    ld = "\n".join(
        f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False, separators=(",", ":"))}</script>'
        for s in schemas
    )
    robots = "noindex, follow" if meta.get("noindex") else "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1"
    e = lambda v: html.escape(v, quote=True)
    canon_tag = f'<link rel="canonical" href="{canonical}">\n' if canonical else ""
    return f"""<!doctype html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
{canon_tag}<meta name="theme-color" content="#151412">
<meta name="color-scheme" content="light only">
<meta name="format-detection" content="telephone=no">
<meta name="msvalidate.01" content="FDE87E86DDB63864BD9F72E710543EC4">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(SITE['name'])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical or SITE['url']}">
<meta property="og:image" content="{e(og_url)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="en_AE">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{e(og_url)}">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/img/logo-192.png" type="image/png" sizes="192x192">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400&family=Manrope:wght@400;500;600;700&display=swap">
<link rel="preload" href="/assets/img/logo-mark.svg" as="image" type="image/svg+xml" crossorigin>
<link rel="preload" href="/assets/fonts/isonorm-regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/style.css?v={css_v}">
<script>
(function(d){{d.className+=' js';setTimeout(function(){{if(!window.__lumesova){{d.className=d.className.replace(/\\bjs\\b/,'')+' is-loaded';}}}},3500);}})(document.documentElement);
</script>
<script src="/assets/js/main.js?v={js_v}" defer></script>
{ld}
</head>"""


PRODUCT_CATS = [
    ("Decorative lighting", "decorative"),
    ("Architectural and commercial", "architectural"),
    ("LED strips and profiles", "led"),
    ("Drivers, controls and smart", "controls"),
    ("Outdoor lighting", "outdoor"),
]


def sub_letters(text):
    """Logo subline as single letters, spread by CSS so it spans exactly the width of LUMESOVA."""
    return "".join("<i>&nbsp;</i>" if ch == " " else f"<i>{ch}</i>" for ch in text)


SOCIALS = (("instagram", "Instagram"), ("linkedin", "LinkedIn"), ("facebook", "Facebook"), ("pinterest", "Pinterest"))


def socials_html():
    return "".join(
        f'<a href="{SITE[k]}" target="_blank" rel="noopener me" aria-label="Lumesova on {label}">{ICONS[k]}</a>'
        for k, label in SOCIALS if SITE.get(k)
    )


def mega_menu():
    cols = ""
    for key, title, sub, more in (("brand", "Brand collection", "Established brands", "View all brands"),
                                  ("essentials", "Essentials collection", "Everyday lighting, well chosen", "View all essentials")):
        items = "".join(f'<li><a href="/products/{key}/{c["slug"]}/">{c["name"]}</a></li>' for c in PRODUCTS["categories"])
        cols += (f'<div class="mega__col"><p class="mega__title">{title}</p><p class="mega__sub">{sub}</p>'
                 f'<ul>{items}</ul><a class="mega__all" href="/products/{key}/">{more} {ICONS["arrow"]}</a></div>')
    return f'<div class="mega" id="nav-products">{cols}</div>'


def header(meta):
    slug = meta.get("slug", "")
    light = meta.get("header") == "light"
    cur = ' aria-current="page"'
    def nav_item(s, label):
        if s == "products":
            return (f'<li class="nav__item--menu" data-menu><a class="nav__link" href="/products/"{cur if s == slug else ""}>{label}</a>'
                    f'<button class="nav__toggle" type="button" aria-expanded="false" aria-controls="nav-products" aria-label="Show product collections">'
                    f'<svg viewBox="0 0 12 8" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M1 1.5l5 5 5-5"/></svg></button>\n'
                    f'{mega_menu()}</li>')
        return f'<li><a class="nav__link" href="/{s}/"{cur if s == slug else ""}>{label}</a></li>'
    links = f'<li><a class="nav__link" href="/"{cur if slug == "" else ""}>Home</a></li>\n' + "\n".join(
        nav_item(s, label) for s, label, _ in NAV if s != "contact"
    )
    mobile = "\n".join(
        f'<li><a href="/{s}/"{cur if s == slug else ""}>{label}<small>{sub}</small></a></li>'
        for s, label, sub in NAV
    )
    preloader = ""
    if meta.get("preloader"):
        preloader = '<div class="preloader" aria-hidden="true"><div class="preloader__mark"><span class="logo-mark"></span></div></div>\n'
    return f"""<body>
{preloader}<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header{' site-header--light' if light else ''}">
  <div class="container site-header__inner">
    <a class="brand" href="/" aria-label="{SITE['name']} home">
      <span class="logo-mark" aria-hidden="true"></span><span class="wordmark" aria-hidden="true"><span class="wordmark__name">Lumesova</span><span class="wordmark__sub">{sub_letters("Lighting Studio")}</span></span>
    </a>
    <nav class="nav" aria-label="Main">
      <ul class="nav__list">
{links}
      </ul>
    </nav>
    <a class="btn btn--light header-cta" href="/contact/?interest=Lighting%20design">Book a consultation</a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="mobile-menu" aria-label="Open menu"><span></span><span></span></button>
  </div>
</header>
<div class="mobile-menu" id="mobile-menu" aria-hidden="true">
  <nav aria-label="Mobile">
    <ul class="mobile-menu__list">
<li><a href="/"{cur if slug == "" else ""}>Home<small>Start</small></a></li>
{mobile}
    </ul>
  </nav>
  <div class="mobile-menu__foot">
    <a href="tel:{SITE['phone'].replace(' ', '')}">{SITE['phone']}</a>
    <a href="mailto:{SITE['email']}">{SITE['email']}</a>
    <span>{SITE['city']}, {SITE['country_name']}</span>
    <div class="socials">{socials_html()}</div>
  </div>
</div>
"""


def footer():
    s = SITE
    plinks = "\n".join(f'<li><a href="/products/{k}/">{n}</a></li>' for n, k in (("Brand collection", "brand"), ("Essentials collection", "essentials"))) + "\n" + \
        "\n".join(f'<li><a href="/products/brand/{c["slug"]}/">{c["name"]}</a></li>' for c in PRODUCTS["categories"] if c["key"] in ("decorative", "architectural", "outdoor"))
    socials = socials_html()
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="footer-top">
      <div>
        <a class="footer-brand" href="/" aria-label="{s['name']} home"><span class="logo-mark" aria-hidden="true"></span><span class="wordmark wordmark--lg" aria-hidden="true"><span class="wordmark__name">Lumesova</span><span class="wordmark__sub">{sub_letters("Lighting Studio")}</span></span></a>
        <p class="footer-tagline">{s['tagline']}</p>
        <p class="footer-tag">We design the light, then deliver it. From concept to fixture, Lumesova designs, sources and supplies the exact approved lighting for villas, hotels, workspaces and developments across the UAE.</p>
        {f'<div class="socials footer-socials">{socials}</div>' if socials else ''}
      </div>
      <div class="footer-cols">
        <div class="footer-col">
          <h2>Company</h2>
          <ul>
            <li><a href="/">Home</a></li>
            <li><a href="/services/">Services</a></li>
            <li><a href="/projects/">Inspiration</a></li>
            <li><a href="/about/">About us</a></li>
            <li><a href="/contact/?interest=Lighting%20design">Book a consultation</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <h2>Products</h2>
          <ul>
{plinks}
          </ul>
        </div>
        <div class="footer-col">
          <h2>Contact</h2>
          <ul>
            <li>{address_html()}</li>
            <li><a href="tel:{s['phone'].replace(' ', '')}">{s['phone']}</a></li>
            <li><a href="mailto:{s['email']}">{s['email']}</a></li>
          </ul>
        </div>
      </div>
    </div>
    <div class="footer-bottom">
      <p>&copy; 2026-<span data-year-end>{max(2027, datetime.date.today().year)}</span> {s['name']}. All rights reserved.</p>

    </div>
  </div>
</footer>
<a class="wa-float" href="https://wa.me/{s['whatsapp']}" target="_blank" rel="noopener" aria-label="Chat with us on WhatsApp">{ICONS['whatsapp']}</a>
</body>
</html>
"""


def address_html(sep="<br>"):
    s = SITE
    return (s["street"] + sep if s["street"] else "") + f"{s['city']}, {s['country_name']}"


def substitute(body):
    s = SITE
    repl = {
        "{{PHONE}}": s["phone"],
        "{{PHONE_LINK}}": "tel:" + s["phone"].replace(" ", ""),
        "{{EMAIL}}": s["email"],
        "{{WA}}": s["whatsapp"],
        "{{ADDRESS}}": address_html(", "),
        "{{CITY}}": s["city"],
        "{{COUNTRY}}": s["country_name"],
        "{{HOURS}}": s["hours_human"],
        "{{MAP_QUERY}}": html.escape(s["map_query"].replace(" ", "+")),
        "{{YEAR}}": str(datetime.date.today().year),
    }
    for k, v in repl.items():
        body = body.replace(k, v)
    body = re.sub(r"\[\[icon:(\w+)\]\]", lambda m: ICONS[m.group(1)], body)
    body = re.sub(r"\[\[img ([^\]]+)\]\]", lambda m: render_img(m.group(1)), body)
    return body


# ---------------------------------------------------------------------------
# Product pages, generated from tools/products.json
PRODUCTS = json.loads((ROOT / "tools" / "products.json").read_text(encoding="utf-8"))


def wa_link(text):
    return f"https://wa.me/{SITE['whatsapp']}?text=" + urllib.parse.quote(text)


def product_id(p):
    return "p-" + re.sub(r"[^a-z0-9]+", "-", f"{p.get('brand') or 'lumesova'} {p['name']}".lower()).strip("-")


def product_bar(chips, label, filters=""):
    """Bar that stays under the header while browsing: categories, search with suggestions, type filters."""
    return f"""<div class="pbar" data-pbar data-src="/assets/products-search.json?v={PRODUCTS['_v']}">
    <div class="container">
      <div class="pbar__row">
        <nav class="jump" aria-label="{label}">{chips}</nav>
        <div class="psearch" role="search">
          <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>
          <input type="search" id="psearch" placeholder="Search products or brands" aria-label="Search products or brands" autocomplete="off" role="combobox" aria-expanded="false" aria-autocomplete="list" aria-controls="psuggest">
        </div>
        <div class="psuggest" id="psuggest" role="listbox" aria-label="Product suggestions" hidden></div>
      </div>
      {filters}
    </div>
  </div>"""


def product_card(p):
    e = lambda v: html.escape(str(v or ""), quote=True)
    img = p.get("image") or ""
    if re.fullmatch(r"\d{10,13}-[0-9a-f]{12}", img):
        media = render_img(f"{img} | {p.get('name','')} | (min-width: 1160px) 24vw, (min-width: 760px) 32vw, 48vw")
    elif img:
        media = f'<img src="{e(img)}" alt="{e(' '.join(x for x in (p.get('brand'), p.get('name')) if x))}" loading="lazy" decoding="async">'
    else:
        media = '<span class="pcard__noimg" aria-hidden="true">' + ICONS["design"] + "</span>"
    specs = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in (p.get("specs") or {}).items() if v)
    by = " · ".join(x for x in (e(p.get("brand")), e(p.get("code"))) if x)
    sheet = f'<a class="link-arrow" href="{e(p["datasheet"])}" target="_blank" rel="noopener">Datasheet {ICONS["arrow"]}</a>' if p.get("datasheet") else ""
    price = f'<p class="pcard__price">{e(p["price"])}</p>' if p.get("price") else ""
    fit = " pcard--contain" if p.get("fit") == "contain" else ""
    ptype = f' data-type="{e(p["type"])}"' if p.get("type") else ""
    return (f'<article class="pcard{fit}" id="{product_id(p)}"{ptype} data-reveal><div class="pcard__media">{media}</div><div class="pcard__body">'
            + (f'<p class="pcard__by">{by}</p>' if by else "")
            + f'<h3 class="pcard__name">{e(p.get("name"))}</h3>'
            + (f'<p class="pcard__desc">{e(p.get("description"))}</p>' if p.get("description") else "")
            + (f'<dl class="pcard__specs">{specs}</dl>' if specs else "") + price
            + (f'<div class="pcard__actions">{sheet}</div>' if sheet else "") + "</div></article>")


def cta_block(title_html, lead, interest):
    return f"""
  <section class="cta" data-glow>
    <div class="cta__media">[[img local:restaurant-pendants | Restaurant with large drum pendants and warm light | 100vw]]</div>
    <div class="container cta__inner">
      <span class="eyebrow">Supply enquiry</span>
      <h2 class="h1">{title_html}</h2>
      <p class="lead">{lead}</p>
      <div class="cta__actions">
        <a class="btn btn--brass" href="/contact/?interest={urllib.parse.quote(interest)}">Request a quote [[icon:arrow]]</a>
        <a class="btn btn--light" href="https://wa.me/{{{{WA}}}}" target="_blank" rel="noopener">WhatsApp us</a>
      </div>
    </div>
  </section>"""


def page_hero(img, alt, crumbs, eyebrow, h1, lead):
    bc = '<li><a href="/">Home</a></li>' + "".join(
        (f'<li><a href="/{s}/">{html.escape(n)}</a></li>' if i < len(crumbs) - 1 else f"<li>{html.escape(n)}</li>")
        for i, (n, s) in enumerate(crumbs))
    return f"""
  <section class="page-hero page-hero--product">
    <div class="page-hero__media">[[img {img} | {alt} | 100vw | eager]]</div>
    <div class="container page-hero__content">
      <ol class="breadcrumbs">{bc}</ol>
      <span class="eyebrow">{eyebrow}</span>
      <h1 class="h1">{h1}</h1>
      <p class="lead">{lead}</p>
    </div>
  </section>"""


def build_products(css_v, js_v, sitemap):
    cols, cats, items = PRODUCTS["collections"], PRODUCTS["categories"], PRODUCTS.get("products", [])
    slugs = {c["key"]: c for c in cats}
    index = json.dumps([{"n": p["name"], "b": p.get("brand", ""), "t": p.get("type") or slugs[p["category"]]["name"],
                         "c": next(c["name"] for c in cols if c["key"] == p["collection"]),
                         "u": f"/products/{p['collection']}/{slugs[p['category']]['slug']}/#{product_id(p)}", "i": p.get("image", "")}
                        for p in items], ensure_ascii=False, separators=(",", ":"))
    (ROOT / "assets" / "products-search.json").write_text(index, encoding="utf-8", newline="\n")
    PRODUCTS["_v"] = hashlib.md5(index.encode("utf-8")).hexdigest()[:8]
    def write(meta, body):
        out = ROOT / meta["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(head(meta, css_v, js_v) + "\n" + header(meta) + substitute(body) + "\n" + footer(), encoding="utf-8", newline="\n")
        if not meta.get("noindex"):
            sitemap.append((page_url(meta["slug"]), meta.get("priority", "0.7"), "weekly"))
        print("built", out.relative_to(ROOT))

    for col in cols:
        k = col["key"]
        other = next(c for c in cols if c["key"] != k)
        # Collection page
        names = sorted({p["brand"] for p in items if p.get("collection") == k and p.get("brand")})
        brands_line = f'      <p class="brands-line mt-3" data-reveal><span class="eyebrow">Brands</span> {"".join(f"<span>{html.escape(n)}</span>" for n in names)}</p>\n' if names else ""
        cards = ""
        for c in cats:
            n = sum(1 for p in items if p.get("collection") == k and p.get("category") == c["key"])
            count = f"{n} product{'s' if n != 1 else ''}" if n else c["summary"][k]
            cards += f"""
        <a class="cat" href="/products/{k}/{c['slug']}/" data-reveal>
          <div class="cat__media">[[img {c['image'][k]} | {c['image_alt'][k]} | (min-width: 1080px) 20vw, (min-width: 700px) 33vw, 50vw]]</div>
          <div class="cat__body"><h2 class="cat__title">{c['name']}</h2><span class="cat__meta">{count}</span></div>
        </a>"""
        body = f"""<main id="main">{page_hero(col['image'], col['image_alt'], [['Products', 'products'], [col['name'], 'products/' + k]], col['name'], col['title_lead'] + ' <em>' + col['title_em'] + '</em>', col['intro'])}
  {product_bar("".join(f'<a class="filter" href="/products/{k}/{o["slug"]}/">{o["name"]}</a>' for o in cats), col['name'] + ' categories')}
  <section class="section section--tight">
    <div class="container">
      <div class="section-head section-head--split">
        <div>
          <span class="eyebrow" data-reveal>Categories</span>
          <h2 class="h1 mt-2" data-reveal>Choose a <em>category.</em></h2>
        </div>
        <p class="lead" data-reveal>Every product we supply is checked by our designers for light quality, finish and reliability. Not sure what you need? Tell us about the space and we will recommend it.</p>
      </div>
      <div class="cats cats--5">{cards}
      </div>
{brands_line}      <p class="muted mt-3" data-reveal>Looking for something else? See the <a class="link-arrow" href="/products/{other['key']}/">{other['name']} [[icon:arrow]]</a></p>
    </div>
  </section>
{cta_block('Need fixtures supplied? <em>We will handle it.</em>', 'Send us your list or your drawings and we will come back with a supply proposal.', 'Specification and supply')}
</main>"""
        write({"slug": f"products/{k}", "title": f"{col['name']}: Lighting Products in Dubai | Lumesova",
               "description": f"{col['name']} from Lumesova in Dubai: {col['tagline'].lower()}. Decorative, architectural, LED strips, controls and outdoor lighting.",
               "og_image": col["image"], "priority": "0.7",
               "crumbs": [["Products", "products"], [col["name"], f"products/{k}"]]}, body)

        # Category pages
        for c in cats:
            mine = [p for p in items if p.get("collection") == k and p.get("category") == c["key"]]
            chips = "".join(
                (f'<a class="filter" href="/products/{k}/{o["slug"]}/" aria-current="page">{o["name"]}</a>' if o is c
                 else f'<a class="filter" href="/products/{k}/{o["slug"]}/">{o["name"]}</a>') for o in cats)
            groups = (c.get("groups") or {}).get(k)
            filters = ""
            def empty_panel(label):
                ask = wa_link(f"Hello Lumesova, please send me the {col['name']} catalogue for {label.lower()}.")
                return f"""<div class="pempty" data-reveal>
          <span class="eyebrow">Catalogue</span>
          <h2 class="h2 mt-2">Our {label.lower()} range <em>is being added.</em></h2>
          <p class="muted mt-2">Ask us for the full catalogue, current availability and prices. We reply quickly on WhatsApp.</p>
          <div class="pempty__actions">
            <a class="btn btn--solid" href="{ask}" target="_blank" rel="noopener">Ask on WhatsApp [[icon:arrow]]</a>
            <a class="link-arrow" href="/contact/?interest=Specification%20and%20supply">Request a quote [[icon:arrow]]</a>
          </div>
        </div>"""
            if groups:
                gtabs, gpanels = "", ""
                for gi, g in enumerate(groups):
                    gid = f"g-{g['key']}"
                    gtabs += f'<button type="button" role="tab" id="t-{gid}" aria-controls="{gid}" aria-selected="{"true" if gi == 0 else "false"}" class="ptab">{g["name"]}</button>'
                    if g["subs"]:
                        stabs, spanels = "", ""
                        for si, sb in enumerate(g["subs"]):
                            sid = f"s-{g['key']}-{sb['key']}"
                            prods = [p for p in mine if p.get("group") == g["key"] and p.get("sub") == sb["key"]]
                            stabs += f'<button type="button" role="tab" id="t-{sid}" aria-controls="{sid}" aria-selected="{"true" if si == 0 else "false"}" class="psub">{sb["name"]}<span class="psub__n">{len(prods)}</span></button>'
                            inner = ('<div class="pgrid">' + "".join(product_card(p) for p in prods) + "</div>") if prods else empty_panel(sb["name"])
                            spanels += f'<div class="ptabs__panel" role="tabpanel" id="{sid}" aria-labelledby="t-{sid}"><h3 class="ptabs__title">{sb["name"]}</h3>{inner}</div>'
                        body_g = f'<div class="psubs" role="tablist" aria-label="{g["name"]} types" data-tabs>{stabs}</div>{spanels}'
                    else:
                        prods = [p for p in mine if p.get("group") == g["key"]]
                        body_g = ('<div class="pgrid">' + "".join(product_card(p) for p in prods) + "</div>") if prods else empty_panel(f"{g['name']} {c['name']}")
                    gpanels += f'<section class="ptabs__group" role="tabpanel" id="{gid}" aria-labelledby="t-{gid}"><h2 class="sr-only">{g["name"]}</h2>{body_g}</section>'
                grid = f'<div class="ptabs"><div class="ptabs__groups" role="tablist" aria-label="Collections" data-tabs>{gtabs}</div>{gpanels}</div>'
            elif any(p.get("type") for p in mine):   # one mixed list of all brands, with type filters
                types = list(dict.fromkeys(p["type"] for p in mine))
                def pill(value, label, n, on):
                    return (f'<button type="button" class="psub" data-ptype="{html.escape(value)}" aria-pressed="{on}">'
                            f'{html.escape(label)}<span class="psub__n">{n}</span></button>')
                pills = pill("all", "All", len(mine), "true") + "".join(
                    pill(t, t, sum(1 for p in mine if p["type"] == t), "false") for t in types)
                order = []
                for t in types:   # within each type, take the brands in turn so they mix
                    byb = {}
                    for p in mine:
                        if p["type"] == t:
                            byb.setdefault(p["brand"], []).append(p)
                    while any(byb.values()):
                        order += [v.pop(0) for v in byb.values() if v]
                filters = f'<div class="psubs" role="group" aria-label="Filter by type" data-pfilter>{pills}</div>'
                grid = (f'<h2 class="sr-only">{c["name"]} products</h2>'
                        '<p class="sr-only" aria-live="polite" data-pstatus></p>'
                        '<div class="pgrid">' + "".join(product_card(p) for p in order) + "</div>")
            elif mine:
                grid = '<div class="pgrid">' + "".join(product_card(p) for p in mine) + "</div>"
            else:
                ask = wa_link(f"Hello Lumesova, please send me the {col['name']} catalogue for {c['name'].lower()}.")
                grid = f"""<div class="pempty" data-reveal>
          <span class="eyebrow">Catalogue</span>
          <h2 class="h2 mt-2">Our {c['name'].lower()} range <em>is being added.</em></h2>
          <p class="muted mt-2">Ask us for the full catalogue, current availability and prices. We reply quickly on WhatsApp.</p>
          <div class="pempty__actions">
            <a class="btn btn--solid" href="{ask}" target="_blank" rel="noopener">Ask on WhatsApp [[icon:arrow]]</a>
            <a class="link-arrow" href="/contact/?interest=Specification%20and%20supply">Request a quote [[icon:arrow]]</a>
          </div>
        </div>"""
            body = f"""<main id="main">{page_hero(c['image'][k], c['image_alt'][k], [['Products', 'products'], [col['name'], 'products/' + k], [c['name'], f'products/{k}/' + c['slug']]], col['name'], c['name'], c['intro'][k])}
  {product_bar(chips, col['name'] + ' categories', filters)}
  <section class="section pbrowse">
    <div class="container">
      {grid}
      <p class="muted mt-3">Also see {c['name'].lower()} in the <a class="link-arrow" href="/products/{other['key']}/{c['slug']}/">{other['name']} [[icon:arrow]]</a></p>
    </div>
  </section>
{cta_block('Need ' + c['name'].lower() + '? <em>We will source it.</em>', 'Tell us what your project needs and we will prepare the specification and a supply proposal.', 'Specification and supply')}
</main>"""
            write({"slug": f"products/{k}/{c['slug']}", "title": f"{c['name']} | {col['name']} | Lumesova Dubai",
                   "description": f"{c['name']} in Dubai from the Lumesova {col['name']}. {c['intro'][k]}"[:158],
                   "og_image": c["image"][k], "priority": "0.6",
                   "noindex": not mine,   # kept out of Google until real products are added
                   "crumbs": [["Products", "products"], [col["name"], f"products/{k}"], [c["name"], f"products/{k}/{c['slug']}"]]}, body)


def build():
    css_v, js_v = file_hash("assets/css/style.css"), file_hash("assets/js/main.js")
    today = datetime.date.today().isoformat()
    sitemap = []
    for src in sorted(PAGES.glob("*.html")):
        raw = src.read_text(encoding="utf-8")
        m = re.match(r"\s*<!--META\s*(\{.*?\})\s*-->\s*", raw, re.S)
        if not m:
            raise SystemExit(f"{src.name}: missing <!--META {{...}} --> header")
        meta = json.loads(m.group(1))
        body = substitute(raw[m.end():])
        out_html = head(meta, css_v, js_v) + "\n" + header(meta) + body + "\n" + footer()
        slug = meta.get("slug", "")
        if src.stem == "404":
            out = ROOT / "404.html"
        elif slug == "":
            out = ROOT / "index.html"
        else:
            out = ROOT / slug / "index.html"
            out.parent.mkdir(exist_ok=True)
        out.write_text(out_html, encoding="utf-8", newline="\n")
        if not meta.get("noindex"):
            sitemap.append((page_url(slug), meta.get("priority", "0.8"), meta.get("changefreq", "monthly")))
        print("built", out.relative_to(ROOT))
    build_products(css_v, js_v, sitemap)

    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, pr, cf in sorted(sitemap, key=lambda x: -float(x[1])):
        xml.append(f"  <url><loc>{loc}</loc><lastmod>{today}</lastmod><changefreq>{cf}</changefreq><priority>{pr}</priority></url>")
    xml.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(xml) + "\n", encoding="utf-8", newline="\n")
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nDisallow: /tools/\n\nSitemap: {SITE['url']}/sitemap.xml\n", encoding="utf-8", newline="\n")
    manifest = {
        "name": SITE["name"], "short_name": SITE["short"], "start_url": "/", "display": "standalone",
        "background_color": "#151412", "theme_color": "#151412",
        "icons": [{"src": "/assets/img/logo-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "/assets/img/logo-512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "/assets/img/logo-512-maskable.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
    }
    (ROOT / "site.webmanifest").write_text(json.dumps(manifest, indent=2), encoding="utf-8", newline="\n")
    print("built sitemap.xml, robots.txt, site.webmanifest")


if __name__ == "__main__":
    build()
