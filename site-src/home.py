"""Lays out the home page. The words come from HOME in pages.py; this file only decides how they are shown.
The investigation in the hero is the lab investigation from /assets/screenshots/investigation-lsass.png, word for word."""
import hashlib, html

SETTINGS = [  # outcome counts from assets/results/qwen-2026-10-25.json and the table on the results page
    ("Program evidence", 23, 3, 204, 47),
    ("Host evidence", 21, 5, 208, 43),
    ("No Wazuh evidence", 11, 15, 224, 27),
]
ARROW = '<svg class="arrow" width="18" height="12" viewBox="0 0 18 12" aria-hidden="true"><path d="M0 6h16M11 1l5 5-5 5"/></svg>'
SHARD = ('<svg class="shard" viewBox="30 30 592 670" aria-hidden="true"><g><path d="M40 209 L181 320 C215 347 239 390 239 440 V641 C132 563 47 489 39 389 Z"/>'
         '<path d="M311 43 L106 157 L83 175 L210 280 C262 330 291 380 291 448 V677 L311 691 Z"/></g><g transform="translate(652 0) scale(-1 1)">'
         '<path d="M40 209 L181 320 C215 347 239 390 239 440 V641 C132 563 47 489 39 389 Z"/><path d="M311 43 L106 157 L83 175 L210 280 C262 330 291 380 291 448 V677 L311 691 Z"/></g></svg>')

STEPS = [
    ("1", "Read the alert", ["Wazuh, Sysmon alert on FINANCE-LAPTOP-12 (critical)", "user akosua.mensah", r"SourceImage=C:\Users\Public\dumpert.exe"]),
    ("2", "Analysed what the event itself shows", [r"(+70) C:\Users\Public\dumpert.exe (a user-writable folder) opened lsass.exe with memory-read access 0x1010: credential dumping (T1003.001)"]),
    ("3", "Built the timeline", ["2026-07-27T00:28:59.606Z: LSASS memory access by unsigned binary (dumpert)"]),
]
CLAIMS = [
    ("1", r"An executable named dumpert.exe, located in the user-writable C:\Users\Public directory, accessed the LSASS process."),
    ("2", "The access granted to lsass.exe included memory-read permissions (0x1010), which is characteristic of credential dumping tools."),
    ("2", "This behavior is a known technique for OS Credential Dumping (T1003.001)."),
]

def case_panel():
    steps = "".join(f'<li data-step="{n}"><span class="n">{n}</span><div><h3>{t}</h3>' + "".join(f"<p>{html.escape(l)}</p>" for l in lines) + "</div></li>" for n, t, lines in STEPS)
    claims = "".join(f'<li><button type="button" data-cites="{n}"><span>{html.escape(t)}</span><span class="cite">step {n}</span></button></li>' for n, t in CLAIMS)
    return f'''<figure class="case" id="case">
<div class="case-work"><p class="case-cap">What Hydra looked at</p><ol>{steps}</ol></div>
<div class="case-verdict"><p class="verdict"><strong>True positive</strong><span>Confidence 62/100</span></p>
<p class="case-cap">What the verdict cites. Pick a line to see where it came from.</p><ul>{claims}</ul></div>
<figcaption>A real investigation from our lab, on recorded public attack test data with a made-up laptop and user.</figcaption>
</figure>'''

def h(prev, text):
    return hashlib.sha256((prev + text).encode()).hexdigest()

def audit_demo():
    entries = ["Hydra: verdict saved, true positive, 62/100", "Hydra: recommends isolating FINANCE-LAPTOP-12"]
    prev, rows = "", ""
    for i, e in enumerate(entries, 1):
        prev = h(prev, e)
        rows += f'<li><span class="who">{html.escape(e)}</span><code>{prev[:12]}</code></li>'
    return f'''<div class="audit" id="audit">
<div class="ask"><p class="ask-state" data-state>Waiting for a person</p><p class="ask-what">Isolate FINANCE-LAPTOP-12</p>
<div class="ask-btns"><button type="button" class="btn btn-teal" data-do="approve">Approve</button><button type="button" class="btn btn-line" data-do="reject">Reject</button></div></div>
<div class="log"><p class="log-h">Audit log <span data-chain role="status">Chain intact</span></p><ol data-log>{rows}</ol>
<button type="button" class="tamper" data-do="tamper">Try changing the first entry</button></div>
<p class="note">An example with a made-up laptop. Each entry carries a hash of the one before it, worked out here in your browser.</p></div>'''

def dots(setting, tabs=False):
    name, tp, tpp, cl, clp = setting
    def grp(a, ca, b, cb): return f'<i class="{ca}"></i>' * a + f'<i class="{cb}"></i>' * b
    t = ""
    if tabs:
        t = '<div class="dot-tabs" role="group" aria-label="Evidence setting">' + "".join(
            f'<button type="button" aria-pressed="{"true" if i == 0 else "false"}" data-counts="{s[1]},{s[2]},{s[3]},{s[4]}">{s[0]}</button>' for i, s in enumerate(SETTINGS)) + "</div>"
    return f'''<div class="cases" data-cases>{t}<div class="cases-in">
<div class="group attacks"><p class="gh"><b>26</b> attacks</p><div class="dots" aria-hidden="true">{grp(tp, "a", tpp, "p")}</div>
<p class="key"><span class="k a"><b data-n="0">{tp}</b> confirmed</span><span class="k p"><b data-n="1">{tpp}</b> sent to a person</span><span class="k z"><b>0</b> dismissed</span></p></div>
<div class="group harmless"><p class="gh"><b>251</b> harmless alerts</p><div class="dots" aria-hidden="true">{grp(cl, "c", clp, "p")}</div>
<p class="key"><span class="k c"><b data-n="2">{cl}</b> cleared</span><span class="k p"><b data-n="3">{clp}</b> sent to a person</span><span class="k z"><b>0</b> called attacks</span></p></div>
</div></div>'''

SCALE = '''<div class="scale" role="img" aria-label="The evidence score runs from 0 to 100. This alert scored 62. What the event shows can lift the score to at most 80 on its own.">
<div class="scale-bar"><span class="scale-own"></span><span class="scale-more"></span><span class="scale-at"><b>62</b> this alert</span></div>
<div class="scale-ends"><span>0</span><span class="cap">80: the most the event can reach on its own</span><span>100</span></div></div>'''

CONNECTORS = (["Wazuh", "Okta", "CrowdStrike Falcon", "Splunk", "Active Directory relay"],
              ["Microsoft Sentinel", "Microsoft Defender", "Microsoft Entra ID", "Google Workspace", "AWS GuardDuty", "Google Cloud", "Palo Alto Networks"],
              ["SentinelOne", "VMware Carbon Black", "Cisco Umbrella", "Fortinet", "Elastic", "Sumo Logic", "ServiceNow", "PagerDuty", "Jira", "Qualys"])

NOTE = {"Palo Alto Networks": '<small>Can block an address once a person approves it</small>'}

def home_body(blocks, render):
    """render(block) turns one block into HTML. Every block in HOME is used exactly once; the build fails if one is left out."""
    groups, cur = [[]], None
    for b in blocks:
        if b[0] == "h2": groups.append([])
        groups[-1].append(b)
    used = set()
    def one(g, kind, i=0):
        b = [x for x in groups[g] if x[0] == kind][i]; used.add(id(b)); return render(b)
    def many(g, kind, start=0): return "".join(one(g, kind, i) for i in range(start, len([x for x in groups[g] if x[0] == kind])))
    def listed(g, kind, i=0):  # the three columns above already say this, name by name
        b = [x for x in groups[g] if x[0] == kind][i]; used.add(id(b))
        missing = [c for c in sum(CONNECTORS, []) if c in b[1]]
        if len(missing) < 10: raise SystemExit("home.py: the connector columns no longer match pages.py")
        return ""
    out = [f'''<section class="h-hero">{SHARD}<div class="wrap h-hero-in"><div class="h-say">
{one(0,"h1")}{one(0,"lead")}<div class="h-act">{one(0,"cta")}{one(0,"link")}</div>{one(0,"small")}{one(0,"eyebrow")}</div>{case_panel()}</div></section>''',
    f'''<section class="h-problem"><div class="wrap split">{one(1,"h2")}<div class="big">{one(1,"p",0)}</div><div class="side">{one(1,"p",1)}</div></div></section>''',
    f'''<section class="h-path"><div class="wrap">{one(2,"h2")}<div class="path" data-path>{one(2,"ol")}</div></div></section>''',
    f'''<section class="h-open"><div class="wrap split-even"><div>{one(3,"h2")}{one(3,"p")}{SCALE}</div>{one(3,"figure")}</div></section>''',
    f'''<section class="h-charge"><div class="wrap split-even"><div>{one(4,"h2")}{many(4,"p")}</div>{audit_demo()}</div></section>''',
    f'''<section class="h-who"><div class="wrap">{one(5,"h2")}<div class="now-next"><div class="now">{one(5,"p",0)}</div><div class="next">{many(5,"p",1)}{one(5,"small")}</div></div></div></section>''',
    f'''<section class="h-measured"><div class="wrap">{one(6,"h2")}{dots(SETTINGS[0])}<div class="split-even m-text"><div>{one(6,"p",0)}{one(6,"small")}</div><div>{one(6,"p",1)}{one(6,"link")}</div></div></div></section>''',
    f'''<section class="h-conn"><div class="wrap">{one(7,"h2")}<div class="conn">
<div class="proved"><h3>Real events received in our lab</h3><ul>{"".join(f"<li>{c}</li>" for c in CONNECTORS[0])}</ul></div>
<div class="built"><h3>Built, not proven yet</h3><ul>{"".join(f"<li>{c}{NOTE.get(c, '')}</li>" for c in CONNECTORS[1])}</ul></div>
<div class="todo-list"><h3>Not built yet</h3><ul>{"".join(f"<li>{c}</li>" for c in CONNECTORS[2])}</ul></div></div>
<div class="m-text">{one(7,"p",1)}</div>{listed(7,"p",0)}{listed(7,"small")}</div></section>''',
    f'''<section class="h-team"><div class="wrap split-even"><div>{one(8,"h2")}{one(8,"p")}{one(8,"link")}</div><div class="faces">''' + "".join(
        f'<img src="/assets/team/{f}" alt="{n}" width="220" height="260" loading="lazy">' for f, n in [("samuelmaclar.web.jpg", "Samuel Maclar"), ("christandwamena.jpeg", "Christian Dwamena Agyapong"), ("priscillaanane.jpeg", "Priscilla Anane"), ("jojoboateng.jpeg", "Jojo Boateng")]) + "</div></div></section>",
    f'''<section class="h-start">{SHARD}<div class="wrap split-even"><div>{one(9,"h2")}<div class="big">{one(9,"p",0)}</div>{one(9,"cta")}</div><div class="start-more">{many(9,"p",1)}{one(9,"small")}</div></div></section>''']
    left = [b for g in groups for b in g if id(b) not in used]
    if left: raise SystemExit("home.py leaves out: " + repr(left)[:300])
    return "\n".join(out)
