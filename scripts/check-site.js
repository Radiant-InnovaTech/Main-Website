#!/usr/bin/env node
// Checks the public pages before they are published. Run: node scripts/check-site.js
// It fails (exit 1) if any page still has a [[placeholder]], is waiting for legal review, makes a claim we have
// decided not to make, links to a page or file that does not exist, or lacks a title, description or single h1.
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..', 'public-site');
const BANNED = [
  'In-VPC', 'in-VPC', 'WORM', 'HIPAA', 'HSM-', 'constellation', 'Constellation', 'reasoning core', 'operational intelligence',
  'persistent operational memory', 'Blueprint Demo', '<1 min', '< 1 min', 'under 60 seconds', '97.3%', '1.2M events', 'SOC 2 Type II',
  'not provided for reward', 'section 49', 'can start before we are licensed', 'shadow evaluations can start', 'pilots in the pipeline', 'Production now runs', 'Confidence 62/100', 'nobody pays us', 'military-grade', 'seamless', 'cutting-edge', 'world-class', 'Radiant', 'InnovaTech', 'Innovatech', 'Nexus', 'Telecel', // Telecel is not to be named; the rest are the old names; the domain is lower case, so it passes
];
const SITE = 'https://radiantinnovatech.com';
const failures = { company: [], dataprotection: [], review: [], seo: [], placeholders: [], legal: [], claims: [], links: [], structure: [], voice: [] };

function walk(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
    const p = path.join(dir, e.name);
    return e.isDirectory() ? walk(p) : [p];
  });
}
const rel = (p) => path.relative(ROOT, p);
const files = walk(ROOT);
const pages = files.filter((f) => f.endsWith('.html'));
const texts = files.filter((f) => /\.(html|txt|xml)$/.test(f));

function resolves(href) {
  let h = href.split('#')[0].split('?')[0];
  if (!h || h.startsWith('/api/') || h.startsWith('/admin')) return true;
  const target = h.endsWith('/') ? path.join(ROOT, h, 'index.html') : path.join(ROOT, h);
  return fs.existsSync(target);
}

for (const f of texts) {
  const t = fs.readFileSync(f, 'utf8');
  if (/\[\[/.test(t)) failures.placeholders.push(`${rel(f)}: ${(t.match(/\[\[/g) || []).length} placeholder(s) left`);
  if (/LEGAL-REVIEW-PENDING/.test(t)) failures.legal.push(`${rel(f)}: waiting for legal review`);
  if (/INCORPORATION-DETAILS-PENDING/.test(t)) failures.company.push(`${rel(f)}: needs the certificate details; fill in site-src/company.py first`);
  if (/DATA-PROTECTION-REGISTRATION-PENDING/.test(t)) failures.dataprotection.push(`${rel(f)}: collects personal data; fill in DPC_NUMBER in site-src/company.py or pause the forms`);
  if (/incorporated in Ghana/i.test(t) && /INCORPORATION-DETAILS-PENDING/.test(t)) failures.company.push(`${rel(f)}: says we are incorporated before the certificate details are in`);
  for (const b of BANNED) {
    if (t.includes(b)) failures.claims.push(`${rel(f)}: contains "${b}"`);
  }
  if (f.endsWith('.html') && /—/.test(t)) failures.voice.push(`${rel(f)}: contains an em dash`);
}

for (const f of pages) {
  if (f.includes(`${path.sep}admin${path.sep}`)) continue;
  const t = fs.readFileSync(f, 'utf8');
  if (!/<title>[^<]{5,}<\/title>/.test(t)) failures.structure.push(`${rel(f)}: missing title`);
  if (!/<meta name="description" content="[^"]{30,}"/.test(t)) failures.structure.push(`${rel(f)}: missing meta description`);
  const h1 = (t.match(/<h1[ >]/g) || []).length;
  if (h1 !== 1) failures.structure.push(`${rel(f)}: ${h1} h1 elements (want 1)`);
  for (const m of t.matchAll(/(?:href|src)="(\/[^"]*)"/g)) {
    if (!resolves(m[1])) failures.links.push(`${rel(f)}: ${m[1]} does not exist`);
  }
  for (const m of t.matchAll(/href="#"/g)) failures.links.push(`${rel(f)}: a link goes to #`);
}

// Search engines: every page either asks not to be listed, or is complete and in the sitemap.
const sitemap = fs.readFileSync(path.join(ROOT, 'sitemap.xml'), 'utf8');
const listed = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]);
const titles = new Map();
for (const f of pages) {
  const t = fs.readFileSync(f, 'utf8');
  const url = `${SITE}/${rel(f).replace(/(^|\/)index\.html$/, '$1')}`;
  if (/<meta name="robots" content="noindex/.test(t)) {
    if (listed.includes(url)) failures.seo.push(`${rel(f)}: noindex, but in the sitemap`);
    continue;
  }
  const say = (m) => failures.seo.push(`${rel(f)}: ${m}`);
  const title = (t.match(/<title>([^<]+)<\/title>/) || [])[1] || '';
  const desc = (t.match(/<meta name="description" content="([^"]*)"/) || [])[1] || '';
  const len = (s) => s.replace(/&[^;]+;/g, "'").length;
  if (len(title) > 62) say(`title is ${len(title)} characters (want 62 or fewer)`);
  if (len(desc) > 160) say(`description is ${len(desc)} characters (want 160 or fewer)`);
  if (titles.has(title)) say(`same title as ${titles.get(title)}`);
  titles.set(title, rel(f));
  if (!t.includes(`<link rel="canonical" href="${url}">`)) say('canonical link is missing or wrong');
  if (!listed.includes(url)) say('not in the sitemap');
  const og = (t.match(/property="og:image" content="([^"]+)"/) || [])[1];
  if (!og || !fs.existsSync(path.join(ROOT, og.replace(SITE, '')))) say('share picture is missing');
  if (/<img(?![^>]*\balt=)/.test(t)) say('a picture has no alt text');
  const ld = (t.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/) || [])[1];
  try { JSON.parse(ld)['@graph'].length; } catch { say('structured data is missing or not valid JSON'); }
}
for (const u of listed) if (!resolves(u.replace(SITE, ''))) failures.seo.push(`sitemap.xml: ${u} does not exist`);

if (!pages.some((f) => /Last reviewed: /.test(fs.readFileSync(f, 'utf8')))) failures.review.push('no page says when it was last reviewed; fill in REVIEWED in site-src/company.py after a real review');

let bad = 0;
for (const [k, list] of Object.entries(failures)) {
  if (!list.length) { console.log(`ok    ${k}`); continue; }
  bad += list.length;
  console.log(`FAIL  ${k}`);
  for (const l of list) console.log(`        ${l}`);
}
console.log(bad ? `\n${bad} problem(s). Fix them before publishing.` : '\nAll checks passed.');
process.exit(bad ? 1 : 0);
