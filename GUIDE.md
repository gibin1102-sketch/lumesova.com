# Lumesova Lighting Studio website: setup, deployment and SEO guide

**Design. Supply. Illumination.** · lumesova.com · info@lumesova.com · +971 54 406 6780

---

## 1. What's in this folder

| Path | What it is |
|---|---|
| `index.html`, `products/`, `services/`, `projects/`, `about/`, `contact/`, `404.html` | The finished website pages (generated, so don't edit them by hand) |
| `assets/css/style.css` | All styling (colours, fonts, layout) |
| `assets/js/main.js` | All interactions (menu, slideshow, animations, filter, form) |
| `assets/img/` | Logo SVGs, favicon, app icons, social share image |
| `tools/pages/*.html` | **Edit page text here** |
| `tools/build.py` | **Edit business details here** (phone, address, socials) and rebuild |
| `tools/make_icons.py` | Re-creates the favicon and app icons if the logo changes |
| `sitemap.xml`, `robots.txt`, `site.webmanifest` | SEO files (generated automatically) |
| `vercel.json` | Vercel settings: clean URLs, caching, security headers, redirects |

### Making changes
1. Edit text in `tools/pages/<page>.html`, or business details at the top of `tools/build.py`.
2. Run:
   ```powershell
   python tools\build.py
   ```
3. Upload or push to Vercel (step 3).

The build script also updates the sitemap and adds a version number to the CSS and JS file links, so visitors always get the newest styles.

---

## 2. ⚠️ Replace before launch (placeholder content)

These items are placeholders. Replace them with real information. Fake claims can hurt trust and Google rankings.

- [ ] **Street address**: `street` and `geo` (map pin) in `tools/build.py`, and `map_query` for the Google Map. While `street` is empty, the site shows just "Dubai, United Arab Emirates".
- [ ] **Opening hours**: `hours` / `hours_human` in `tools/build.py`
- [ ] **Social links**: paste full URLs into `instagram`, `linkedin`, `pinterest` in `tools/build.py`. Empty ones are hidden automatically.
- [ ] **First real projects**: the "Inspiration" page (`tools/pages/projects.html`) uses inspiration photos. Once you have photographed projects, add them there. Put photos in `assets/img/projects/` and reference them as `[[img /assets/img/projects/my-photo.jpg | description ]]`. You can rename the page back to "Projects" in `NAV` in `tools/build.py`.
- [ ] **Client testimonials**: add real ones (with the client's permission) when you have them.
- [ ] **Areas served** list (`areas` in `tools/build.py`)

**Photos:** the current images are free-to-use photos from Unsplash (unsplash.com license), loaded from Unsplash's fast image CDN. Your own project photos will always perform better for brand and SEO. Use landscape JPGs about 2400px wide, under 500 KB each (compress at squoosh.app).

---

## 3. Deploy on Vercel + Cloudflare

### A. Put the site on Vercel
**Option 1: GitHub (recommended, auto-deploys on every change)**
1. Create a private GitHub repo and upload this folder's contents.
2. In Vercel: **Add New → Project → Import** the repo.
3. Framework preset: **Other**. Leave the build command **empty** and the output directory as **`./`** (root).
4. Click **Deploy**.

**Option 2: Vercel CLI**
```powershell
npm i -g vercel
```
```powershell
vercel --prod
```

### B. Connect lumesova.com (Cloudflare DNS)
1. Vercel → Project → **Settings → Domains** → add `lumesova.com` and `www.lumesova.com`.
2. Set **lumesova.com as primary** and choose to redirect `www` to it.
3. In Cloudflare → **DNS** for lumesova.com, add the records Vercel shows. Typically:
   - `A` record: name `@`, value `76.76.21.21`
   - `CNAME` record: name `www`, value `cname.vercel-dns.com`
4. **Set both records to "DNS only" (grey cloud ☁️), not proxied (orange).** Vercel already provides a global CDN and SSL. Cloudflare proxying on top of it causes SSL loops and caching problems.
5. In Cloudflare → **SSL/TLS**, set mode to **Full (strict)**. This only matters if you ever turn the proxy on.
6. Wait until Vercel shows ✅ "Valid configuration". SSL is issued automatically.

### C. Business email (info@lumesova.com)
Set up email in Cloudflare **Email Routing** (free forwarding to Gmail), Google Workspace or Zoho. Add the MX/TXT records they give you in Cloudflare DNS. These don't conflict with the Vercel records.

---

## 4. Google indexing (do this on launch day)

### Google Search Console
1. Go to **search.google.com/search-console** → **Add property** → choose **Domain** → enter `lumesova.com`.
2. Google gives you a **TXT record**. Add it in Cloudflare DNS (type `TXT`, name `@`), then click **Verify**.
3. Left menu → **Sitemaps** → submit: `https://lumesova.com/sitemap.xml`
4. **URL Inspection** → paste `https://lumesova.com/` → **Request indexing**. Repeat for `/products/`, `/services/`, `/projects/`, `/about/` and `/contact/`.
5. Check back after 3 to 7 days: **Pages** shows what's indexed and **Enhancements** shows rich results (FAQ, breadcrumbs).

### Bing (also powers ChatGPT search, DuckDuckGo and Yahoo)
1. Go to **bing.com/webmasters** → **Import from Google Search Console** (one click).
2. Submit the same sitemap.

### Google Business Profile (very important for local search: "lighting company Dubai")
1. Go to **business.google.com** → create a profile for **Lumesova Lighting Studio**.
2. Category: *Lighting Store*, with *Lighting Consultant* and *Lighting Contractor* as additional categories.
3. Use **exactly** the same name, address and phone as the website.
4. Website: `https://lumesova.com`. Add photos, hours and services.
5. Ask happy clients for Google reviews. Reviews are the biggest local ranking factor.

### Check your work
- **Rich results test:** search.google.com/test/rich-results (paste your URL)
- **Speed:** pagespeed.web.dev (aim for 90+ on mobile)
- **Social preview:** opengraph.xyz (shows how links look on WhatsApp, LinkedIn and Facebook)

---

## 5. SEO already built in

- Unique title and meta description on every page, targeting "lighting design Dubai", "lighting supply UAE" and similar searches
- Canonical URLs, Open Graph and Twitter cards with a branded share image
- Structured data (JSON-LD): **LocalBusiness**, **WebSite**, **BreadcrumbList**, **FAQPage**, **Service**, **AboutPage** and **ContactPage**
- `sitemap.xml` and `robots.txt`, with a custom 404 page set to noindex
- One H1 per page and a logical heading order, with descriptive alt text on every image
- Fast loading: no frameworks, responsive images (AVIF/WebP via the Unsplash CDN), lazy loading, deferred JavaScript and long-term asset caching
- Mobile-first, accessible design: keyboard navigation, skip link, reduced-motion support and 44px touch targets

### Growing rankings after launch
- Add a **blog or journal** section (e.g. "How to light a villa in Dubai", "KNX vs DALI"). Fresh, useful articles are the best long-term SEO.
- Add one page per real project with photos and a 200 to 400 word description.
- Get listed in UAE directories and with suppliers' "where to buy" pages, and ask architects you work with to link to you.

---

## 6. Enquiry form

The contact form checks the fields, then opens **WhatsApp** (to +971 54 406 6780) or the visitor's **email app** (to info@lumesova.com) with the message already filled in. It needs no server and has nothing to maintain.

If you later want submissions emailed silently with no app opening, add a form service such as Formspree or Web3Forms, or a small Vercel serverless function with Resend. That's about a 15-minute change.

---

## 7. Browser support

Tested layouts: desktop (1440px), tablet (768px) and mobile (375px). The site is built for Safari 15+ on macOS and iPhone/iPad, Chrome, Edge, Firefox, Samsung Internet and Android Chrome. It handles:
- iPhone notch and home-bar safe areas, and the changing address bar height on iOS
- 16px form inputs, so iOS doesn't zoom in when you tap a field
- `-webkit-` prefixes for Safari (masks, backdrop blur, clip-path)
- reduced motion for users who turn off animations

It also includes:
- a page that stays still behind the open mobile menu, including on iOS 15
- hover effects only on devices with a mouse, so nothing gets "stuck" after a tap
- support for Samsung Internet's dark mode
- a failsafe that shows all content if JavaScript fails

**Before launch**, open the live site on a real iPhone (Safari) and an Android phone, and tap through every page.

**Optional speed upgrade:** fonts currently load from Google Fonts. Self-hosting them (downloading the `.woff2` files into `assets/fonts/`) removes one external request and makes headings settle slightly faster on first load.
