#!/usr/bin/env python3
"""Builds the static pages for the Hydra website from the reviewed copy in pages.py.
Usage: python3 build_site.py /path/to/Main-Website
Writes into <repo>/public-site/. Placeholders written as [[like this]] are rendered as visible
yellow marks and the site check (scripts/check-site.js) fails until every one is replaced."""
import hashlib, html, json, re, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from home import home_body, dots, SETTINGS, SHARD, ARROW
import company
import seo
from pages import CTA, OFFER, REVIEWED, HOME, WORKING, SECURITY, HOWITWORKS, RESULTS, ABOUT, CONTACT, EARLY

REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "public-site")

# The Axis Sprint pilot form. Its questions live in backend/pilot-form.json, which the server also reads to
# check submissions. The page is reached only by link: it is not in the menu, the sitemap or llms.txt, and it
# tells search engines not to index it. The backend also needs PILOT_FORM_ENABLED=true.
PILOT_FORM_ENABLED = True
PILOT_PATH = "/pilot/axis-sprint/"
with open(os.path.join(REPO, "backend", "pilot-form.json")) as fh:
    PILOT_SPEC = json.load(fh)

# Switches. The forms collect personal data, so they need company.DPC_NUMBER or company.FORMS_BEFORE_DPC: without either, the
# pages with a form carry a marker that stops deploy-gcp.sh. To launch without forms, set FORMS_PAUSED = True,
# EARLY_ACCESS_ENABLED = False and PILOT_FORM_ENABLED = False. Fill MATOMO_* when our own
# Matomo server is running; the privacy notice then says so and the content security policy needs
# MATOMO_URL set on the service too.
FORMS_PAUSED = False
EARLY_ACCESS_ENABLED = True
MATOMO_URL = ""      # for example https://stats.radiantinnovatech.com
MATOMO_SITE_ID = ""  # for example 1
ANALYTICS_ON = bool(MATOMO_URL and MATOMO_SITE_ID)

# ---------------------------------------------------------------------------------------- extra pages
SOLUTIONS = {"file": "pages/solutions.html", "path": "/pages/solutions.html",
 "title": "Alert triage for banks and fintechs in Ghana | Hydra",
 "description": "Hydra is for security teams in regulated Ghanaian institutions that collect alerts and do not have enough analysts to read them all.",
 "blocks": [
  ("h1", "Who Hydra is for"),
  ("lead", "Hydra is built for regulated Ghanaian institutions that collect alerts and do not have enough analysts to read them all. Today it is a tool for their own security team. Once we are licensed, we plan to run it for them."),
  ("h2", "Banks, payment companies and fintechs"),
  ("p", "You run a small security team, or you do not have one. You may already collect alerts from tools such as Wazuh or Microsoft Defender. The Bank of Ghana's 2026 cybersecurity directive expects you to detect threats and respond to them. Hydra is built to give your team a first pass on alerts, and an evidence trail your auditors can follow. Where it may run for you depends on the rules on where your data can be held. [The three deployment types](/pages/how-it-works.html#deployment-types)."),
  ("h2", "Licensed cyber firms"),
  ("p", "If you run monitoring for clients, Hydra could be the first pass your analysts review. Tell us how you would want to work with us."),
  ("h2", "What Hydra recognises today"),
  ("p", "These examples come straight from the checks Hydra runs. Each has an attack and a harmless look-alike."),
  ("ol", [
    "**Credentials read from memory.** A program in a user's Downloads folder opens the process that holds passwords. Hydra flags it. When security software does the same, Hydra treats it as weaker evidence.",
    "**A password spray.** Failed logons across many accounts from an outside address look like an attack. A few failures on one account from inside the network look like a mistyped password.",
    "**Kerberos tickets in bulk.** Many tickets requested at once with weak encryption is a known attack on service accounts. A single ticket with strong encryption is ordinary service access.",
  ]),
  ("link", "See every check, and how the verdict is made", "/pages/how-it-works.html"),
  ("h2", "Not yet"),
  ("p", "We are not built for air-gapped government networks, industrial control systems or telecom-scale traffic, and we would rather say so."),
  CTA,
 ] + REVIEWED}

RESOURCES = {"file": "pages/resources.html", "path": "/pages/resources.html",
 "title": "Resources: tests, method and security | Hydra",
 "description": "What we have published about how Hydra works, how we tested it, and how we protect it.",
 "blocks": [
  ("h1", "Resources"),
  ("lead", "We publish what exists. Right now that is three things."),
  ("h2", "Our test results"),
  ("p", "How we tested Hydra on 277 recorded cases with three AI models, the numbers, and what the test does not show. The earlier 42-alert test and the five attacks it did not flag are there too."),
  ("link", "Read our test results", "/pages/our-test-results.html"),
  ("h2", "How Hydra investigates an alert"),
  ("p", "What Hydra does with each alert, what its built-in checks look for, how the verdict is made, and where its limits are."),
  ("link", "Read how it works", "/pages/how-it-works.html"),
  ("h2", "How we keep Hydra safe"),
  ("p", "Every security control marked in place, in progress or planned. Our Security Overview gives the full detail, and we will send it to you on request."),
  ("link", "Read the Security page", "/pages/security.html"),
 ] + REVIEWED}

PILOT = {"file": "pilot/axis-sprint/index.html", "path": PILOT_PATH, "noindex": True,
 "title": "Hydra pilot for the Axis Sprint cohort | Hydra",
 "description": "Startups in the Axis Sprint cohort can apply here to try Hydra, our AI security analyst, in a pilot.",
 "blocks": [
  ("h1", "Apply for the Hydra pilot"),
  ("lead", "This form is for startups in the Axis Sprint cohort who want to try Hydra, our AI security analyst. It takes about ten minutes. A founder reads every application and will contact you about next steps."),
  ("p", OFFER),
  ("h2", "Your application"),
  ("p", "Questions marked optional can be left blank. Rough answers are fine; we will go through the details with you."),
  ("pilotform",),
  ("state", "success", "Thank you. We have your application. A founder will contact you at the email you gave."),
  ("state", "error", "That did not send. Please try again, or write to samuelmaclar@radiantinnovatech.com."),
 ]}

MISSING = {"file": "404.html", "path": "/404.html", "noindex": True, "missing": True,
 "title": "Page not found | Hydra",
 "description": "This page does not exist on the Hydra website. Links to the main pages are here.",
 "blocks": [
  ("h1", "This page does not exist"),
  ("lead", "The link may be old, or the address may have a typo. These are the pages people usually want."),
  ("link", "How Hydra investigates an alert", "/pages/how-it-works.html"),
  ("link", "Our test results", "/pages/our-test-results.html"),
  ("link", "Security and where we are", "/pages/security.html"),
  ("link", "Book a discovery call", "/pages/contact.html"),
 ]}

from legal_pages import privacy as _privacy, TERMS
PRIVACY = _privacy(ANALYTICS_ON)

PAGES = [
  dict(HOME, file="index.html", path="/"),
  dict(HOWITWORKS, file="pages/how-it-works.html", path="/pages/how-it-works.html"),
  dict(SOLUTIONS),
  dict(SECURITY, file="pages/security.html", path="/pages/security.html"),
  dict(RESULTS, file="pages/our-test-results.html", path="/pages/our-test-results.html"),
  dict(WORKING, file="pages/working-with-us.html", path="/pages/working-with-us.html"),
  dict(ABOUT, file="pages/about.html", path="/pages/about.html"),
  dict(CONTACT, file="pages/contact.html", path="/pages/contact.html"),
  dict(EARLY, file="waitlist/index.html", path="/waitlist/"),
  dict(RESOURCES),
  dict(PRIVACY),
  dict(TERMS),
  dict(PILOT),
  dict(MISSING),
]

FORM_FIELDS = {  # page form id -> {our name: backend field}
  "contact-form": {"name": "full_name", "email": "email", "organisation": "company", "role": "role", "monitoring": "monitoring", "message": "message", "consent": "consent"},
  "early-access-form": {"name": "full_name", "email": "email", "title": "role", "organisation": "company", "country": "country", "role_type": "user_type", "use_case": "use_case", "consent": "consent"},
}
FORM_ENDPOINT = {"contact-form": "/api/contact/submit", "early-access-form": "/api/waitlist/submit"}

# ---------------------------------------------------------------------------------------- rendering
def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\[\[(.+?)\]\]", lambda m: '<mark class="todo">[[' + m.group(1) + ']]</mark>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[([^\[\]]+?)\]\((/[^)\s]*)\)", r'<a href="\2">\1</a>', t)
    return t

DIAGRAM = """<div class="investigation-flow" aria-label="From alert to analyst decision">
<div class="flow-heading"><span class="flow-eyebrow">From alert to decision</span><span class="flow-status">Advice-only today</span></div>
<ol class="flow-steps">
<li><span class="flow-number" aria-hidden="true">1</span><div><h3>The alert arrives</h3><p>Your monitoring tools send an alert. Hydra keeps the original event.</p><span class="flow-detail">Original event preserved</span></div></li>
<li><span class="flow-number" aria-hidden="true">2</span><div><h3>Hydra gathers evidence</h3><p>It checks the event and brings together relevant context.</p><span class="flow-detail">Event + related context</span></div></li>
<li class="flow-check"><span class="flow-number" aria-hidden="true">3</span><div><h3>The verdict is checked</h3><p>The model proposes a verdict. Code checks the evidence and enforces the guards.</p><span class="flow-detail">Uncertain cases go to a person</span></div></li>
<li><span class="flow-number" aria-hidden="true">4</span><div><h3>Your analyst decides</h3><p>Your team reviews the findings and carries out any action in its own tools.</p><span class="flow-detail">Human review before action</span></div></li>
</ol>
<div class="flow-footer"><p><strong>Evidence stays with the verdict.</strong> Your analyst can see what supports the finding.</p></div>
</div>"""

NAV = [("How it works", "/pages/how-it-works.html"), ("Who it is for", "/pages/solutions.html"), ("Security", "/pages/security.html"),
       ("Our test results", "/pages/our-test-results.html"), ("Working with us", "/pages/working-with-us.html"), ("About", "/pages/about.html")]

def header(path):
    logo = 'hydra-logo-on-teal.svg' if path == '/' else 'hydra-logo.svg'
    cur = ' aria-current="page"'
    links = "".join('<a href="%s"%s>%s</a>' % (h, cur if h == path else "", html.escape(t)) for t, h in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap bar">
<a class="brand" href="/"><img src="/assets/brand/{logo}" alt="Hydra" width="132" height="36"></a>
<nav class="desktop-nav" aria-label="Main">{links}</nav>
<div class="actions header-actions"><a class="btn" href="/pages/contact.html">Book a discovery call</a></div>
<details class="mobile-menu">
<summary><span>Menu</span><svg class="menu-icon" width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path class="menu-bars" d="M3 5h14M3 10h14M3 15h14"/><path class="menu-close" d="m4 4 12 12M16 4 4 16"/></svg></summary>
<div class="mobile-panel"><nav aria-label="Main on mobile">{links}</nav>
<div class="actions"><a class="btn" href="/pages/contact.html">Book a discovery call</a></div></div>
</details>
</div></header>'''

FOOTER = '''<footer class="site-footer"><div class="wrap">
<div class="foot-grid">
<div><img src="/assets/brand/hydra-logo-on-dark.svg" alt="Hydra" width="120" height="31"><p class="foot-line">An AI analyst for your security team. Built in Accra.</p></div>
<div><h2>Hydra</h2><ul><li><a href="/pages/how-it-works.html">How it works</a></li><li><a href="/pages/solutions.html">Who it is for</a></li><li><a href="/pages/our-test-results.html">Our test results</a></li><li><a href="/pages/resources.html">Resources</a></li></ul></div>
<div><h2>Company</h2><ul><li><a href="/pages/about.html">About</a></li><li><a href="/pages/security.html">Security</a></li><li><a href="/pages/working-with-us.html">Working with us</a></li><li><a href="/pages/contact.html">Contact</a></li><li><a href="/waitlist/">Evaluation list</a></li></ul></div>
<div><h2>Legal</h2><ul><li><a href="/pages/privacy.html">Privacy notice</a></li><li><a href="/pages/terms.html">Terms of use</a></li><li><a href="/.well-known/security.txt">Report a vulnerability</a></li></ul></div>
</div>
<p class="copy">&copy; 2026 ''' + company.LEGAL + '''</p>
</div></footer>'''

FORM_JS = '''<script>
(function () {
  var forms = [].slice.call(document.querySelectorAll("form[data-endpoint]"));
  // Bot check (Cloudflare Turnstile), shown only when the server has keys: see /api/forms/config.
  var widgets = {};
  fetch("/api/forms/config").then(function (r) { return r.ok ? r.json() : {}; }).then(function (cfg) {
    var key = cfg && cfg.turnstile_site_key; if (!key) return;
    window.riTurnstileReady = function () {
      forms.forEach(function (form) {
        var box = document.createElement("p"); box.className = "bot-check";
        var btn = form.querySelector("button[type=submit]");
        form.insertBefore(box, btn ? btn.parentNode : null);
        widgets[form.id] = window.turnstile.render(box, { sitekey: key });
      });
    };
    var s = document.createElement("script");
    s.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=riTurnstileReady";
    s.async = true; document.head.appendChild(s);
  }).catch(function () {});
  forms.forEach(function (form) {
    var ok = form.parentNode.querySelector(".form-success"), bad = form.parentNode.querySelector(".form-error");
    var badDefault = bad ? bad.textContent : "";
    function fail(msg) { if (bad) { bad.textContent = msg || badDefault; bad.hidden = false; } }
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (ok) ok.hidden = true; if (bad) bad.hidden = true;
      // Groups of tick boxes (the pilot form): the browser cannot require "at least one", so check here.
      var groups = [].slice.call(form.querySelectorAll("fieldset[data-multi]"));
      for (var i = 0; i < groups.length; i++) {
        if (groups[i].hasAttribute("data-required") && !groups[i].querySelector("input:checked")) {
          fail("Please answer: " + groups[i].querySelector("legend").textContent);
          groups[i].querySelector("input").focus(); return;
        }
      }
      var wid = widgets[form.id];
      if (wid !== undefined && !window.turnstile.getResponse(wid)) { fail("Please wait a moment for the check above the button to finish, then send again."); return; }
      var data = {}; new FormData(form).forEach(function (v, k) { data[k] = (k in data) ? [].concat(data[k], v) : v; });
      groups.forEach(function (g) { var n = g.getAttribute("data-multi"); data[n] = n in data ? [].concat(data[n]) : []; });
      data.consent = form.querySelector('[name="consent"]').checked;
      var btn = form.querySelector("button[type=submit]"); btn.disabled = true;
      function retry(msg) { fail(msg); btn.disabled = false; if (wid !== undefined) window.turnstile.reset(wid); }
      fetch(form.getAttribute("data-endpoint"), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
        .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, body: j }; }); })
        .then(function (res) {
          if (res.ok) { form.hidden = true; if (ok) { ok.hidden = false; ok.focus(); } }
          else retry(res.body && res.body.error);
        })
        .catch(function () { retry(); });
    });
  });
})();
</script>'''

def slug(t): return re.sub(r"[^a-z0-9]+", "-", re.sub(r"^\d+\. ", "", t.lower())).strip("-")[:48]

STATES = {"In place today": "st-done", "In progress": "st-doing", "Planned, not yet started": "st-todo"}

def body_class(p):
    name = "home" if p["path"] == "/" else re.sub(r"[^a-z]+", "-", p["path"].replace("/pages/", "").replace(".html", "")).strip("-")
    return f"p-{name}" + (" has-form" if any(b[0] in ("form", "pilotform") for b in p["blocks"]) else "")

def render_blocks(p):
    if p["path"] == "/": return home_body(p["blocks"], lambda b: render_block(b, p))
    hero, groups = [], []
    for b in p["blocks"]:
        if b[0] == "h2": groups.append([b])
        elif groups: groups[-1].append(b)
        else: hero.append(b)
    o = [f'<section class="hero">{SHARD}<div class="wrap hero-in">'] + [render_block(b, p) for b in hero] + ["</div></section>"]
    if not groups: return "\n".join(o)
    # An optional third value on an h2 is the section's id, so other pages can link to it.
    ids = [g[0][2] if len(g[0]) > 2 else slug(g[0][1]) for g in groups]
    toc = len(groups) >= 4
    o.append(f'<div class="wrap {"with-toc" if toc else "no-toc"}">')
    if toc:
        o.append('<nav class="toc" aria-label="On this page"><p>On this page</p><ul>' + "".join(
            f'<li><a href="#{i}">{inline(g[0][1])}</a></li>' for i, g in zip(ids, groups)) + "</ul></nav>")
    o.append('<div class="secs">')
    for i, g in zip(ids, groups):
        cls = "sec " + STATES.get(g[0][1], "")
        step = re.match(r"(\d)\. (.+)", g[0][1]) if p["path"].endswith("working-with-us.html") else None
        o.append(f'<section class="{(cls + " step" if step else cls).strip()}" id="{i}">')
        if step: o.append(f'<h2><span class="step-n">{step[1]}</span><span class="visually-hidden">. </span>{inline(step[2])}</h2>')
        body = [render_block(b, p) for b in (g[1:] if step else g)]
        if g[0][1] == "Qwen on the same alerts, three evidence settings": body.insert(2, dots(SETTINGS[0], tabs=3))
        o += body
        o.append("</section>")
    o.append("</div></div>")
    return "\n".join(o)

def render_block(b, p):
    k = b[0]
    paused = FORMS_PAUSED and not (EARLY_ACCESS_ENABLED and p["path"] == "/waitlist/")
    if k == "h1": return f"<h1>{inline(b[1])}</h1>"
    if k == "h2": return f"<h2>{inline(b[1])}</h2>"
    if k == "h3": return f"<h3>{inline(b[1])}</h3>"
    if k == "eyebrow": return f'<p class="eyebrow">{inline(b[1])}</p>'
    if k == "lead": return f'<p class="lead">{inline(b[1])}</p>'
    if k == "p": return f"<p>{inline(b[1])}</p>"
    if k == "small": return f'<p class="note">{inline(b[1])}</p>'
    if k == "cta": return f'<p><a class="btn btn-lg" href="{b[2]}">{inline(b[1])}</a></p>'
    if k == "link": return f'<p><a class="more" href="{b[2]}">{inline(b[1])}{ARROW}</a></p>'
    if k == "ul": return "<ul>" + "".join(f"<li>{inline(x)}</li>" for x in b[1]) + "</ul>"
    if k == "ol": return "<ol>" + "".join(f"<li>{inline(x)}</li>" for x in b[1]) + "</ol>"
    if k == "table":
        rows = b[1]
        t = '<div class="tablewrap"><table><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr></thead><tbody>"
        for r in rows[1:]: t += "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>"
        return t + "</tbody></table></div>"
    if k == "figure":
        if p["file"].endswith("how-it-works.html"):
            return f'<figure>{DIAGRAM}<figcaption>{inline(b[2])}</figcaption></figure>'
        if b[1].startswith("/assets/"):
            src, alt = b[1].split("|", 1)
            if p["path"] == "/":  # the whole app on a wide screen, the phone view on a phone, so the words stay readable
                return (f'<figure class="app"><picture><source media="(max-width:700px)" srcset="{src.replace(".png", "-phone.png")}" width="780" height="1520">'
                        f'<img src="{src}" alt="{html.escape(alt)}" width="2880" height="1800" decoding="async"></picture><figcaption>{inline(b[2])}</figcaption></figure>')
            return f'<figure><img src="{src}" alt="{alt}" width="666" height="659" decoding="async"><figcaption>{inline(b[2])}</figcaption></figure>'
        return f'<figure><p class="todo-image">{inline(b[1])}</p><figcaption>{inline(b[2])}</figcaption></figure>'
    if k == "faq": return "".join(f"<h3>{inline(q)}</h3><p>{inline(a)}</p>" for q, a in b[1])
    if k == "founders":
        return '<div class="founders">' + "".join(
            f'<article class="founder"><img src="{img}" alt="Portrait of {html.escape(name)}" width="220" height="220" decoding="async"><div><h3>{html.escape(title)}</h3><p>{inline(bio)}</p></div></article>'
            for name, title, bio, img in b[1]) + "</div>"
    if k == "form" and paused:
        return ('<div class="notice" role="note"><p><strong>Our contact form is switched off for now.</strong> We are not yet registered with Ghana\'s Data Protection Commission.</p>'
                '<p>To reach us, write to <a href="mailto:samuelmaclar@radiantinnovatech.com">samuelmaclar@radiantinnovatech.com</a> or call 050 455 5100. A founder usually replies within two working days.</p></div>')
    if k == "state" and paused: return ""
    if k == "form":
        fid, fields, label, hp = b[1], b[2], b[3], b[4]
        m = FORM_FIELDS[fid]
        f = [f'<form id="{fid}" method="post" action="{FORM_ENDPOINT[fid]}" data-endpoint="{FORM_ENDPOINT[fid]}">']
        if hp: f.append('<p class="visually-hidden" aria-hidden="true"><label>Leave this empty <input type="text" name="_hp" tabindex="-1" autocomplete="off"></label></p>')
        for lab, name, typ, req, opts in fields:
            n = m[name]; r = " required" if req else ""
            if typ == "checkbox":
                f.append(f'<p class="check"><label><input type="checkbox" name="{n}"{r}> <span>{inline(lab)}</span></label></p>')
            elif typ == "select":
                f.append(f'<p><label for="{fid}-{n}">{inline(lab)}</label><select id="{fid}-{n}" name="{n}"{r}><option value="">Select</option>' + "".join(f"<option>{html.escape(x)}</option>" for x in opts) + "</select></p>")
            elif typ == "textarea":
                f.append(f'<p><label for="{fid}-{n}">{inline(lab)}</label><span class="hint" id="{fid}-{n}-hint">{KEEP_OUT}</span><textarea id="{fid}-{n}" name="{n}" rows="5" maxlength="2000" aria-describedby="{fid}-{n}-hint"{r}></textarea></p>')
            else:
                f.append(f'<p><label for="{fid}-{n}">{inline(lab)}</label><input id="{fid}-{n}" name="{n}" type="{typ}" maxlength="200"{r}></p>')
        f.append(f'<p><button class="btn btn-lg" type="submit">{html.escape(label)}</button></p></form>')
        return "\n".join(f)
    if k == "state":
        return f'<p class="form-{b[1]}" role="status" tabindex="-1" hidden>{inline(b[2])}</p>'
    if k == "pilotform":
        if not PILOT_FORM_ENABLED:
            return '<div class="notice" role="note"><p><strong>Applications are closed for now.</strong> Please write to <a href="mailto:samuelmaclar@radiantinnovatech.com">samuelmaclar@radiantinnovatech.com</a>.</p></div>'
        return pilot_form_html(PILOT_SPEC)
    raise ValueError(k)

KEEP_OUT = "Please do not include passwords, keys, security logs or confidential customer information."
PILOT_AUTOCOMPLETE = {"full_name": "name", "email": "email", "startup_name": "organization", "pilot_contact_phone": "tel"}

def pilot_field_html(fd):
    """One question of the pilot form. Every input carries its label; hints are tied to it with aria-describedby."""
    n, lab, typ = fd["name"], fd["label"], fd["type"]
    fid = "pilot-form-" + n
    req = " required" if fd.get("required") else ""
    hint_id = fid + "-hint"
    hint = f'<span class="hint" id="{hint_id}">{inline(fd["hint"])}</span>' if fd.get("hint") else ""
    described = f' aria-describedby="{hint_id}"' if fd.get("hint") else ""
    if typ in ("radio", "checkboxes"):
        kind = "radio" if typ == "radio" else "checkbox"
        multi = f' data-multi="{n}"' + (" data-required" if fd.get("required") else "") if typ == "checkboxes" else ""
        boxes = "".join(
            f'<label><input type="{kind}" name="{n}" value="{html.escape(o, quote=True)}"{req if kind == "radio" else ""}> <span>{html.escape(o)}</span></label>'
            for o in fd["options"])
        return f'<fieldset class="choice"{multi}><legend>{inline(lab)}</legend>{hint}<div class="choices">{boxes}</div></fieldset>'
    if typ == "select":
        opts = "".join(f'<option value="{html.escape(o, quote=True)}">{html.escape(o)}</option>' for o in fd["options"])
        return f'<p><label for="{fid}">{inline(lab)}</label>{hint}<select id="{fid}" name="{n}"{req}{described}><option value="">Select</option>{opts}</select></p>'
    if typ == "textarea":
        return f'<p><label for="{fid}">{inline(lab)}</label>{hint}<textarea id="{fid}" name="{n}" rows="5" maxlength="2000"{req}{described}></textarea></p>'
    auto = f' autocomplete="{PILOT_AUTOCOMPLETE[n]}"' if n in PILOT_AUTOCOMPLETE else ""
    return f'<p><label for="{fid}">{inline(lab)}</label>{hint}<input id="{fid}" name="{n}" type="{typ}" maxlength="200"{auto}{req}{described}></p>'

def pilot_form_html(spec):
    f = ['<form id="pilot-form" method="post" action="/api/pilot/submit" data-endpoint="/api/pilot/submit">',
         '<p class="visually-hidden" aria-hidden="true"><label>Leave this empty <input type="text" name="_hp" tabindex="-1" autocomplete="off"></label></p>']
    f.append(f'<p class="hint">{KEEP_OUT}</p>')
    for sec in spec["sections"]:
        f.append(f'<fieldset class="form-section"><legend>{inline(sec["title"])}</legend>')
        if sec.get("intro"): f.append(f'<p class="hint">{inline(sec["intro"])}</p>')
        f.extend(pilot_field_html(fd) for fd in sec["fields"])
        f.append("</fieldset>")
    f.append(f'<p class="check"><label><input type="checkbox" name="consent" required> <span>{inline(spec["consent"])}</span></label></p>')
    f.append('<p><button class="btn btn-lg" type="submit">Send application</button></p></form>')
    return "\n".join(f)

TEAM = "/assets/team/"
def _bio(start): return next(b[1] for b in ABOUT["blocks"] if b[0] == "p" and b[1].startswith(start))  # one copy, in pages.py
FOUNDERS = [
  ("Samuel N. K. A. Maclar", "Samuel N. K. A. Maclar, co-founder and CEO", _bio("Cybersecurity, University of Mines and Technology. Created"), TEAM + "samuelmaclar.web.jpg"),
  ("Christian Dwamena Agyapong", "Christian Dwamena Agyapong, co-founder and CTO", _bio("Computer Science"), TEAM + "christandwamena.jpeg"),
  ("Priscilla Anane", "Priscilla Anane, co-founder and CFO", _bio("Banking and Finance"), TEAM + "priscillaanane.jpeg"),
  ("Jojo K. O. Boateng", "Jojo K. O. Boateng, co-founder and security lead", _bio("Cybersecurity, University of Mines and Technology. Responsible"), TEAM + "jojoboateng.jpeg"),
]

def about_blocks(blocks):
    """Replace the figure and the four h3+p founder entries on About with portraits."""
    out, skip = [], False
    for b in blocks:
        if b[0] == "figure": continue
        if b[0] == "h3": continue
        if b[0] == "p" and b[1].startswith(("Cybersecurity, University", "Computer Science and Engineering, University", "Banking and Finance")): continue
        out.append(b)
        if b[0] == "h2" and b[1] == "The founders": out.append(("founders", FOUNDERS))
    return out

PAUSED_LEAD = "Write or call us. One of the founders reads every message and replies within two working days. If it helps, we will show you Hydra investigating a test alert, using data from our lab."

MATOMO_SNIPPET = ('<script>var _paq=window._paq=window._paq||[];_paq.push(["setDoNotTrack",true]);_paq.push(["disableCookies"]);_paq.push(["trackPageView"]);'
  '_paq.push(["enableLinkTracking"]);(function(){var u="%s/";_paq.push(["setTrackerUrl",u+"matomo.php"]);_paq.push(["setSiteId","%s"]);'
  'var d=document,g=d.createElement("script"),s=d.getElementsByTagName("script")[0];g.async=true;g.src=u+"matomo.js";s.parentNode.insertBefore(g,s);})();</script>') % (MATOMO_URL.rstrip("/"), MATOMO_SITE_ID)

def version(f):
    """Changes when the file does, so browsers can keep it for a year."""
    with open(os.path.join(OUT, f), "rb") as fh: return hashlib.sha256(fh.read()).hexdigest()[:10]

def page_html(p):
    path = p["path"]
    blocks = about_blocks(p["blocks"]) if p["file"].endswith("pages/about.html") else p["blocks"]
    if FORMS_PAUSED and not (EARLY_ACCESS_ENABLED and path == "/waitlist/") and any(x[0] == "form" for x in blocks):
        blocks = [("lead", PAUSED_LEAD) if x[0] == "lead" else x for x in blocks]
    q = dict(p, blocks=blocks)
    body = render_blocks(q)
    # A download gets a new address when it changes, so nobody is handed an old copy their browser kept.
    body = re.sub(r'href="/(assets/(?:documents|results)/[^"?]+)"', lambda m: f'href="/{m[1]}?v={version(m[1])}"', body)
    legal = "<!-- LEGAL-REVIEW-PENDING: remove this line when Priscilla and the lawyer have approved this page -->\n" if p.get("legal_review") else ""
    if not company.DONE and not company.LAUNCH_BEFORE_CERTIFICATE and re.search("incorporated in Ghana|being registered in Ghana|being set up in Ghana", body): legal += f"<!-- {company.MARKER}: fill in site-src/company.py from the certificate, then rebuild -->\n"
    if not company.DPC_NUMBER and not company.FORMS_BEFORE_DPC and "<form" in body: legal += f"<!-- {company.DPC_MARKER}: this page collects personal data. Fill in DPC_NUMBER in site-src/company.py, or pause the forms -->\n"
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{seo.head(p, FOUNDERS if path == "/pages/about.html" else ())}
<meta name="theme-color" content="{"#04A5B1" if path == "/" else "#FFFFFF"}">
<link rel="icon" href="/assets/brand/favicon.ico" sizes="any"><link rel="icon" type="image/svg+xml" href="/assets/brand/favicon.svg"><link rel="apple-touch-icon" href="/assets/brand/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/site.css?v={version("css/site.css")}">
<script src="/js/navigation.js?v={version("js/navigation.js")}" defer></script>
<script src="/js/site.js?v={version("js/site.js")}" defer></script>
</head>
<body class="{body_class(p)}">
{legal}{header(path)}
<main id="main">
{body}
</main>
{FOOTER}
{FORM_JS if "<form" in body else ""}
{MATOMO_SNIPPET if ANALYTICS_ON else ""}
</body>
</html>
'''

for p in PAGES:
    dest = os.path.join(OUT, p["file"])
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, "w").write(page_html(p))
    print("wrote", p["file"])

open(os.path.join(OUT, "sitemap.xml"), "w").write(seo.sitemap(PAGES))
print("wrote sitemap.xml")
