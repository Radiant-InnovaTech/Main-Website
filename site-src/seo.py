"""What search engines, link previews and AI assistants are told about the site.
Everything here repeats something a page already says. No ratings, customers, prices or certifications: there are none."""
import html, json, re

import company

SITE = "https://radiantinnovatech.com"
OG_IMAGE = "/assets/brand/hydra-share.png"  # drawn from site-src/share-image.html, 1200 x 630
OG_ALT = "Hydra investigates every alert and shows its working."
# The day the pages last changed in a way a reader would notice. Change it when they do; search engines ignore dates that move for no reason.
PAGES_UPDATED = "2026-12-25"
PDF_UPDATED = "2026-10-22"
ORG, WEB, APP = SITE + "/#organization", SITE + "/#website", SITE + "/#hydra"

def plain(t):
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    return re.sub(r"\[([^\[\]]+?)\]\((/[^)\s]*)\)", r"\1", t)

def organization():
    legal = {"legalName": company.NAME, "identifier": company.NUMBER} if company.DONE else {}
    return {**legal, "@type": "Organization", "@id": ORG, "name": "Radiant InnovaTech", "url": SITE + "/",
            "logo": {"@type": "ImageObject", "url": SITE + "/assets/brand/apple-touch-icon.png"},
            "description": "Radiant InnovaTech builds Hydra, an AI analyst for security teams, in Accra, Ghana.",
            "address": {"@type": "PostalAddress", "addressLocality": "Accra", "addressCountry": "GH"},
            "contactPoint": [{"@type": "ContactPoint", "contactType": "sales", "email": "samuelmaclar@radiantinnovatech.com", "telephone": "+233504555100", "availableLanguage": "en"},
                             {"@type": "ContactPoint", "contactType": "security", "email": "security@radiantinnovatech.com", "availableLanguage": "en"}]}

def json_ld(p, founders=()):
    path, url = p["path"], SITE + p["path"]
    kind = {"/pages/about.html": "AboutPage", "/pages/contact.html": "ContactPage"}.get(path, "WebPage")
    page = {"@type": kind, "@id": url + "#page", "url": url, "name": p["title"], "description": p["description"], "inLanguage": "en",
            "isPartOf": {"@id": WEB}, "publisher": {"@id": ORG}, "dateModified": PAGES_UPDATED}
    org = organization()
    graph = [org, {"@type": "WebSite", "@id": WEB, "url": SITE + "/", "name": "Hydra", "alternateName": ["Hydra by Radiant InnovaTech"], "publisher": {"@id": ORG}, "inLanguage": "en"}, page]
    if path == "/":
        page["about"] = {"@id": APP}
        graph.append({"@type": "SoftwareApplication", "@id": APP, "name": "Hydra", "applicationCategory": "SecurityApplication", "operatingSystem": "Web",
                      "url": SITE + "/", "description": p["description"], "creator": {"@id": ORG}, "creativeWorkStatus": "Early stage: works in our lab, no customers yet"})
    else:
        h1 = next(plain(b[1]) for b in p["blocks"] if b[0] == "h1")
        page["breadcrumb"] = {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Hydra", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": h1, "item": url}]}
    for b in p["blocks"]:
        if b[0] == "faq":
            page["@type"] = [kind, "FAQPage"]
            page["mainEntity"] = [{"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in b[1]]
    if founders:
        org["founder"] = [{"@type": "Person", "name": n, "jobTitle": t.split(", ", 1)[1], "image": SITE + img, "worksFor": {"@id": ORG}} for n, t, _bio, img in founders]
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">' + data.replace("</", "<\\/") + "</script>"

def head(p, founders=()):
    t, d, url = html.escape(p["title"]), html.escape(p["description"]), SITE + p["path"]
    out = [f"<title>{t}</title>", f'<meta name="description" content="{d}">']
    if p.get("noindex"):
        return "\n".join(out + ['<meta name="robots" content="noindex, nofollow">'] + ([] if p.get("missing") else [f'<link rel="canonical" href="{url}">']))
    out += ['<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">', f'<link rel="canonical" href="{url}">',
            '<meta property="og:type" content="website"><meta property="og:site_name" content="Hydra"><meta property="og:locale" content="en_GB">',
            f'<meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{url}">',
            f'<meta property="og:image" content="{SITE}{OG_IMAGE}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{OG_ALT}">',
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{d}"><meta name="twitter:image" content="{SITE}{OG_IMAGE}">',
            json_ld(p, founders)]
    return "\n".join(out)

def sitemap(pages):
    rows = [(SITE + p["path"], PAGES_UPDATED) for p in pages if not p.get("noindex")] + [(SITE + "/assets/documents/hydra-security-overview.pdf", PDF_UPDATED)]
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in rows) + "</urlset>\n"
