#!/usr/bin/env python3
"""The Security Overview PDF that the Security page links to. The words live here; keep them in step with SECURITY in pages.py.
  1. python3 site-src/security_overview.py            writes site-src/security-overview.html
  2. print that page to public-site/assets/documents/hydra-security-overview.pdf (A4, background graphics on, no browser header),
     with a server rooted at the repo so the font and the logo load
Change VERSION and DATE when the words change, and PDF_UPDATED in seo.py."""
import html, os, re
import company
from pages import OFFER

VERSION, DATE = "1.3", "25 December 2026"
HERE = os.path.dirname(os.path.abspath(__file__))
DONE, DOING, PLAN = "In place", "In progress", "Planned"
CO = company.LEGAL
WE = CO if company.DONE else "the team behind Hydra"

SUMMARY = [
 ("Advice-only operation", DONE, "Hydra recommends and a person decides. It does not change a customer's systems."),
 ("Sign-in and access control", DONE, "Managed sign-in with multi-factor authentication available; five roles with least privilege."),
 ("Separation between customers", DOING, "Every record belongs to a workspace and every query is scoped to it; database-level enforcement is being confirmed."),
 ("Encryption", DONE, "HTTPS only; data encrypted at rest by the cloud provider; stored integration credentials encrypted again by Hydra."),
 ("Audit trail", DONE, "Hydra records what it does and its users' decisions in a trail where a changed or deleted entry can be detected."),
 ("AI safeguards", DONE, "Verdicts cite evidence, alert content is treated as untrusted data, no training on customer data."),
 ("Backups", DONE, "Automatic daily backups while the hosted installation is running, and a backup before each release."),
 ("Returning and deleting customer data", DOING, "One tested process for the live database, backups and long-term records is still to be built."),
 ("Recovery and availability", DOING, "Single-zone database; high availability, point-in-time recovery and recovery drills are planned."),
 ("Incident response", DOING, "Written procedure and yearly test being put in place."),
 ("Independent testing", PLAN, "Third-party penetration test."),
 ("Certifications", PLAN, "ISO 27001 and SOC 2 are being scoped. Neither is started and we hold neither."),
 ("Cyber Security Authority licence", DOING, "We are preparing the application. We do not hold the licence."),
 ("Data protection registration", PLAN, "We are not yet registered with the Data Protection Commission. We will register before any customer data reaches Hydra."),
]
P, UL, T = "p", "ul", "table"
SECTIONS = [
 ("What this document is", None, [(P, f"This document describes how Hydra is built and how {CO} protects it and the data customers put into it. In it, \"we\" means {WE}. We mark every control with one of three statuses, so you can see exactly where we are: **In place** (built, and used in our own test installation), **In progress** (being built or confirmed now) and **Planned** (not yet started). No live customer uses Hydra today, and we switch the hosted installation off when we are not testing. We update this document when things change, and can answer a standard security questionnaire in detail on request.")]),
 ("Summary", None, [("summary",)]),
 ("How Hydra is built", None, [(P, "Hydra has four parts: a web application that analysts use; an application programming interface (API) that holds the business rules and talks to the customer's security tools; an AI investigation service that reads an alert, gathers evidence through the API's read-only tools and proposes a verdict; and a database. They run on Google Cloud in a managed Kubernetes cluster, with the database on Google's managed PostgreSQL service. Customers reach Hydra over HTTPS at our own domain. Our own installation is in the United States (Iowa). Running Hydra inside a customer's own environment, or split between the two, is planned.")]),
 ("Advice-only operation and the AI", DONE, [(UL, [
  "Hydra is advice-only. It does not isolate hosts, disable accounts, block addresses or change anything in the customer's systems. Any action it suggests goes to a person, who carries it out in the customer's own tools. Connectors that could carry out an approved action exist, but we keep them locked off in our own settings. A kill switch also stops all actions at once.",
  "Optional alert triage can work out which routine alerts could be closed. It starts in a record-only mode that changes nothing. If a customer turned it on, it would change only an alert's status inside Hydra, never one rated critical, and each decision could be reversed.",
  "Every verdict must cite the evidence it relies on. A fixed layer of detection rules checks the model's answer, and Hydra answers \"needs context\" when it cannot decide.",
  "Alert content is treated as untrusted data: the AI is instructed not to follow instructions found inside an alert, and fixed code decides which tools it can use. This lowers the risk of prompt injection but does not remove it.",
  "When model processing is enabled, alerts are read by an open model that we run ourselves in our Google Cloud environment. We do not use Google Vertex AI. We do not train AI models on customer data.",
  "Analysts can mark each verdict Agree or Disagree, so disagreements can be reviewed."])]),
 ("Identity and access", DONE, [(UL, [
  "Sign-in is handled by an identity provider (Clerk), with multi-factor authentication available and enforceable for a whole workspace.",
  "Hydra has five roles: viewer, analyst, manager, admin and owner. Reading, investigating, approving actions and changing configuration are separate permissions, so a person gets only what they need.",
  "The AI service uses a separate service identity with read-only access. It cannot approve or carry out anything.",
  "Our staff's access to production is limited to named people who need it. We are putting a formal access review in place (In progress)."])]),
 ("Protecting data", None, [(UL, [
  "**Separation between customers (In progress).** Each customer's data sits in its own workspace and every query is scoped to that workspace in the application. Database row-level security policies are applied in production; we are confirming that they are enforced under the application's database account, and will report the result.",
  "**Encryption (In place).** Traffic to Hydra uses HTTPS only, with a managed certificate and a strict transport security header. The database and storage encrypt data at rest. Credentials that customers store in Hydra to connect their tools are additionally encrypted by Hydra with AES-256-GCM.",
  "**Secrets (In place).** Keys and passwords are kept out of the source code and delivered to the services at run time.",
  "**What we ask for (In place).** Hydra is designed to read alert details, not file contents, email contents, passwords or payment card data, and we ask customers not to send those. Connectors read from the customer's tools with read-only access.",
  "**Return and deletion (In progress).** Customer agreements will set the dates for returning and deleting data. We have not yet built and tested one process that covers the live database, backups and long-term AI records, and we will not promise dates until we have."])]),
 ("Infrastructure and network", None, [(UL, [
  "Services run in containers as non-root users, with a restricted set of system privileges (In place).",
  "A default-deny network policy blocks traffic between services unless it is explicitly allowed, so a compromise of one service does not give free movement to the others (In place).",
  "Calls from Hydra to a customer-configured address are checked against a rule that blocks private networks and the cloud metadata service unless the deployment is configured for them, which prevents server-side request forgery (In place).",
  "Standard security headers are set on the web application: HSTS, a content security policy, frame denial, content-type protection and a strict referrer policy (In place). We are tightening the content security policy further (In progress).",
  "A web application firewall and shared rate limiting at the network edge are planned. Rate limiting is applied in the application today (Planned for the edge)."])]),
 ("Building and changing the software", None, [(UL, [
  "Changes are made by pull request, and we run the tests before release (In place). Review by a second person on every change is being made mandatory (In progress). The code has more than 900 automated tests, including tests of customer separation and of the safeguards that stop Hydra acting on its own.",
  "Releases use images that are identified by a commit and cannot change after they are built, and a release script that rolls back by itself if the new version does not start (In place).",
  "A database backup is taken before each release (In place). Database changes are applied automatically as the new version starts.",
  "Dependencies are audited on each release, and we aim to fix high or critical findings first (In progress).",
  "Automatic checks on every pull request are written but not running on our code host yet, and protected branches are still to be set up (In progress)."])]),
 ("Logging, audit and monitoring", None, [(UL, [
  "**Audit trail (In place).** Hydra records what it does, the decisions people make and changes to its settings. Each entry includes the hash of the one before it, so a changed or deleted entry can be detected. Customers can see their workspace's audit trail.",
  "**System logs (In place).** Application and platform logs go to Google Cloud logging.",
  "**Alerts (In progress).** We are adding alerts for crashes, failed sign-ins and unusual traffic, and a rota for who responds."])]),
 ("Backups, recovery and availability", None, [(UL, [
  "While the hosted installation is running, the database is backed up daily and 14 backups are kept. A backup is also taken before every release (In place).",
  "We plan to test a restore from backup into a clean database at least twice a year. We have not completed the first one (In progress).",
  "Point-in-time recovery, a database that survives the loss of a zone, more than one running copy of the service, and agreed recovery targets are planned before we offer a service level agreement (Planned)."])]),
 ("Security incidents", DOING, [(P, "We are writing an incident response procedure that covers how we detect, contain and investigate an incident, who decides, and how we notify customers and regulators. Our customer agreements will state how quickly we tell a customer about a breach affecting its data. We will fix that time once the procedure has been tested and reviewed by our lawyer.")]),
 ("Independent assurance and licensing", None, [(UL, [
  "**Independent penetration test (Planned).**",
  "**ISO 27001 and SOC 2 (Planned).** We are scoping both, have not started, and do not hold either.",
  "**Licence (In progress).** " + company.STATUS[0].upper() + company.STATUS[1:] + f" We plan to run Hydra for customers ourselves, under a licence from Ghana's Cyber Security Authority for managed cybersecurity services, and applying for it is one of our next steps. We do not hold the licence, and we do not operate any customer's security operations centre. " + OFFER,
  "**Data protection registration (Planned).** We are not yet registered as a data controller and processor with Ghana's Data Protection Commission. It is one of our next steps, and we will register before any customer's real data reaches Hydra."])]),
 ("Where data goes and who handles it", None, [(T, [("Provider", "What it does", "Where"),
  ("Google Cloud", "Hosts Hydra, its database, storage, backups and the AI models we operate", "United States (Iowa)"),
  ("Clerk", "Sign-in and accounts", "United States"),
  ("Brevo", "Email notifications, only if enabled", "European Union"),
  ("mNotify", "Text-message notifications, only if enabled", "Ghana"),
  ("AbuseIPDB, VirusTotal, Tenable", "Reputation lookups, only for the providers the customer sets up. AbuseIPDB and VirusTotal are sent public IP addresses (VirusTotal also domain names and file hashes), never a private address. Tenable is sent the name or address of a host on the alert", "United States"),
  ("rdap.org and domain registries", "Domain registration date. Domain names found on alerts are sent. On by default; a workspace can switch it off", "Worldwide"),
  ("urlscan.io", "Checks a web address on an alert, only if the customer turns it on and uses its own account", "European Union"),
  ("Jira, ServiceNow, PagerDuty", "Opens a ticket, only if the customer connects its own account", "Where the customer's account is held")]),
  (P, "No customer data goes to these providers today. Customer agreements will say how much notice we give before adding one.")]),
 ("Reporting a security issue and contact", None, [(P, "To report a vulnerability or ask a security question, write to security@radiantinnovatech.com. We reply within two business days and do not take action against people who report in good faith. For privacy matters, write to privacy@radiantinnovatech.com."),
  (P, f"{CO}, Accra, Ghana.{company.DETAILS}")]),
]

def inline(t): return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html.escape(t, quote=False))
def tag(s): return f'<span class="st {s.lower().replace(" ", "-")}">{s}</span>'

def body():
    out = []
    for n, (title, status, blocks) in enumerate(SECTIONS, 1):
        out.append(f'<section><h2><span class="n">{n}</span>{html.escape(title)}{tag(status) if status else ""}</h2>')
        for b in blocks:
            if b[0] == "p": out.append(f"<p>{inline(b[1])}</p>")
            elif b[0] == "ul": out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in b[1]) + "</ul>")
            elif b[0] == "summary": out.append("<table><thead><tr><th>Area</th><th>Status</th><th>In one line</th></tr></thead><tbody>" + "".join(f"<tr><td>{html.escape(a)}</td><td>{tag(s)}</td><td>{html.escape(t)}</td></tr>" for a, s, t in SUMMARY) + "</tbody></table>")
            else: out.append("<table class='prov'><thead><tr>" + "".join(f"<th>{c}</th>" for c in b[1][0]) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>" for r in b[1][1:]) + "</tbody></table>")
        out.append("</section>")
    return "\n".join(out)

CSS = """
@font-face{font-family:Archivo;src:url(/public-site/assets/fonts/archivo-latin.woff2);font-weight:100 900;font-stretch:62% 125%}
@page{size:A4;margin:19mm 18mm 20mm;@bottom-left{content:"FOOT";font:400 8pt Archivo;color:#465869}@bottom-right{content:"Page " counter(page) " of " counter(pages);font:400 8pt Archivo;color:#465869}}
@page:first{margin-top:14mm}
*{box-sizing:border-box}body{margin:0;font:400 9.6pt/1.52 Archivo;color:#0E2236;-webkit-print-color-adjust:exact}
header{background:#04A5B1;color:#071B2E;margin:0 0 9mm;padding:11mm 10mm 10mm;position:relative;overflow:hidden}
header svg{position:absolute;right:-14mm;top:-22mm;height:118mm;fill:#0397A2}header>*:not(svg){position:relative}
header img{width:37mm;display:block}h1{font-size:31pt;line-height:1.02;letter-spacing:-.028em;font-weight:680;font-stretch:112%;margin:13mm 0 4mm}
header p{margin:0;font-size:10.5pt;font-weight:500}
section{margin:0 0 6.5mm}h2{font-size:14pt;line-height:1.2;letter-spacing:-.015em;font-weight:680;font-stretch:110%;color:#071B2E;margin:0 0 2.2mm;break-after:avoid;display:flex;align-items:center;gap:3mm}
h2 .n{color:#02727A;min-width:6mm}p{margin:0 0 2.5mm}ul{margin:0;padding-left:4.6mm}li{margin:0 0 1.6mm;break-inside:avoid}li::marker{color:#04A5B1}strong{font-weight:650;color:#071B2E}
table{border-collapse:collapse;width:100%;font-size:9pt;line-height:1.42;margin:1mm 0 3mm}th{text-align:left;font-weight:650;border-bottom:1.4pt solid #071B2E;padding:1.6mm 4mm 1.6mm 0}td{vertical-align:top;border-bottom:.6pt solid #D0DBE4;padding:1.9mm 4mm 1.9mm 0}tr{break-inside:avoid}
td:first-child{font-weight:600;color:#071B2E;width:47mm}td:nth-child(2):has(.st){width:25mm;white-space:nowrap}.prov td:last-child{width:36mm}
.st{font:600 8.6pt Archivo;letter-spacing:0;color:#071B2E;white-space:nowrap}.st::before{content:"";display:inline-block;width:2.5mm;height:2.5mm;border-radius:50%;border:.6mm solid #04A5B1;margin-right:1.6mm;vertical-align:-.3mm}
.in-place::before{background:#04A5B1}.in-progress::before{background:linear-gradient(90deg,#04A5B1 50%,transparent 50%)}.planned::before{border-color:#8597A6}
"""
G = '<path d="M40 209 L181 320 C215 347 239 390 239 440 V641 C132 563 47 489 39 389 Z"/><path d="M311 43 L106 157 L83 175 L210 280 C262 330 291 380 291 448 V677 L311 691 Z"/>'

def page():
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Hydra Security Overview</title><meta name="author" content="{CO}"><style>{CSS.replace("FOOT", CO + ", Accra, Ghana")}</style></head><body>
<header><svg viewBox="30 30 592 670" aria-hidden="true"><g>{G}</g><g transform="translate(652 0) scale(-1 1)">{G}</g></svg><img src="/public-site/assets/brand/hydra-logo-on-teal.svg" alt="Hydra">
<h1>Security Overview</h1><p>{CO}. Version {VERSION}, {DATE}. For customers and their security teams.</p></header>
{body()}</body></html>"""

if __name__ == "__main__":
    open(os.path.join(HERE, "security-overview.html"), "w").write(page())
    print("wrote site-src/security-overview.html")
