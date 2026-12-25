# The words on the site, in one place. Edit here, then run: python3 site-src/build_site.py
# Inline link syntax: [text](href). Placeholders to fill: [[like this]].
import company

# One wording for what we offer today and what an evaluation waits for. Use these; do not write new versions of them.
OFFER = "We are arranging discovery conversations and demonstrations using lab or synthetic data. Evaluations involving customer environments or real customer data are subject to the applicable regulatory, data protection and contractual requirements being satisfied."
STAGE = "Hydra is lab-validated and pre-commercial: we have tested it in our own lab, and it has no paying customers or live customer deployments yet."
CTA = ("cta", "Book a discovery call", "/pages/contact.html")
# "Last reviewed" appears only after a person has really reviewed the pages: fill company.REVIEWED.
REVIEWED = [("small", company.REVIEWED)] if company.REVIEWED else []

HOME = {
 "file": "home",
 "title": "Hydra | AI security analyst for Ghana's banks and fintechs",
 "description": "Hydra investigates security alerts, gathers the evidence and gives a conclusion your analysts can check. Your people decide what happens next.",
 "blocks": [
  ("eyebrow", "Built in Accra for Ghana's regulated institutions"),
  ("h1", "Security alert investigations, with the evidence to back them up."),
  ("lead", "Hydra investigates security alerts, gathers the evidence and shows its working. Your analysts check the conclusion and decide what happens next."),
  CTA,
  ("link", "See an investigation", "#investigation"),
  ("small", STAGE),

  ("h2", "Too many alerts, too few people"),
  ("p", "Most of what monitoring tools raise is harmless. A few alerts are not, and they look the same until someone digs. That digging is slow, it depends on who is on shift, and it is hard to show an auditor afterwards."),
  ("p", "The Bank of Ghana's 2026 cybersecurity directive expects regulated institutions to detect threats and respond to them. Good analysts are hard to find, and many smaller institutions cannot staff a team around the clock. We built Hydra to do the first pass."),

  ("h2", "What Hydra does with an alert"),
  ("ol", [
    "**It arrives.** A monitoring tool sends the alert to Hydra. Hydra keeps the full original event.",
    "**It checks the event.** Hydra looks at what the event itself shows. Did an unknown program read the memory that holds passwords? Did Word start a script? Each check is explained in plain words.",
    "**It looks around.** It finds other alerts on the same machine or user, and what analysts decided about similar alerts before.",
    "**It proposes a verdict.** An AI model reads what Hydra gathered and proposes one of three verdicts: attack, harmless, or needs a person. The verdict cites the evidence it relies on.",
    "**Rules check the AI.** Hydra's own rules can overrule the model. If the evidence is thin, or points strongly the other way, the alert goes to a person.",
    "**A person decides.** Hydra may recommend isolating a computer or disabling an account. It carries out nothing itself today, and every decision is logged.",
  ]),

  ("h2", "An investigation, opened"),
  ("figure", "/assets/screenshots/investigation-lsass.png|A Hydra investigation of a credential-dumping alert: four numbered steps, the verdict 'True positive' with a score of 62 out of 100, the reason for the score, and what the verdict cites.",
             "A real investigation from our lab, run on recorded public attack test data with a made-up laptop and user. Each line of evidence points to a numbered step. This screen still calls the evidence score \"Confidence\"."),

  ("p", "The evidence score runs from 0 to 100 and measures how much evidence points to an attack. It is not a probability. It rises when the event shows attack patterns or other alerts agree, and falls when the event matches routine activity."),

  ("h2", "You stay in charge"),
  ("p", "Hydra recommends. You decide. A person with the right role reviews each recommended action, and every decision goes into an audit log in which a changed or deleted entry can be detected."),
  ("p", "Hydra is advice-only today. It does not change anything in your systems. [How we keep Hydra safe, and where we are](/pages/security.html)"),

  ("h2", "Who runs it"),
  ("p", "Today Hydra is software for your own analysts. They read what it writes and they decide. We do not run a managed security service."),
  ("p", "Our plan is to run it for you, as a licensed service. As we read the Bank of Ghana's 2026 directive, the security monitoring system an institution subscribes to has to be run by a company accredited by the Cyber Security Authority and owned mostly by Ghanaians. We do not hold that licence yet, and applying for it is one of our next steps."),
  ("p", "Under that plan, Hydra would take the first look at alerts and our analysts would handle the ones that need a person. We expect one annual subscription set by your institution's Bank of Ghana tier. Prices are not fixed."),
  ("small", "This is our reading of the directive. A Ghanaian lawyer has not checked it yet. [Our licensing status](/pages/security.html#licensing)"),

  ("h2", "What we have measured, and what we have not"),
  ("p", "This was a controlled internal evaluation, on 277 recorded cases from one family of attack: 26 attacks and 251 harmless alerts. It is not production accuracy, and nobody outside the team has checked it."),
  ("p", "**Program evidence is an upper bound.** That setting makes attacks easier to tell apart than they would be in real use. With **host evidence**, a harder setting, Hydra confirmed 21 of 26 attacks and sent the other 5 to a person. No attack was dismissed in either setting, but 26 attacks are too few to promise that."),
  ("link", "Read the test in full", "/pages/our-test-results.html"),

  ("h2", "Connectors, and how far each has got"),
  ("p", "\"Built\" means the code and most of its tests exist. We will prove each one with the first team that uses it."),
  ("link", "See the full list, including what is not built", "/pages/how-it-works.html#connectors"),

  ("h2", "Four people in Accra"),
  ("p", "Samuel investigated alerts during a cybersecurity internship at one of Ghana's leading telecommunications companies. \"I had a huge list of alerts to sort through, and it took me five days. I built a prototype of our current investigation engine in my homelab.\" That prototype became Hydra. Christian, Priscilla and Jojo are building the company with him."),
  ("link", "Meet the team", "/pages/about.html"),

  ("h2", "Start with a conversation"),
  ("p", "Book a call of about 30 minutes. Tell us how your team handles alerts today, and we will show you Hydra investigating one from our lab."),
  ("p", OFFER),
  ("p", "Later, we plan to offer a six-week evaluation in which Hydra writes down what it would conclude, changes nothing, and you compare it with your analysts' work. [What that would look like](/pages/working-with-us.html)"),
  CTA,
 ] + REVIEWED}

WORKING = {
 "file": "working-with-us",
 "title": "Working with us: calls, demos, evaluations | Hydra",
 "description": "Start with a discovery call and a demonstration on lab data. What a six-week evaluation would involve, and what has to be in place first.",
 "blocks": [
  ("h1", "Working with us"),
  ("lead", "Steps 1 and 2 are available now. The evaluation in steps 3 to 5 is a future offer, and it waits for the requirements described in step 3."),

  ("h2", "1. Talk"),
  ("p", "A discovery call of about 30 minutes. We ask how you monitor today and what your team spends its time on. You ask us anything, including the uncomfortable questions."),
  ("h2", "2. See a demonstration"),
  ("p", "We show you Hydra investigating alerts from our lab, using recorded or made-up data. Nothing from your systems is needed."),
  ("h2", "3. Meet the requirements for an evaluation"),
  ("p", OFFER),
  ("p", "Before any data moves we would also agree an evaluation agreement and a data processing agreement, and give you the exact list of read-only permissions we need. We cannot give a start date today."),
  ("h2", "4. A six-week evaluation"),
  ("p", "Hydra would read your alerts and write down what it would conclude. It would change nothing, and your analysts would work as normal. Every week we would show you where Hydra and your analysts agreed and where they did not, and why."),
  ("h2", "5. You decide"),
  ("p", "At the end you would get a written report. If it is not useful, we stop, and your data is returned or deleted on the dates set in the agreement. Running Hydra for you as a service waits for our licence."),

  ("h2", "What it costs"),
  ("p", "Calls and demonstrations are free. We plan to offer the evaluation free to our first partners, once it can start. After that, the plan is one annual subscription set by your institution's Bank of Ghana tier. We have not published a price list, and we would quote in writing."),

  ("h2", "Questions"),
  ("faq", [
    ("Where does my data go?", "Nowhere today: calls and demonstrations use lab data. In an evaluation it would go to the Hydra installation we host on Google Cloud in Iowa, in the United States, if the rules that apply to you allow that. We would confirm this with you first. Alert text would be read by an open model that we operate there, and we do not train models on customer data. Our [Security page](/pages/security.html#where-your-data-goes) lists every provider that could handle it."),
    ("What access do you need?", "None for a call or a demonstration. For an evaluation, read-only access to the tools you connect, and we would send you the list of permissions first. Hydra is designed to read alert details, not file contents, email contents, passwords or payment card data, and we ask you not to send those."),
    ("Does Hydra change anything in our systems?", "No. Hydra is advice-only today. A person carries out any action it recommends, in your own tools."),
    ("Can we run it on our own servers?", "Not yet. We host it today."),
    ("Do you run our security monitoring?", "No. Hydra is a tool for your analysts, who stay in charge. We plan to offer a managed service, and that waits for our licence."),
    ("How long does an evaluation take to set up?", "We will tell you once we have scoped your tools. We would rather give you a real number than guess."),
    ("Who can I call?", "Samuel Maclar, 050 455 5100, samuelmaclar@radiantinnovatech.com."),
  ]),
  CTA,
 ] + REVIEWED}

SECURITY = {
 "file": "security",
 "title": "Security, data handling and licensing status | Hydra",
 "description": "How Hydra is built and protected, with every control marked in place, in progress or planned. We say plainly what we have not done yet.",
 "blocks": [
  ("h1", "How we keep Hydra safe, and where we are"),
  ("lead", "We mark every control as in place, in progress or planned, so you can see exactly where we are."),
  ("p", "The full description is our Security Overview. [Download the Security Overview (PDF)](/assets/documents/hydra-security-overview.pdf), or ask us and we will send it to you."),
  ("p", "**What \"in place\" means here.** The control is built and has been used in our own test installation. It does not mean Hydra is protecting a live customer: there are none yet, and we switch the hosted installation off when we are not testing."),

  ("h2", "In place today"),
  ("h3", "Hydra recommends. A person decides."),
  ("ul", [
    "**Advice-only operation.** Hydra does not isolate hosts, disable accounts, block addresses or change anything in your systems. A person reviews any action it recommends and carries it out in your own tools.",
    "**Code for actions exists, and is locked off.** Hydra has connectors that could carry out an approved action. We keep them switched off in our own settings, which a customer cannot change. A kill switch also stops all actions at once.",
    "**Optional alert triage** can work out which routine alerts could be closed. It starts in a record-only mode that changes nothing. If a customer turned it on, it would only change an alert's status inside Hydra, never one rated critical, and each decision could be reversed.",
  ]),
  ("h3", "How the AI is kept in check"),
  ("ul", [
    "Every verdict must cite the evidence it relies on. Hydra's own detection rules check the model's answer, and Hydra answers \"needs context\" when it cannot decide.",
    "Alert content is treated as untrusted data. The AI is told not to follow instructions found inside an alert, and fixed code decides which tools it can use. This lowers the risk of prompt injection. It does not remove it, which is one reason a person reviews the result.",
    "We do not train AI models on customer data.",
    "The AI service has its own read-only identity. It cannot approve or carry out anything.",
    "Analysts can mark each verdict Agree or Disagree, so disagreements can be reviewed.",
  ]),
  ("h3", "Who can do what"),
  ("ul", [
    "Sign-in is handled by an identity provider, with multi-factor authentication available and enforceable for a whole workspace.",
    "Five roles (viewer, analyst, manager, admin, owner) separate reading, investigating, approving actions and changing configuration.",
  ]),
  ("h3", "Protecting data"),
  ("ul", [
    "Traffic to Hydra uses HTTPS only. Our database and storage encrypt data at rest.",
    "Credentials you store in Hydra to connect your tools are additionally encrypted by Hydra with AES-256-GCM.",
    "Keys and passwords are kept out of our source code and delivered to the services when they run.",
    "Hydra is designed to read alert details, not file contents, email contents, passwords or payment card data.",
  ]),
  ("h3", "Infrastructure and software"),
  ("ul", [
    "Services run in containers as non-root users, and a default-deny network policy blocks traffic between services unless it is explicitly allowed.",
    "Calls from Hydra to an address you configure are checked so they cannot be pointed at private networks or the cloud metadata service.",
    "Changes are made by pull request, and we run the tests before release. The product has more than 900 automated tests, including tests of customer separation and of the safeguards that stop Hydra acting on its own.",
    "Releases use fixed images and roll back automatically if the new version does not start. A database backup is taken before each release. While the hosted installation is running, it is also backed up daily and 14 backups are kept.",
  ]),
  ("h3", "An audit trail"),
  ("ul", [
    "Hydra records what it does, the decisions people make and changes to its settings. Each entry includes the hash of the one before it, so a changed or deleted entry can be detected. You can see your workspace's audit trail.",
  ]),

  ("h2", "In progress"),
  ("ul", [
    "**Separation between customers.** Every record belongs to a workspace and every query is scoped to it. We apply database row-level security and are confirming it is enforced under the application's database account. We will report the result.",
    "**A formal access review** for our own staff's access to production.",
    "**An incident response procedure,** covering how we detect, contain and investigate an incident and how we notify customers and regulators.",
    "**Alerts and monitoring** for crashes, failed sign-ins and unusual traffic, with a rota for who responds.",
    "**Recovery drills.** We plan to test a restore from backup into a clean database at least twice a year. We have not completed the first one.",
    "**Mandatory second review** of every code change, and automatic checks on every pull request. The checks are written, but they are not running on our code host yet, so we run them ourselves.",
    "**Returning and deleting customer data.** We have not yet built and tested one process that covers the live database, backups and long-term AI records. We will agree deletion dates in writing only when we can meet them.",
    "**Dependency updates.** We audit dependencies on each release and are completing an update of our main framework and database packages.",
    "**Our licence.** We are preparing our application to Ghana's Cyber Security Authority for the licence to provide managed cybersecurity services, because we plan to run Hydra for customers ourselves."+company.STEP+"",
    "**Data protection registration.** We are not yet registered with Ghana's Data Protection Commission. We will not handle a customer's personal data before we are.",
  ]),

  ("h2", "Planned, not yet started"),
  ("ul", [
    "**An independent penetration test.**",
    "**ISO 27001 and SOC 2.** We are scoping both. We have not started, and we do not hold either.",
    "**A web application firewall and shared rate limiting** at the network edge. Rate limiting is applied in the application today.",
    "**High availability, point-in-time recovery and agreed recovery targets,** before we offer a service level.",
    "**Deployment inside your own environment, and the split option.** Our own hosted installation is the only setup that exists today. The other two [deployment types](/pages/how-it-works.html#deployment-types) are planned.",
  ]),

  ("h2", "Where your data goes"),
  ("p", "These are the providers our hosted installation would use. No customer data goes to them today."),
  ("table", [["Provider", "What it does", "Where"],
             ["Google Cloud", "Hosts Hydra, its database, storage, backups and the AI models we operate", "United States (Iowa)"],
             ["Clerk", "Sign-in and accounts", "United States"],
             ["Brevo", "Email notifications, only if enabled", "European Union"],
             ["mNotify", "Text-message notifications, only if enabled", "Ghana"],
             ["AbuseIPDB, VirusTotal, Tenable", "Reputation lookups, only for the providers you set up. AbuseIPDB and VirusTotal are sent public IP addresses (VirusTotal also domain names and file hashes), never a private address. Tenable is sent the name or address of a host on the alert", "United States"],
             ["rdap.org and domain registries", "Domain registration date. Domain names found on alerts are sent. On by default; a workspace can switch it off in Settings", "Worldwide (each registry is run in its own country)"],
             ["urlscan.io", "Checks a web address on an alert, only if you turn it on and use your own account. The address is cleaned first", "European Union"],
             ["Jira, ServiceNow or PagerDuty", "Opens a ticket, only if you connect your own account. The ticket contains the alert's title, host, user and Hydra's reasons", "Where your account is held"]]),
  ("p", "If you give Hydra the address of a threat feed, it fetches that list about once an hour. Only that request is sent to the feed's host, and nothing from your workspace goes with it. We do not use Google Vertex AI. When model processing is enabled, the model runs inside our Google Cloud environment. Our customer agreements will say how much notice we give before adding a provider that handles your data."),

  ("h2", "Licensing, stated plainly", "licensing"),
  ("p", "We plan to run Hydra for customers ourselves, under a licence from Ghana's Cyber Security Authority for managed cybersecurity services. As we read the Bank of Ghana's 2026 directive, the security monitoring system an institution subscribes to must be run by a company accredited by the Authority and owned mostly by Ghanaians. That is why we will be the operator and not only the software maker. This is our reading, and a Ghanaian lawyer has not checked it yet."),
  ("p", "Where we are: "+company.STATUS+" Our next steps are registering with the Data Protection Commission and applying for this licence. We do not hold the licence, and we do not run anyone's security operations centre."),
  ("p", OFFER+" We are taking legal advice on which approvals apply, including the rules on hosting data outside Ghana."),

  ("h2", "Report a problem"),
  ("p", "To report a vulnerability or ask a security question, write to security@radiantinnovatech.com. We reply within two business days and will not take action against anyone who reports in good faith."),
 ] + REVIEWED}

HOWITWORKS = {
 "file": "how-it-works",
 "title": "How an AI analyst investigates a security alert | Hydra",
 "description": "What Hydra does with each security alert, what it checks, how the verdict is made, where your data goes, and where its limits are.",
 "blocks": [
  ("h1", "How Hydra investigates an alert"),
  ("lead", "This page explains what Hydra does with each alert, what it checks, how the verdict is made, and where its limits are. We wrote it for a security manager who wants the detail."),
  ("figure", "[[DIAGRAM: four plain boxes joined by arrows. Your tools send the alert. Hydra investigates. Your analysts decide. Your tools act, only when you approve. No glow, no icons that need explaining. Remove this line before publishing.]]",
            "The path of an alert through Hydra."),

  ("h2", "1. The path of an alert"),
  ("ol", [
    "**The alert arrives.** Your monitoring tools send it to Hydra, or Hydra collects it from them. Hydra stores it under your organisation's own workspace and keeps the full original event, not only a summary.",
    "**Hydra checks the event.** It looks at what the event itself shows, using the built-in patterns described in section 2. This step needs no AI and no network.",
    "**Hydra gathers context.** It links the alert to the machine, user and addresses involved, finds other alerts that share them, and reads what your analysts decided about similar alerts before. If a reputation provider is set up for your workspace, Hydra looks up the public addresses, domain names and file hashes on the alert before the AI reads it, and uses what comes back (section 7 says what is sent).",
    "**An AI model writes the verdict.** The model reads everything Hydra gathered and returns one of three verdicts: attack, harmless, or needs a person. It must cite the numbered steps its verdict relies on.",
    "**Hydra's rules check the model.** The rules can overrule the model. Section 3 explains how.",
    "**Hydra saves the result.** The verdict, the evidence score, every step and an audit entry are stored. If the verdict is a likely attack, Hydra can notify the contact you chose and recommend actions for a person to review.",
  ]),

  ("h2", "2. What the built-in checks look for"),
  ("p", "Hydra's built-in checks come in two kinds. Some recognise attack patterns and some recognise routine activity, so the same kind of event can be cleared as well as flagged. Each check names the technique or the normal activity it recognises, so its effect on the score can be explained. Here are eight families, each with a harmless look-alike."),
  ("table", [["What the event looks like", "Why it matters", "A look-alike Hydra treats differently"],
             ["A program in a user's Downloads folder opens the process that holds passwords", "A common way to steal credentials", "Security software reading the same memory is treated as weaker evidence, not as proof either way"],
             ["Word or Excel starts PowerShell or another script program", "A typical sign of a malicious document", "Installed software started by another system program, with nothing odd in its arguments, is treated as routine"],
             ["PowerShell with an encoded command and a hidden window", "Used to hide what a script does", "An ordinary command with readable arguments does not trigger it"],
             ["Shadow copies or backups deleted with built-in tools", "Often the step before ransomware", "This is rarely done for ordinary reasons, so Hydra takes it seriously"],
             ["Failed logons across many accounts from an outside address", "Password spraying", "A few failures on one account from inside the network look like a mistyped password"],
             ["Many Kerberos tickets requested at once with weak encryption", "Kerberoasting, an attack on service accounts", "A single ticket with strong encryption is ordinary service access"],
             ["Someone added to Domain Admins, especially from a machine that is not a domain controller", "Privilege escalation", "Someone added to the ordinary Users group is routine onboarding"],
             ["A program starts listening on an unusual port", "Can be a hidden backdoor", "A vendor agent using a high temporary port is normal"]]),
  ("p", "**Where these checks apply.** Today the built-in checks cover Windows events (Sysmon and the Windows security log), sign-in and account events from Okta, Microsoft Entra ID and Google Workspace, findings from AWS GuardDuty and Google Cloud Security Command Center, and single network connections reported by Suricata, Zeek or a firewall. Those connection checks look at one connection first, for example an address on the internet reaching a computer's remote desktop, and they can also look back over this workspace's own earlier alerts to see a pattern: one computer calling the same address at a steady rhythm, or reaching many computers on one port in a short time. They count only connections that raised an alert here, not a full flow log, and they say so in the answer. For Linux hosts Hydra relies on the AI model and the evidence it gathers, because we have not yet written built-in checks for them."),

  ("h2", "3. How the verdict is made"),
  ("p", "There are three verdicts: **attack** (a true positive), **harmless** (a false positive), and **needs a person** (needs context). The AI model proposes one. Hydra's rules then check it."),
  ("ul", [
    "If the event shows a strong attack pattern, the model cannot dismiss it. A model that says \"harmless\" is overruled and the alert goes to a person.",
    "If the event matches routine activity and shows no attack pattern, the model's \"harmless\" is accepted only with evidence cited.",
    "A verdict with no cited evidence becomes \"needs a person\". So does any verdict whose citations do not point to real steps.",
    "If the evidence is thin, a model that says \"attack\" is not accepted on its own. The verdict becomes \"needs a person\".",
    "The AI never sets the evidence score. Hydra calculates it.",
  ]),
  ("p", "If the AI model is unavailable, Hydra does not make up a verdict. The alert waits, and an analyst can press Run investigation."),

  ("h2", "4. The evidence score"),
  ("p", "Every verdict has an evidence score from 0 to 100. It measures how much evidence points to an attack. It is not a probability, and a score of 95 does not mean \"right 95 times out of 100\"."),
  ("p", "The score starts low and adds up evidence. It rises when the event itself shows attack patterns, when other alerts on the same machine or user agree, and when a reputation lookup flags an address or file. It falls when the event matches routine activity, or when your analysts have often called this alert harmless. Each factor is listed beside the score, so you can see why it is what it is."),
  ("p", "One event cannot reach the top of the scale on its own. Going higher needs something outside the event to agree, such as a related alert."),

  ("h2", "5. Actions and approvals"),
  ("p", "Hydra can recommend isolating a computer, disabling an account, resetting a user's sessions, blocking an address, or revoking a cloud access key, depending on where the alert came from. Your team then carries it out."),
  ("ul", [
    "**Advice-only today.** Hydra does not run any of these actions. It records your team's decision, and your team acts in your own tools.",
    "**Only some roles can approve.** Managers, admins and owners can. Analysts and viewers cannot.",
    "**Every decision is logged** in an audit trail in which a changed or deleted entry can be detected.",
    "**What the code could do later.** Connectors that carry out an approved action exist, with a kill switch and a way to undo most actions. We keep them locked off, and we have not used them for a customer. Turning them on would need testing, a written agreement and the approvals that apply.",
  ]),

  ("h2", "6. What else an analyst can do"),
  ("ul", [
    "**Ask questions about an alert** in a chat. The assistant is told to rely on the alert's evidence and never to claim that an action was taken.",
    "**Produce an incident report** from an alert, review it, and export it as a PDF.",
    "**Mark a verdict agree or disagree.** Those marks feed how often Hydra's calls match your analysts' calls, and the false-positive rate it uses next time.",
  ]),

  ("h2", "7. Where your data goes"),
  ("p", "No customer data reaches Hydra today. Our own installation is set up on Google Cloud in Iowa, in the United States, and we switch it off when we are not testing. When it runs with a model, the model is an open one that we operate there. We do not use Vertex AI or send alerts to another hosted model provider, and we do not train models on customer data. Hydra is designed to read alert details, not file contents, email contents, passwords or payment card data. Whether your institution may host this data outside Ghana has to be confirmed before any evaluation. The full list of providers is on our [Security page](/pages/security.html)."),
  ("p", "Two kinds of lookup can leave that environment. If you set up a reputation provider, Hydra sends it public IP addresses, domain names and file hashes from an alert, and never a private address (the exception is Tenable, which is sent the name or address of a host so it can return that host's known vulnerabilities). Hydra also checks when a domain name on an alert was registered, by asking the public registration service at rdap.org; that is on unless you switch it off in Settings. Each of these is described, with what it sends, in the Compliance Pack report of your workspace."),

  ("h2", "8. How you can run it: three deployment types", "deployment-types"),
  ("p", "Every institution's rules about where its security data may live are different. We are building Hydra so a bank can pick the answer that fits its own. Only the first exists today, and only for our own tests."),
  ("ul", [
    "**Type 1: hosted by us, alerts pushed out.** This is how our test installation works. Your tools (Wazuh, Splunk, Microsoft Sentinel and others) would send Hydra a copy of each alert over an encrypted connection to the installation described in section 7. It is the fastest way to start, if the rules that apply to you allow the data to leave.",
    "**Type 2: inside your environment.** The same Hydra would run inside your data centre or your own cloud account. Alerts, evidence and the AI model would all stay within your boundary, with nothing phoning home. It is meant for the strictest rules: no data crosses your edge. You would provide the servers; we would help set it up and support it.",
    "**Type 3: split.** A light control plane would stay with us (updates, licensing), while your alerts and evidence stay in your environment. It would suit teams that want our operational support without moving their data. It has the most moving parts of the three.",
  ]),
  ("p", "Types 2 and 3 are plans. We have no live customer deployment of any type."),

  ("h2", "9. Connectors, and how far each has got", "connectors"),
  ("table", [["Stage", "Tools"],
             ["**Tested in our lab.** Real events from the tool have reached Hydra.", "Wazuh, Okta, CrowdStrike Falcon, Splunk, and a relay for on-premises Active Directory"],
             ["**Built, not proven.** The code exists, most of it with automated tests, but we have not confirmed it with real events.", "Microsoft Sentinel, Microsoft Defender, Microsoft Entra ID, Google Workspace, AWS GuardDuty, Google Cloud, Palo Alto Networks. For opening tickets: Jira, ServiceNow, PagerDuty"],
             ["**On our list, not built.**", "SentinelOne, VMware Carbon Black, Cisco Umbrella, Fortinet, Elastic, Sumo Logic, Qualys"]]),

  ("h2", "10. What Hydra does not do yet"),
  ("ul", [
    "**Linux hosts.** We have not written built-in checks for them yet.",
    "**Full network records.** The network checks see only connections that raised an alert in this workspace, not your full flow log.",
    "**Searches in your tools.** Hydra can run fixed, read-only searches in Wazuh during an investigation. They are off by default, limited and recorded, and the AI model never writes a query. We have tested this only in our lab.",
    "**Real-world accuracy.** Our latest test is a narrow lab test, not a production estimate. [Read it in full](/pages/our-test-results.html).",
    "**A managed service.** We do not run anyone's security monitoring. That plan waits for our licence.",
  ]),

  ("h2", "11. What we are working on next"),
  ("p", "These are plans, not features, and we are not giving dates."),
  ("ul", [
    "Read-only searches of Microsoft Defender and CrowdStrike Falcon, in the same way as Wazuh today.",
    "Built-in checks for Linux hosts, and network checks that go further across alerts. They already see a steady rhythm or a sweep inside this workspace's own alerts; next is what is normal for a destination over time, which needs the per-host and per-address history we are building.",
    "Threat hunts that run on a schedule you choose. Today the only automatic hunt is the hourly check of a threat feed you provide.",
    "An operated service: once we hold our licence, we plan to run Hydra for you, with our analysts handling the alerts that need a person.",
  ]),
  CTA,
 ] + REVIEWED}

RESULTS = {'file': 'our-test-results',
 'title': 'AI SOC test results and model comparison | Hydra',
 'description': 'Compare Hydra with Qwen3.8-27B, Foundation-Sec 8B and Granite 4.1 3B. Matched lab runs, earlier results, and '
                'the limits of each test.',
 'blocks': [('h1', 'Our model comparisons'),
            ('lead',
             'We tested Hydra with Qwen3.8-27B, Foundation-Sec 8B and Granite 4.1 3B. Below are the comparisons on matching '
             'cases, followed by the earlier 42-alert test. Different case sets and engine versions cannot be ranked as one '
             'accuracy score.'),
            ('p',
             '**These are controlled internal evaluations, not production accuracy.** The 277-case test covers one family of '
             'attack, and we prepared the cases and labels ourselves.'),
            ('small',
             'Latest Qwen runs measured 25 October 2026; earlier comparison reported 17 October 2026. These are '
             'Hydra system results unless marked model-only.'),
            ('h2', 'Qwen and Foundation-Sec on the same 277 cases'),
            ('p',
             'These engine v2 runs used the same 26 attacks and 251 harmless alerts, with behaviour rules and guards enabled. '
             'Program evidence has a favourable history baseline that separates the classes by construction, so those results '
             'are upper bounds. Host evidence avoids that particular flaw but still uses narrow lab recordings.'),
            ('table',
             [['Model and evidence', 'Attacks confirmed', 'Harmless cleared', 'Attacks dismissed', 'False alarms'],
              ['Qwen3.8-27B, program evidence (upper bound)', '23 of 26', '204 of 251', '0', '0'],
              ['Foundation-Sec 8B, program evidence (upper bound)', '23 of 26', '64 of 251', '0', '0'],
              ['Qwen3.8-27B, host evidence', '21 of 26', '208 of 251', '0', '0'],
              ['Foundation-Sec 8B, host evidence', '23 of 26', '60 of 251', '0', '0']]),
            ('p',
             'All remaining cases went to a person. With program evidence, Qwen left 3 attacks and 47 harmless alerts to a '
             'person; Foundation-Sec left 3 attacks and 187 harmless alerts. With host evidence, Qwen left 5 attacks and 43 '
             'harmless alerts; Foundation-Sec left 3 attacks and 191 harmless alerts. No case had an execution error in these '
             'four runs.'),
            ('p',
             'Qwen cleared more harmless alerts in these runs. With host evidence, Foundation-Sec confirmed two more attacks. '
             'These are Hydra system outcomes after code checks, not standalone model accuracy. Granite was not measured on this '
             '277-case set.'),
            ('link',
             'Download the matched model comparison and run-file hashes (JSON)',
             '/assets/results/model-comparison-2026-10.json'),
            ('h2', 'Qwen on the same alerts, three evidence settings'),
            ('p',
             'Each setting used the same 277 recorded cases: 26 attacks and 251 harmless alerts. The behaviour rules, dismissal '
             'guard and evidence checks were enabled in all three runs. A case sent to a person is neither a confirmed attack '
             'nor a cleared alert.'),
            ('table',
             [['Final outcome', 'Program evidence (upper bound)', 'Host evidence', 'No Wazuh evidence'],
              ['Attacks confirmed', '23 of 26', '21 of 26', '11 of 26'],
              ['Attacks sent to a person', '3 of 26', '5 of 26', '15 of 26'],
              ['Attacks dismissed as harmless', '0 of 26', '0 of 26', '0 of 26'],
              ['Harmless alerts cleared', '204 of 251', '208 of 251', '224 of 251'],
              ['Harmless alerts sent to a person', '47 of 251', '43 of 251', '27 of 251'],
              ['Harmless alerts called attacks', '0 of 251', '0 of 251', '0 of 251'],
              ['Cases with an execution error', '0 of 277', '0 of 277', '0 of 277']]),
            ('p',
             '**Program evidence** describes the history of the program involved. **Host evidence** describes activity on the '
             'machine. **No Wazuh evidence** omits those recorded tool results; Hydra still has the alert and its code-based '
             'checks. Clearing more harmless alerts is only one part of the result: without Wazuh evidence, fewer attacks were '
             'confirmed and more were left to a person.'),
            ('h2', 'Why the program-evidence result is an upper bound'),
            ('p',
             "The injected history was built from the recordings' harmless events. Attack programs therefore appeared new, while "
             'harmless programs with history appeared familiar. This separates the two classes by construction. Real '
             'environments also have new harmless programs and attacks using familiar programs. We have not yet measured that '
             'fairer mix.'),
            ('p',
             'The host-evidence run does not have that particular separation. It confirmed 21 of 26 attacks and cleared 208 of '
             '251 harmless alerts, with none dismissed and no false alarms in the sample. It still uses activity from the period '
             'around an attack and repetitive lab background, so it is not a production estimate either.'),
            ('h2', 'What we ran'),
            ('ul',
             ['**Model configuration:** Qwen3.8-27B, FP8 (8-bit), thinking switched off, served with vLLM on one NVIDIA A100 40 '
              'GB.',
              '**Investigation:** Hydra engine v2, with fixed questions, recorded tool evidence, code-based confidence and '
              'guards, and checks on evidence quotes.',
              '**Cases:** recorded Windows attack-log cases from seven lab campaigns, covering one attack family. The harmless '
              'alerts are background activity from the lab, not customer traffic.',
              '**Runs:** one run per evidence setting, on the same 277 cases. No model was rerun to prepare this publication.',
              '**Verification:** the published counts were recomputed from the individual saved outcomes. They are final Hydra '
              "decisions, not the model's unchecked answers."]),
            ('h2', 'The development and test split'),
            ('p',
             'The rules and checks were developed on the development half. For the program-evidence run, the benchmark split, '
             'recomputed on the full case set, gives the following results. Both halves share the favourable program-history '
             'setup, so the test half does not remove that limitation.'),
            ('table',
             [['Split', 'Attacks confirmed', 'Harmless cleared', 'Attacks dismissed', 'False alarms'],
              ['Development', '13 of 14', '100 of 126', '0', '0'],
              ['Test', '10 of 12', '104 of 125', '0', '0']]),
            ('h2', 'What these results do not prove'),
            ('ul',
             ['**Zero observed errors is not a guarantee.** There are only 26 attack cases. No attacks dismissed in this sample '
              'does not establish a zero dismissal rate in use.',
              '**This is a narrow lab test.** It does not establish performance across other attack families, operating systems, '
              'cloud alerts or customer environments.',
              '**These are system results.** The model, behaviour rules and guards work together. The counts should not be '
              "presented as Qwen's standalone accuracy.",
              '**It is not an independent evaluation.** The team prepared the cases and labels. External relabelling and '
              'adversarial review are still needed.',
              "**Each configuration was run once.** We have not measured Qwen's variation across repeated runs here.",
              '**It is not a bank burst test.** These counts do not establish production capacity, response-time guarantees or '
              'cost per customer.',
              '**It is not a live service.** No customer uses this configuration, and the model servers are switched off '
              'between tests.']),
            ('h2', 'What comes next'),
            ('p',
             'We plan a fairer history baseline, independent review of labels and rules, and a separate burst test.'),
            ('link', 'Download the aggregate results and run-file hashes (JSON)', '/assets/results/qwen-2026-10-25.json'),
            CTA,
            ('h2', 'Earlier comparison: 42 alerts, October 2026'),
            ('p',
             'These previously published results are retained for comparison. They use 18 attacks and 24 harmless alerts, with a '
             'different setup from the newer test. Qwen was not measured on this set. Granite was run before the later fixes, so '
             'this is not a controlled ranking of all three models.'),
            ('h2', 'The test'),
            ('ul',
             ['**42 alerts:** 18 real attacks and 24 harmless look-alikes.',
              '**20 from recorded real-world data.** These come from public attack recordings (OTRF Security-Datasets, MIT '
              "licence). The attack tool's own events are labelled as attacks. The other events from the same recordings are "
              'labelled harmless.',
              '**22 we wrote ourselves** from well-known attack and normal patterns: a Word document starting PowerShell, '
              'Kerberoasting, password spraying, backup software, patching, VPN logons and so on.',
              '**Titles and severity do not give away the answer.** Alerts are titled and rated by the rule that fired, never by '
              'the label, and a test checks that severity does not separate attacks from harmless alerts within a rule.',
              "**A new customer's situation.** We removed anything a brand-new customer would not have yet: stored reputation "
              'lookups, related alerts and analyst history.']),
            ('h3', 'How we score it'),
            ('table',
             [['Measure', 'What it means'],
              ['Attacks flagged', 'Real attacks Hydra called an attack'],
              ['Attacks dismissed', 'Real attacks Hydra called harmless. This is the dangerous mistake. The target is zero.'],
              ['Harmless alerts cleared', 'Harmless alerts Hydra called harmless: the noise it removes'],
              ['Harmless alerts called attacks', 'False alarms'],
              ['Left to a person', 'Alerts Hydra said needs a person, whichever the truth']]),
            ('h2', 'The results'),
            ('table',
             [['Set-up', 'Attacks flagged', 'Harmless cleared', 'Attacks dismissed', 'Harmless called attacks', 'Time per alert'],
              ["Hydra's built-in checks only, no AI", '13 of 18', '19 of 24', '0', '0', 'Under a second'],
              ['Checks plus Foundation-Sec 8B (open model, one NVIDIA L4 GPU)', '13 of 18', '19 of 24', '0', '0', '28 seconds'],
              ['Checks plus Granite 4.1 3B (small open model, a laptop), run before our latest fixes',
               '12 of 18',
               '19 of 24',
               '0',
               '0',
               '25 seconds']]),
            ('p', 'Every attack Hydra did not flag was passed to a person as "needs a person". None was called harmless.'),
            ('h3', 'What the AI alone does without the checks'),
            ('table',
             [['AI model on its own', 'Attacks flagged', 'Attacks dismissed', 'Harmless called attacks'],
              ["Granite 4.1 3B, given Hydra's behaviour analysis", '16 of 18', '2 of 18', '1 of 24'],
              ['Granite 4.1 3B, without the behaviour analysis', '16 of 18', '1 of 18', '15 of 24'],
              ['Foundation-Sec 8B, given the behaviour analysis', '18 of 18', '0 of 18', '0 of 24']]),
            ('p',
             'In this earlier test, the small model on its own dismissed real attacks. The model-only table and guarded system '
             'table measure different things. No Gemini result is included in this comparison.'),
            ('h2', 'The five attacks it did not flag'),
            ('p', 'We list them because you should know where the checks are weak.'),
            ('ul',
             ['A credential-stealing tool, seen only as a program starting.',
              'A command that gathers information about the system and its accounts.',
              'A program listening for network connections.',
              'Two reads of stored Windows credentials.']),
            ('p',
             'Each of these scored too low for Hydra to call an attack in that earlier run, so each went to a person. These '
             'failure cases belong to the 42-alert test, not the newer 277-case test.'),
            ('p',
             'Five harmless alerts were also left to a person rather than cleared: two ordinary logons, two process starts and '
             'one registry change.'),
            ('h2', 'What this test does not show'),
            ('ul',
             ['**We wrote 22 of the 42 cases,** knowing which checks existed. That flatters the result.',
              '**Nobody outside the company has relabelled it.** The labels are ours.',
              '**We tuned the checks while looking at half of the alerts.** We scored the other half once, with the checks '
              'frozen: 3 of 6 attacks flagged and 5 of 9 harmless cleared. We then fixed two bugs, so the current figures on '
              'that half (4 of 6 and 6 of 9) are no longer a clean test.',
              '**It covers Windows events only.** It says nothing about Okta, AWS, Google Cloud or Linux alerts.',
              '**The recordings are small and from 2020.** Each has between 68 and 122 events.',
              '**One computer, two small models.** Results with other models or hardware will differ.',
              '**It does not test the reputation lookups or analyst history,** because a new customer has neither.',
              '**It shows the checks work on these patterns.** It does not show how Hydra will do on your alerts.',
              '**It is small.** Zero dismissed among 18 attacks does not prove a zero dismissal rate in use.'])]}

ABOUT = {
 "file": "about",
 "title": "About Hydra: four people building an AI analyst in Accra",
 "description": "Four people in Accra building an AI analyst for security teams. How Hydra started, who does what, and what we have not done yet.",
 "blocks": [
  ("h1", "We are four people from Ghana who think analysts deserve better tools."),
  ("lead", "We build Hydra in Accra. Here is who we are, what we believe, and what we have not done yet."),

  ("h2", "Why we are building this"),
  ("p", "Hydra started with Samuel. During a cybersecurity internship at one of Ghana's leading telecommunications companies, he investigated alerts and saw how much of an analyst's day goes on ones that turn out to be nothing, and how hard it is to show afterwards why a call was made. He then built the original investigation engine on his own, in his homelab."),
  ("p", "Samuel: \"I had a huge list of alerts to sort through, and it took me five days. I built a prototype of our current investigation engine in my homelab.\""),
  ("p", "Christian, Priscilla and Jojo joined him to turn it into a company and a product that institutions can rely on."),

  ("h2", "What we believe"),
  ("ul", [
    "**Show the evidence.** A verdict nobody can check is a guess.",
    "**A person decides.** Hydra recommends. People approve.",
    "**Say what is true.** That includes what we have not done yet.",
  ]),

  ("h2", "The founders"),
  ("figure", "[[PHOTO: one real photo of the four of you. Then one portrait each, same crop and same light. Remove this line before publishing.]]",
             "[[Caption: names left to right, and where and when it was taken.]]"),
  ("h3", "Samuel N. K. A. Maclar, co-founder and CEO"),
  ("p", "Cybersecurity, University of Mines and Technology. Created the original investigation engine and leads its technical direction. Responsible for company strategy, product and fundraising, and contributes to engineering, AI and security."),
  ("h3", "Christian Dwamena Agyapong, co-founder and CTO"),
  ("p", "Computer Science and Engineering, University of Ghana; machine learning certified. Now moving into cybersecurity. Responsible for platform architecture, engineering and AI."),
  ("h3", "Priscilla Anane, co-founder and CFO"),
  ("p", "Banking and Finance, KNUST, on the investment-banking track, with experience at CAL Asset Management. Responsible for finance, budgets and company records."),
  ("h3", "Jojo K. O. Boateng, co-founder and security lead"),
  ("p", "Cybersecurity, University of Mines and Technology. Responsible for detection logic, threat modelling and independent security validation of the product."),

  ("h2", "What we have not done yet"),
  ("ul", [
    "Hydra has no paying customers and no live customer deployments.",
    "We do not have a Cyber Security Authority licence. Applying for it is one of our next steps, because we plan to run Hydra for customers ourselves.",
    "We are not yet registered with Ghana's Data Protection Commission. That is our other next step.",
    "We do not hold ISO 27001 or SOC 2. Both are planned and not started.",
    "Nobody outside the company has tested our accuracy. [Our test results](/pages/our-test-results.html) say exactly what we have measured and what we have not.",
  ]),
  ("p", "We will update this list as things change."),

  ("h2", "The company"),
  ("p", company.INTRO + company.DETAILS),
  CTA,
 ] + REVIEWED}

CONTACT = {
 "file": "talk-to-us",
 "title": "Book a discovery call with the Hydra team",
 "description": "Tell us how your security team works today. A founder usually replies within two working days.",
 "blocks": [
  ("h1", "Book a discovery call"),
  ("lead", "Tell us a little about how your team works today. A founder will read it and write back to arrange a time, usually within two working days. On the call we can show you Hydra investigating an alert from our lab."),
  ("form", "contact-form", [
    ("Your name", "name", "text", True, None),
    ("Work email", "email", "email", True, None),
    ("Organisation", "organisation", "text", True, None),
    ("Your role", "role", "text", True, None),
    ("How does your team monitor today?", "monitoring", "select", False, ["Wazuh", "Splunk", "Microsoft (Defender or Sentinel)", "CrowdStrike", "Another tool", "We do not yet", "Not sure"]),
    ("Anything you want us to know (optional)", "message", "textarea", False, None),
    ("I agree that Hydra may contact me about this request. We use your details only to reply. [Privacy Policy](/pages/privacy.html)", "consent", "checkbox", True, None),
  ], "Request a call", True),
  ("state", "success", "Thank you. We have your note, and a founder will write back, usually within two working days. If it is urgent, call 050 455 5100."),
  ("state", "error", "That did not send. Please try again, or write to samuelmaclar@radiantinnovatech.com."),

  ("h2", "What happens next"),
  ("ol", [
    "A founder reads your message.",
    "We write back, usually within two working days, to suggest a time.",
    "We talk for about 30 minutes. You can ask us anything, including the uncomfortable questions.",
  ]),
  ("p", OFFER),

  ("h2", "Other ways to reach us"),
  ("ul", [
    "Security teams: Samuel Maclar, 050 455 5100, samuelmaclar@radiantinnovatech.com.",
    "Investors and partners: Samuel Maclar, samuelmaclar@radiantinnovatech.com.",
    "To report a security problem: security@radiantinnovatech.com. See our [Security page](/pages/security.html).",
  ]),
 ] + REVIEWED}

EARLY = {
 "file": "early-access",
 "title": "Early access to Hydra, the AI security analyst",
 "description": "Register interest in a future six-week evaluation of Hydra. It is not open yet, and joining the list is not a commitment.",
 "blocks": [
  ("h1", "Register interest in an evaluation"),
  ("lead", "We plan to run six-week evaluations of Hydra with a small number of security teams. They are not open yet. Tell us who you are and we will talk to you first."),

  ("h2", "What an evaluation would be"),
  ("ul", [
    "Hydra would read your alerts for six weeks and write down what it would conclude.",
    "It would change nothing in your systems. Your analysts would work as normal.",
    "Every week we would show you where Hydra and your analysts agreed and where they did not, and why.",
    "At the end you would get a written report and decide what to do next.",
    "We plan to offer it free to our first partners.",
  ]),
  ("p", OFFER),
  ("p", "Joining the list is not a commitment from you or from us, and we cannot give a start date today."),
  ("link", "How we work with a new team", "/pages/working-with-us.html"),

  ("form", "early-access-form", [
    ("Your name", "name", "text", True, None),
    ("Work email", "email", "email", True, None),
    ("Job title", "title", "text", True, None),
    ("Organisation", "organisation", "text", True, None),
    ("Country", "country", "text", True, None),
    ("What best describes you?", "role_type", "select", True, ["Security analyst", "Security engineer", "Threat hunter", "Head of security or CISO", "Managed security provider", "Other"]),
    ("What would you want Hydra to help with? (optional)", "use_case", "textarea", False, None),
    ("I agree to be contacted about Hydra evaluations. We only email about this. [Privacy Policy](/pages/privacy.html)", "consent", "checkbox", True, None),
  ], "Join the list", True),
  ("state", "success", "Thank you. You are on the list. A founder will write to you at the address you gave."),
  ("state", "error", "That did not send. Please try again, or write to samuelmaclar@radiantinnovatech.com."),

  ("p", "Investors and advisers: please [write to us directly](/pages/contact.html) instead of using this form."),
 ] + REVIEWED}
