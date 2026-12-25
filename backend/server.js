'use strict';

// ─── Load .env first (must be before any other require that reads env vars) ───
require('dotenv').config();

const express      = require('express');
const cors         = require('cors');
const helmet       = require('helmet');
const compression  = require('compression');
const morgan       = require('morgan');
const { v4: uuidv4 } = require('uuid');
const jwt          = require('jsonwebtoken');
const rateLimit    = require('express-rate-limit');
const store        = require('./store');
const path         = require('path');
const crypto       = require('crypto');

// ─────────────────────────────────────────────────────────────────────────────
//  CONFIG
// ─────────────────────────────────────────────────────────────────────────────
const PORT       = parseInt(process.env.PORT || '3000', 10);
const JWT_SECRET = process.env.JWT_SECRET;
const NODE_ENV   = process.env.NODE_ENV || 'development';

if (!JWT_SECRET) {
  console.error('[FATAL] JWT_SECRET environment variable is not set. Refusing to start.');
  process.exit(1);
}

// Brevo transactional email HTTP API (same integration the main NEXUS app
// uses in backend/src/lib/escalation.ts -- switched from SMTP because the
// SMTP_USER/SMTP_PASS credentials were never valid (every send failed with
// "535 Authentication failed", silently, since deploy -- including admin
// OTP login codes).
const BREVO_API_KEY = process.env.BREVO_API_KEY;
const SMTP_FROM = process.env.SMTP_FROM || 'no-reply@radiantinnovatech.com';

// Internal team addresses notified on every new signup
const INTERNAL_NOTIFY = [
  'samuelmaclar@radiantinnovatech.com',
  'info@radiantinnovatech.com',
  'christiandwamena@radiantinnovatech.com',
];

// Named administrators only. A company-domain mailbox is not automatically an administrator.
const ADMIN_EMAILS = new Set((process.env.ADMIN_EMAILS || '')
  .split(',').map(email => email.trim().toLowerCase()).filter(Boolean));
if (NODE_ENV === 'production' && ADMIN_EMAILS.size === 0) {
  console.error('[FATAL] ADMIN_EMAILS is empty. Refusing to expose an admin login with no allowlist.');
  process.exit(1);
}
function isAdminEmail(email) {
  return ADMIN_EMAILS.has(String(email || '').trim().toLowerCase());
}

// CORS origins
const ALLOWED_ORIGINS = process.env.ALLOWED_ORIGINS
  ? process.env.ALLOWED_ORIGINS.split(',').map(o => o.trim())
  : [
      'http://localhost:3000',
      'http://localhost:8080',
      'https://radiantinnovatech.com',
      'https://www.radiantinnovatech.com',
    ];

// OTP TTL in milliseconds (10 minutes)
const OTP_TTL_MS = 10 * 60 * 1000;

// The Axis Sprint pilot form. The same file draws the page (site-src/build_site.py), so the questions and
// options accepted here are exactly the ones shown.
const PILOT_SPEC   = require('./pilot-form.json');
const PILOT_FIELDS = PILOT_SPEC.sections.flatMap(s => s.fields.map(f => ({ ...f, section: s.title })));
const pilotLabel   = f => f.shortLabel || f.label;

// ─────────────────────────────────────────────────────────────────────────────
//  DATABASE: see store.js (DATA_STORE=firestore in production, a SQLite file for local work)
// ─────────────────────────────────────────────────────────────────────────────
console.log('[DB] Using', store.name);

// Retention. The privacy notice says form entries are deleted 12 months after they are sent.
const RETENTION_MONTHS = 12;
async function purgeOldSubmissions() {
  try {
    const { contacts, waitlist, pilots, audits } = await store.purge(RETENTION_MONTHS);
    const scrubbed = await store.scrubAuditPii();
    if (contacts || waitlist || pilots || audits || scrubbed) console.log(`[RETENTION] Deleted ${contacts} contact, ${waitlist} early-access, ${pilots} pilot and ${audits} audit records; scrubbed ${scrubbed} audit records`);
  } catch (err) {
    console.error('[RETENTION] Purge failed:', err.message);
  }
}
purgeOldSubmissions();
setInterval(purgeOldSubmissions, 24 * 3600 * 1000).unref();

// ─────────────────────────────────────────────────────────────────────────────
//  EMAIL (Brevo transactional email HTTP API)
// ─────────────────────────────────────────────────────────────────────────────
if (!BREVO_API_KEY) {
  console.warn('[EMAIL] BREVO_API_KEY not set — email will be disabled. Set it in .env');
}

// ─────────────────────────────────────────────────────────────────────────────
//  EXPRESS APP
// ─────────────────────────────────────────────────────────────────────────────
const app = express();

// Trust proxy (important when behind Nginx on Lightsail)
app.set('trust proxy', 1);

// Preview gate: when PREVIEW_PASSWORD is set (never on the live site), every request needs it
// (browser sign-in box, any user name) and search engines are told to stay away.
if (process.env.PREVIEW_PASSWORD) {
  const want = Buffer.from(process.env.PREVIEW_PASSWORD);
  app.use((req, res, next) => {
    res.set('X-Robots-Tag', 'noindex, nofollow');
    const given = Buffer.from((Buffer.from((req.headers.authorization || '').slice(6), 'base64').toString().split(':').slice(1).join(':')));
    if (given.length === want.length && crypto.timingSafeEqual(given, want)) return next();
    res.set('WWW-Authenticate', 'Basic realm="Hydra site preview"').status(401).send('Preview. Password needed.');
  });
}

// Our own Matomo server, only when MATOMO_URL is set on the service (see site-src/build_site.py).
// Cloudflare Turnstile bot check on the public forms. On only when both keys are set on the
// service: the pages fetch the site key from /api/forms/config, so they and the server never disagree.
const TURNSTILE_SITE_KEY   = process.env.TURNSTILE_SITE_KEY || '';
const TURNSTILE_SECRET_KEY = process.env.TURNSTILE_SECRET_KEY || '';
const TURNSTILE_ON     = Boolean(TURNSTILE_SITE_KEY && TURNSTILE_SECRET_KEY);
const TURNSTILE_ORIGIN = 'https://challenges.cloudflare.com';
const TURNSTILE_VERIFY_URL = process.env.TURNSTILE_VERIFY_URL || `${TURNSTILE_ORIGIN}/turnstile/v0/siteverify`;

const MATOMO_ORIGIN = (() => { try { return process.env.MATOMO_URL ? new URL(process.env.MATOMO_URL).origin : null; } catch { return null; } })();

app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      // Pages use inline <style> blocks (already allowed) and inline <script>
      // blocks + onclick="..." attributes (e.g. riToggleNav, the mobile
      // nav-drawer toggle) -- helmet defaults scriptSrcAttr to 'none'
      // independently of scriptSrc, so the onclick attribute itself was
      // still blocked even with scriptSrc allowing inline <script> blocks.
      // Both had to be relaxed for the drawer button to actually work.
      styleSrc:     ["'self'", "'unsafe-inline'", 'https://fonts.googleapis.com'],
      scriptSrc:    ["'self'", "'unsafe-inline'", ...(TURNSTILE_ON ? [TURNSTILE_ORIGIN] : []), ...(MATOMO_ORIGIN ? [MATOMO_ORIGIN] : [])],
      connectSrc:   ["'self'", ...(TURNSTILE_ON ? [TURNSTILE_ORIGIN] : []), ...(MATOMO_ORIGIN ? [MATOMO_ORIGIN] : [])],
      frameSrc:     TURNSTILE_ON ? [TURNSTILE_ORIGIN] : ["'none'"],
      scriptSrcAttr: ["'unsafe-inline'"],
      fontSrc:    ["'self'", 'https://fonts.gstatic.com', 'data:'],
      imgSrc:     ["'self'", 'data:', 'https://placehold.co', 'https://icons.duckduckgo.com', 'https://www.vectorlogo.zone', 'https://cdn.simpleicons.org', ...(MATOMO_ORIGIN ? [MATOMO_ORIGIN] : [])],
    },
  },
}));

app.use(cors((req, done) => done(null, {
  origin: (origin, cb) => {
    // Allow requests with no Origin (curl, Postman, server-to-server)
    if (!origin) return cb(null, true);
    if (ALLOWED_ORIGINS.includes(origin)) return cb(null, true);
    // The site asking itself: browsers send Origin for fonts even then, and a preview address is not in the list.
    let host; try { host = new URL(origin).hostname; } catch { /* not an address: refused below */ }
    if (host && host === req.hostname) return cb(null, true);
    cb(new Error(`CORS: Origin ${origin} not allowed`));
  },
  credentials: true,
})));

app.use(compression());
app.use(morgan(NODE_ENV === 'production' ? 'combined' : 'dev'));
app.use(express.json({ limit: '1mb' }));
app.use(express.urlencoded({ extended: true, limit: '1mb' }));

// ─────────────────────────────────────────────────────────────────────────────
//  RATE LIMITERS
// ─────────────────────────────────────────────────────────────────────────────
const waitlistLimiter = rateLimit({
  windowMs:         15 * 60 * 1000, // 15 minutes
  max:              5,
  standardHeaders:  true,
  legacyHeaders:    false,
  message:          { error: 'Too many submissions from this IP. Please try again in 15 minutes.' },
});

const contactLimiter = rateLimit({
  windowMs:         15 * 60 * 1000, // 15 minutes
  max:              5,
  standardHeaders:  true,
  legacyHeaders:    false,
  message:          { error: 'Too many submissions from this IP. Please try again in 15 minutes.' },
});

const pilotLimiter = rateLimit({
  windowMs:         15 * 60 * 1000, // 15 minutes
  max:              5,
  // A long form: someone correcting a few mistakes should not be locked out, so only accepted sends count.
  skipFailedRequests: true,
  standardHeaders:  true,
  legacyHeaders:    false,
  message:          { error: 'Too many submissions from this IP. Please try again in 15 minutes.' },
});

const otpRequestLimiter = rateLimit({
  windowMs:        5 * 60 * 1000, // 5 minutes
  max:             5,
  standardHeaders: true,
  legacyHeaders:   false,
  message:         { error: 'Too many OTP requests. Please wait 5 minutes.' },
});

const otpVerifyLimiter = rateLimit({
  windowMs:        10 * 60 * 1000, // 10 minutes
  max:             10,
  standardHeaders: true,
  legacyHeaders:   false,
  message:         { error: 'Too many verification attempts. Please request a new code.' },
});

// ─────────────────────────────────────────────────────────────────────────────
//  HELPERS
// ─────────────────────────────────────────────────────────────────────────────
function getClientIp(req) {
  return (
    req.headers['x-forwarded-for']?.split(',')[0]?.trim() ||
    req.socket?.remoteAddress ||
    'unknown'
  );
}

function generateOtp() {
  // crypto.randomInt, not Math.random: a login code must not be predictable.
  return String(crypto.randomInt(100000, 1000000));
}

function hashOtp(email, otp) {
  // ponytail: sha256(email+otp) via stdlib crypto instead of bcrypt — no new dep, and OTPs are
  // 6-digit/10-min/single-use so a fast hash is fine (not a password at-rest scenario).
  return crypto.createHash('sha256').update(`${email}:${otp}`).digest('hex');
}

function generateToken(email) {
  return jwt.sign(
    { email, role: 'admin' },
    JWT_SECRET,
    { expiresIn: '24h' }
  );
}

function verifyToken(req, res) {
  const authHeader = req.headers.authorization;
  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    res.status(401).json({ error: 'Authentication required.' });
    return null;
  }
  const token = authHeader.split(' ')[1];
  try {
    return jwt.verify(token, JWT_SECRET);
  } catch {
    res.status(401).json({ error: 'Token invalid or expired. Please log in again.' });
    return null;
  }
}

function logAudit(action, details, adminEmail = null, ip = null) {
  store.put('audit_logs', {
    id: uuidv4(),
    action,
    details: typeof details === 'object' ? JSON.stringify(details) : String(details),
    admin_email: adminEmail,
    ip,
    created_at: new Date().toISOString(),
  }).catch(err => console.error('[AUDIT] Failed to write audit log:', err.message));
}
// One CSV cell. Quotes are doubled, and a value that starts with = + - @ is prefixed with an apostrophe so a
// spreadsheet does not run it as a formula (form submissions are written by strangers).
function csvCell(value) {
  let v = String(value == null ? '' : value);
  if (/^[=+\-@\t\r]/.test(v)) v = "'" + v;
  return `"${v.replace(/"/g, '""')}"`;
}

function validateWaitlistData(data) {
  const errors = [];
  const emailRe = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  const urlRe   = /^https?:\/\/(www\.)?[-a-zA-Z0-9@:%._+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b([-a-zA-Z0-9()@:%_+.~#?&/=]*)$/;

  if (!data.full_name || String(data.full_name).trim().length < 2)
    errors.push('Full name must be at least 2 characters.');

  if (!data.email || !emailRe.test(String(data.email)))
    errors.push('A valid email address is required.');

  if (!data.role || String(data.role).trim().length < 2)
    errors.push('Job title is required.');

  if (!data.company || String(data.company).trim().length < 2)
    errors.push('Company name is required.');

  if (!data.country || String(data.country).trim().length < 2)
    errors.push('Country is required.');

  if (!data.user_type)
    errors.push('Role type selection is required.');

  if (data.profile_url && String(data.profile_url).trim() && !urlRe.test(String(data.profile_url).trim()))
    errors.push('Profile URL must be a valid https:// URL or left blank.');

  if (!data.consent)
    errors.push('Consent is required.');

  return errors;
}

function validateContactData(data) {
  const errors = [];
  const emailRe = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

  if (!data.full_name || String(data.full_name).trim().length < 2)
    errors.push('Full name must be at least 2 characters.');

  if (!data.email || !emailRe.test(String(data.email)))
    errors.push('A valid work email is required.');

  if (!data.company || String(data.company).trim().length < 2)
    errors.push('Organisation is required.');

  if (!data.role || String(data.role).trim().length < 2)
    errors.push('Your role is required.');

  if (data.message && String(data.message).length > 2000)
    errors.push('Your message is too long (2,000 characters at most).');

  if (!data.consent)
    errors.push('Please tick the box to agree that we may contact you.');

  return errors;
}

// Checks a pilot application against backend/pilot-form.json. Returns every problem, and the answers cleaned:
// only known questions are kept, choices must be one of the options shown, and text is trimmed and capped.
function validatePilotData(body) {
  const errors = [];
  const answers = {};
  const emailRe = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  for (const f of PILOT_FIELDS) {
    const label = pilotLabel(f);
    const raw = body[f.name];
    if (f.type === 'checkboxes') {
      const list = raw == null || raw === '' ? [] : Array.isArray(raw) ? raw : [raw];
      if (list.some(x => typeof x !== 'string' || !f.options.includes(x))) { errors.push(`${label}: please choose from the options given.`); continue; }
      answers[f.name] = [...new Set(list)];
      if (f.required && !answers[f.name].length) errors.push(`Please answer: ${label}`);
      continue;
    }
    if (raw != null && typeof raw !== 'string') { errors.push(`${label}: that answer is not valid.`); continue; }
    const v = (raw || '').trim();
    const max = f.type === 'textarea' ? 2000 : 200;
    const unless = f.requiredUnless;
    const needed = f.required || (unless && String(body[unless.field] || '').trim() !== unless.equals);
    if (!v) { if (needed) errors.push(`Please answer: ${label}`); answers[f.name] = ''; continue; }
    if (v.length > max) { errors.push(`${label}: please keep it under ${max.toLocaleString('en-GB')} characters.`); continue; }
    if ((f.type === 'select' || f.type === 'radio') && !f.options.includes(v)) { errors.push(`${label}: please choose from the options given.`); continue; }
    if (f.type === 'email' && !emailRe.test(v)) { errors.push(`${label}: please enter a valid email address.`); continue; }
    if (f.type === 'tel' && !/^[0-9+()\-.\s]{6,30}$/.test(v)) { errors.push(`${label}: please enter a valid phone number.`); continue; }
    answers[f.name] = f.type === 'email' ? v.toLowerCase() : v;
  }
  if (!body.consent) errors.push('Please tick the box to agree that we may contact you and the people you named.');
  return { errors, answers };
}

// One answer as text, for emails and CSV.
function pilotAnswerText(f, answers) {
  const v = answers[f.name];
  return Array.isArray(v) ? v.join('; ') : (v || '');
}

// ─────────────────────────────────────────────────────────────────────────────
//  EMAIL TEMPLATES
// ─────────────────────────────────────────────────────────────────────────────
function buildApplicantEmail(entry) {
  const text = `Hello ${entry.full_name},

Thank you for joining the early access list for Hydra.

We are talking to two to four security teams about a free six-week shadow evaluation: Hydra reads your alerts, records what it would conclude, and changes nothing. We cannot give you a start date yet. Free shadow evaluations can start before we are licensed: in our view they are not a licensed service, because they are not provided for reward, and we are confirming this with our lawyer.

A founder will write to you at this address. If you have a question before then, reply to this email.

How we work with a new team: https://radiantinnovatech.com/pages/working-with-us.html

Radiant InnovaTech, Accra, Ghana`;
  return {
    from:    `"Radiant InnovaTech" <${SMTP_FROM}>`,
    to:      entry.email,
    subject: 'You are on the Hydra early access list',
    html: `<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/><title>Hydra early access</title></head>
<body style="margin:0;padding:24px;background:#F4F8FB;font-family:Helvetica,Arial,sans-serif;color:#0E2236;">
<div style="max-width:560px;margin:0 auto;background:#fff;border:1px solid #D5DEE6;border-radius:8px;padding:28px;">
<p style="font-weight:700;color:#071B2E;margin:0 0 16px;">Hydra</p>
<p>Hello ${escHtml(entry.full_name)},</p>
<p>Thank you for joining the early access list for Hydra.</p>
<p>We are talking to two to four security teams about a free six-week shadow evaluation: Hydra reads your alerts, records what it would conclude, and changes nothing. We cannot give you a start date yet. Free shadow evaluations can start before we are licensed: in our view they are not a licensed service, because they are not provided for reward, and we are confirming this with our lawyer.</p>
<p>A founder will write to you at this address. If you have a question before then, reply to this email.</p>
<p><a href="https://radiantinnovatech.com/pages/working-with-us.html" style="color:#02727A;">How we work with a new team</a></p>
<p style="font-size:12px;color:#4A5B6B;margin-top:24px;">Radiant InnovaTech, Accra, Ghana</p>
</div></body></html>`,
    text,
  };
}

function buildTeamNotificationEmail(entry) {
  const submittedAt = new Date(entry.created_at).toLocaleString('en-GB', {
    day: '2-digit', month: 'short', year: 'numeric',
    hour: '2-digit', minute: '2-digit', timeZone: 'UTC',
  }) + ' UTC';

  return {
    from:    `"Hydra website" <${SMTP_FROM}>`,
    to:      INTERNAL_NOTIFY.join(', '),
    subject: `New early access signup: ${entry.full_name} (${entry.company})`,
    html: `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<title>New Waitlist Signup</title>
<style>
  body{margin:0;padding:0;background:#050816;font-family:'Helvetica Neue',Arial,sans-serif;}
  .wrap{max-width:560px;margin:32px auto;background:#0F1626;border:1px solid rgba(148,163,184,0.12);border-radius:10px;overflow:hidden;}
  .header{background:#0a1628;padding:24px 28px;border-bottom:1px solid rgba(59,130,246,0.2);}
  .header h1{font-size:18px;font-weight:700;color:#F1F5FB;margin:0;}
  .header p{font-size:12px;color:#6AA2FF;margin:4px 0 0;}
  .body{padding:24px 28px;}
  .badge{display:inline-block;background:rgba(59,130,246,0.15);border:1px solid rgba(59,130,246,0.3);color:#6AA2FF;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;margin-bottom:16px;}
  .card{background:rgba(0,0,0,0.25);border:1px solid rgba(148,163,184,0.1);border-radius:8px;overflow:hidden;margin-bottom:20px;}
  .row{display:flex;align-items:baseline;padding:9px 14px;border-bottom:1px solid rgba(148,163,184,0.06);}
  .row:last-child{border-bottom:none;}
  .k{font-size:11px;color:#5C6678;min-width:110px;flex-shrink:0;text-transform:uppercase;letter-spacing:0.06em;}
  .v{font-size:13px;color:#F1F5FB;font-weight:500;word-break:break-all;}
  .uc{padding:14px;background:rgba(59,130,246,0.05);border:1px solid rgba(59,130,246,0.12);border-radius:6px;font-size:13px;color:#97A2B6;line-height:1.6;margin-bottom:20px;}
  .uc-label{font-size:10px;font-weight:700;color:#6AA2FF;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:6px;}
  .cta{display:inline-block;background:#3B82F6;color:#fff;font-size:13px;font-weight:600;padding:10px 20px;border-radius:7px;text-decoration:none;}
  .footer{padding:14px 28px;border-top:1px solid rgba(148,163,184,0.08);font-size:11px;color:#5C6678;text-align:center;}
</style>
</head>
<body>
<div class="wrap">
  <div class="header">
    <h1>New Waitlist Signup</h1>
    <p>Submitted ${submittedAt}</p>
  </div>
  <div class="body">
    <span class="badge">${escHtml(entry.user_type)}</span>
    <div class="card">
      <div class="row"><span class="k">Name</span><span class="v">${escHtml(entry.full_name)}</span></div>
      <div class="row"><span class="k">Email</span><span class="v"><a href="mailto:${escHtml(entry.email)}" style="color:#6AA2FF;">${escHtml(entry.email)}</a></span></div>
      <div class="row"><span class="k">Job Title</span><span class="v">${escHtml(entry.role)}</span></div>
      <div class="row"><span class="k">Company</span><span class="v">${escHtml(entry.company)}</span></div>
      <div class="row"><span class="k">Country</span><span class="v">${escHtml(entry.country)}</span></div>
      <div class="row"><span class="k">Role Type</span><span class="v">${escHtml(entry.user_type)}</span></div>
      ${entry.profile_url ? `<div class="row"><span class="k">Profile URL</span><span class="v"><a href="${escHtml(entry.profile_url)}" style="color:#6AA2FF;">${escHtml(entry.profile_url)}</a></span></div>` : ''}
      <div class="row"><span class="k">IP Address</span><span class="v" style="color:#5C6678;font-size:11px;">${escHtml(entry.ip_address || 'unknown')}</span></div>
    </div>
    ${entry.use_case ? `<div class="uc-label">Use Case / Notes</div><div class="uc">${escHtml(entry.use_case)}</div>` : ''}
    <a class="cta" href="https://radiantinnovatech.com/admin/" target="_blank">View in Admin Dashboard →</a>
  </div>
  <div class="footer">Radiant InnovaTech website · Auto-generated notification</div>
</div>
</body>
</html>`,
    text: `New Waitlist Signup\n\nName: ${entry.full_name}\nEmail: ${entry.email}\nJob Title: ${entry.role}\nCompany: ${entry.company}\nCountry: ${entry.country}\nRole Type: ${entry.user_type}\n${entry.profile_url ? `Profile: ${entry.profile_url}\n` : ''}${entry.use_case ? `\nUse Case:\n${entry.use_case}\n` : ''}\nSubmitted: ${submittedAt}\n\nView admin dashboard: https://radiantinnovatech.com/admin/`,
  };
}

function buildPilotTeamEmail(entry, answers) {
  const sections = PILOT_SPEC.sections.map(s => ({
    title: s.title,
    rows: s.fields.map(f => [pilotLabel(f), pilotAnswerText(f, answers)]),
  }));
  return {
    from:    `"Hydra website" <${SMTP_FROM}>`,
    to:      INTERNAL_NOTIFY.join(', '),
    subject: `New Axis Sprint pilot application: ${entry.startup_name}`,
    text: `New Axis Sprint pilot application\n\n` +
      sections.map(s => `${s.title}\n` + s.rows.map(([k, v]) => `  ${k}: ${v || 'not given'}`).join('\n')).join('\n\n') +
      `\n\nSubmitted: ${entry.created_at}\n\nView in the admin panel: https://radiantinnovatech.com/admin/`,
    html: `<p>New Axis Sprint pilot application</p>` +
      sections.map(s => `<h3 style="margin:18px 0 6px">${escHtml(s.title)}</h3><ul>` +
        s.rows.map(([k, v]) => `<li><b>${escHtml(k)}</b> ${escHtml(v || 'not given')}</li>`).join('') + '</ul>').join('') +
      `<p>Submitted: ${escHtml(entry.created_at)}</p><p><a href="https://radiantinnovatech.com/admin/">View in the admin panel</a></p>`,
  };
}

function buildPilotApplicantEmail(entry) {
  const text = `Hello ${entry.full_name},

Thank you for applying for the Hydra pilot for the Axis Sprint cohort on behalf of ${entry.startup_name}.

A founder reads every application and will contact you at this address about next steps. If you have a question before then, reply to this email.

Radiant InnovaTech, Accra, Ghana`;
  return {
    from:    `"Radiant InnovaTech" <${SMTP_FROM}>`,
    to:      entry.email,
    subject: 'We have your Hydra pilot application',
    text,
    html: `<p>Hello ${escHtml(entry.full_name)},</p><p>Thank you for applying for the Hydra pilot for the Axis Sprint cohort on behalf of ${escHtml(entry.startup_name)}.</p><p>A founder reads every application and will contact you at this address about next steps. If you have a question before then, reply to this email.</p><p style="font-size:12px;color:#4A5B6B">Radiant InnovaTech, Accra, Ghana</p>`,
  };
}

function buildOtpEmail(email, otp) {
  return {
    from:    `"Radiant InnovaTech website admin" <${SMTP_FROM}>`,
    to:      email,
    subject: `Your admin login code: ${otp}`,
    html: `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<title>Admin OTP</title>
<style>
  body{margin:0;padding:0;background:#050816;font-family:'Helvetica Neue',Arial,sans-serif;}
  .wrap{max-width:480px;margin:40px auto;background:#0F1626;border:1px solid rgba(148,163,184,0.12);border-radius:10px;overflow:hidden;}
  .header{background:#0a1628;padding:28px 32px;border-bottom:1px solid rgba(59,130,246,0.2);}
  .header h1{font-size:18px;font-weight:700;color:#F1F5FB;margin:0;}
  .body{padding:32px;}
  .otp-box{background:rgba(59,130,246,0.08);border:2px solid rgba(59,130,246,0.3);border-radius:10px;padding:24px;text-align:center;margin:20px 0;}
  .otp{font-family:'Courier New',monospace;font-size:38px;font-weight:700;color:#6AA2FF;letter-spacing:0.25em;}
  .note{font-size:13px;color:#97A2B6;line-height:1.6;margin:16px 0 0;}
  .footer{padding:16px 32px;border-top:1px solid rgba(148,163,184,0.08);font-size:11px;color:#5C6678;text-align:center;}
</style>
</head>
<body>
<div class="wrap">
  <div class="header"><h1>Admin Login Verification</h1></div>
  <div class="body">
    <p class="note" style="margin-top:0;">Your one-time login code for the Radiant InnovaTech website admin dashboard:</p>
    <div class="otp-box"><div class="otp">${otp}</div></div>
    <p class="note">This code expires in <strong style="color:#F1F5FB;">10 minutes</strong>. Do not share it with anyone.</p>
    <p class="note">If you did not request this code, ignore this email — your account is safe.</p>
  </div>
  <div class="footer">Radiant InnovaTech · radiantinnovatech.com</div>
</div>
</body>
</html>`,
    text: `Your website admin login code is: ${otp}\n\nThis code expires in 10 minutes. Do not share it with anyone.\n\nIf you didn't request this, ignore this email.`,
  };
}

// Simple HTML escaping for email templates
function escHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

// Send mail and swallow errors gracefully (never crash the request on email failure)
// Parses nodemailer-style "Name <email>" / "a@x.com, b@y.com" strings into
// the {name, email} / [{email}] shapes Brevo's API expects -- kept so call
// sites didn't need to change when this switched from SMTP to the API.
function parseAddress(addr) {
  const m = /^"?([^"<]*)"?\s*<([^>]+)>$/.exec(String(addr).trim());
  return m ? { name: m[1].trim() || undefined, email: m[2].trim() } : { email: String(addr).trim() };
}
function parseAddressList(addr) {
  return String(addr).split(',').map((a) => ({ email: parseAddress(a).email }));
}

async function sendMail(options) {
  if (NODE_ENV === 'test') return;
  if (!BREVO_API_KEY) {
    console.warn('[EMAIL] BREVO_API_KEY not configured — skipping:', options.subject);
    return;
  }
  try {
    const response = await fetch('https://api.brevo.com/v3/smtp/email', {
      method: 'POST',
      headers: { 'api-key': BREVO_API_KEY, 'Content-Type': 'application/json', accept: 'application/json' },
      body: JSON.stringify({
        sender: parseAddress(options.from || SMTP_FROM),
        to: parseAddressList(options.to),
        subject: options.subject,
        htmlContent: options.html,
        textContent: options.text,
      }),
    });
    const text = await response.text();
    if (!response.ok) throw new Error(`Brevo returned ${response.status}: ${text}`);
    console.log('[EMAIL] Sent:', options.subject, '→', options.to);
  } catch (err) {
    console.error('[EMAIL] Failed to send:', options.subject, '→', options.to, '|', err.message);
  }
}

// ─────────────────────────────────────────────────────────────────────────────
//  ROUTES
// ─────────────────────────────────────────────────────────────────────────────

// ── Health check ──────────────────────────────────────────────────────────────
app.get('/api/health', async (_req, res) => {
  let totalEntries = null;
  try { totalEntries = await store.count('waitlist_entries'); } catch (err) { console.error('[HEALTH] Store error:', err.message); }
  res.json({
    success:   true,
    status:    'healthy',
    timestamp: new Date().toISOString(),
    uptime:    process.uptime(),
    entries:   totalEntries,
    env:       NODE_ENV,
  });
});

// Forms are off by default. Early access can be enabled independently of the contact form.
const FORMS_ENABLED = process.env.FORMS_ENABLED === 'true';
const EARLY_ACCESS_ENABLED = process.env.EARLY_ACCESS_ENABLED === 'true';
function formsGate(_req, res, next) {
  if (FORMS_ENABLED) return next();
  res.status(503).json({ success: false, error: 'Our forms are switched off for now. Please write to samuelmaclar@radiantinnovatech.com or call 050 455 5100.' });
}
function waitlistGate(req, res, next) {
  if (EARLY_ACCESS_ENABLED) return next();
  return formsGate(req, res, next);
}
// The pilot form has its own switch, so it can open and close on its own.
const PILOT_FORM_ENABLED = process.env.PILOT_FORM_ENABLED === 'true';
function pilotGate(_req, res, next) {
  if (PILOT_FORM_ENABLED) return next();
  res.status(503).json({ success: false, error: 'Pilot applications are closed for now. Please write to samuelmaclar@radiantinnovatech.com.' });
}

// What the form script needs to know. The site key is public by design.
app.get('/api/forms/config', (_req, res) => {
  res.set('Cache-Control', 'no-store');
  res.json({ turnstile_site_key: TURNSTILE_ON ? TURNSTILE_SITE_KEY : null });
});

// Refuses a submission without a valid, unused Turnstile token. Bots that post straight to
// the API never get one. If Cloudflare cannot be reached we refuse too, and say how else to reach us.
const BOT_CHECK_FAILED = 'We could not confirm you are not a robot. Please reload the page and try again, or write to samuelmaclar@radiantinnovatech.com.';
async function turnstileGate(req, res, next) {
  if (!TURNSTILE_ON) return next();
  const token = req.body && req.body['cf-turnstile-response'];
  if (typeof token !== 'string' || !token || token.length > 2048) {
    console.warn(`[TURNSTILE] ${req.path} refused: no token`);
    return res.status(400).json({ success: false, error: BOT_CHECK_FAILED });
  }
  try {
    const r = await fetch(TURNSTILE_VERIFY_URL, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ secret: TURNSTILE_SECRET_KEY, response: token, remoteip: getClientIp(req) }),
      signal:  AbortSignal.timeout(8000),
    });
    const out = await r.json();
    if (out.success === true) return next();
    console.warn(`[TURNSTILE] ${req.path} refused: ${(out['error-codes'] || []).join(',') || 'rejected'}`);
  } catch (err) {
    console.error('[TURNSTILE] Verification request failed:', err.message);
  }
  return res.status(400).json({ success: false, error: BOT_CHECK_FAILED });
}

// ── Waitlist submission ────────────────────────────────────────────────────────
app.post('/api/waitlist/submit', waitlistGate, waitlistLimiter, turnstileGate, async (req, res) => {
  try {
    const ip = getClientIp(req);

    // Honeypot — bots fill hidden fields
    if (req.body._hp) {
      // Silently accept but don't store (confuses bots)
      return res.status(200).json({ success: true, message: 'Successfully added to waitlist.' });
    }

    const errors = validateWaitlistData(req.body);
    if (errors.length > 0) {
      return res.status(400).json({ error: errors[0], details: errors });
    }

    const email = String(req.body.email).toLowerCase().trim();

    // Duplicate check
    const existing = await store.findWaitlistByEmail(email);
    if (existing) {
      return res.status(409).json({ error: 'This email is already on the waitlist.' });
    }

    const entry = {
      id:          uuidv4(),
      full_name:   String(req.body.full_name).trim(),
      email,
      role:        String(req.body.role).trim(),
      company:     String(req.body.company).trim(),
      country:     String(req.body.country).trim(),
      user_type:   String(req.body.user_type),
      profile_url: req.body.profile_url ? String(req.body.profile_url).trim() : null,
      use_case:    req.body.use_case   ? String(req.body.use_case).trim()   : null,
      consent:     req.body.consent ? 1 : 0,
      ip_address:  ip,
      created_at:  new Date().toISOString(),
    };

    await store.put('waitlist_entries', entry);

    logAudit('waitlist_submit', { entry_id: entry.id });

    // Fire-and-forget emails (do not await to avoid slowing down the HTTP response)
    sendMail(buildApplicantEmail(entry));
    sendMail(buildTeamNotificationEmail(entry));

    return res.status(200).json({
      success:  true,
      message:  'Successfully added to waitlist.',
      entry_id: entry.id,
    });
  } catch (err) {
    console.error('[WAITLIST] Submit error:', err);
    return res.status(500).json({ error: 'Internal server error. Please try again.' });
  }
});

// ── Contact (Talk to us) submission ────────────────────────────────────────────
app.post('/api/contact/submit', formsGate, contactLimiter, turnstileGate, async (req, res) => {
  try {
    const ip = getClientIp(req);

    // Honeypot: bots fill the hidden field. Accept quietly and store nothing.
    if (req.body._hp) {
      return res.status(200).json({ success: true, message: 'Request received.' });
    }

    const errors = validateContactData(req.body);
    if (errors.length > 0) {
      return res.status(400).json({ error: errors[0], details: errors });
    }

    const clip = (v, n) => (v ? String(v).trim().slice(0, n) : null);
    const entry = {
      id:                    uuidv4(),
      full_name:             clip(req.body.full_name, 200),
      email:                 String(req.body.email).toLowerCase().trim().slice(0, 200),
      company:               clip(req.body.company, 200),
      role:                  clip(req.body.role, 200),
      monitoring:            clip(req.body.monitoring, 200),
      message:               clip(req.body.message, 2000),
      consent:               req.body.consent ? 1 : 0,
      // Older columns from the first form. Kept so existing rows still display in the admin panel.
      company_size:          null,
      soc_maturity:          null,
      deployment_preference: null,
      ip_address:            ip,
      created_at:            new Date().toISOString(),
    };

    await store.put('contact_requests', entry);

    logAudit('contact_submit', { entry_id: entry.id });

    // Fire-and-forget notification to the team.
    sendMail({
      from:    `"Hydra website" <${SMTP_FROM}>`,
      to:      INTERNAL_NOTIFY.join(', '),
      subject: `New enquiry: ${entry.full_name} (${entry.company})`,
      text: `New enquiry through radiantinnovatech.com/pages/contact.html\n\nName: ${entry.full_name}\nEmail: ${entry.email}\nOrganisation: ${entry.company}\nRole: ${entry.role}\nMonitors with: ${entry.monitoring || 'not given'}\nMessage: ${entry.message || 'none'}\nSubmitted: ${entry.created_at}\n\nReply within two working days.`,
      html: `<p>New enquiry through radiantinnovatech.com/pages/contact.html</p><ul><li><b>Name:</b> ${escHtml(entry.full_name)}</li><li><b>Email:</b> ${escHtml(entry.email)}</li><li><b>Organisation:</b> ${escHtml(entry.company)}</li><li><b>Role:</b> ${escHtml(entry.role)}</li><li><b>Monitors with:</b> ${escHtml(entry.monitoring || 'not given')}</li><li><b>Message:</b> ${escHtml(entry.message || 'none')}</li></ul><p>Reply within two working days.</p>`,
    });

    return res.status(200).json({
      success:  true,
      message:  'Request received.',
      entry_id: entry.id,
    });
  } catch (err) {
    console.error('[CONTACT] Submit error:', err);
    return res.status(500).json({ error: 'Internal server error. Please try again.' });
  }
});

// ── Axis Sprint pilot application ─────────────────────────────────────────────
app.post('/api/pilot/submit', pilotGate, pilotLimiter, turnstileGate, async (req, res) => {
  try {
    // Honeypot: bots fill the hidden field. Accept quietly and store nothing.
    if (req.body._hp) {
      return res.status(200).json({ success: true, message: 'Application received.' });
    }

    const { errors, answers } = validatePilotData(req.body);
    if (errors.length > 0) {
      return res.status(400).json({ error: errors[0], details: errors });
    }

    const entry = {
      id:           uuidv4(),
      startup_name: answers.startup_name,
      full_name:    answers.full_name,
      email:        answers.email,
      answers:      JSON.stringify(answers),
      consent:      1,
      ip_address:   getClientIp(req),
      created_at:   new Date().toISOString(),
    };

    await store.put('pilot_applications', entry);

    logAudit('pilot_submit', { entry_id: entry.id });

    // Fire-and-forget emails (do not await to avoid slowing down the HTTP response)
    sendMail(buildPilotTeamEmail(entry, answers));
    sendMail(buildPilotApplicantEmail(entry));

    return res.status(200).json({ success: true, message: 'Application received.', entry_id: entry.id });
  } catch (err) {
    console.error('[PILOT] Submit error:', err);
    return res.status(500).json({ error: 'Internal server error. Please try again.' });
  }
});

// ── Admin auth: request OTP ───────────────────────────────────────────────────
app.post('/api/admin/auth/request-otp', otpRequestLimiter, async (req, res) => {
  try {
    const email = String(req.body.email || '').toLowerCase().trim();

    if (!isAdminEmail(email)) {
      return res.status(403).json({ error: 'This email is not authorised for website administration.' });
    }

    // Invalidate any existing unused OTPs for this email
    await store.invalidateOtps(email);

    const otp       = generateOtp();
    const expiresAt = new Date(Date.now() + OTP_TTL_MS).toISOString();

    await store.put('admin_otps', { id: uuidv4(), email, otp_hash: hashOtp(email, otp), expires_at: expiresAt, used: 0, created_at: new Date().toISOString() });

    await sendMail(buildOtpEmail(email, otp));

    console.log(`[OTP] Code generated for ${email} — expires ${expiresAt}`);
    // In development, also log to console so you can test without Brevo configured
    if (NODE_ENV !== 'production') {
      console.log(`[OTP][DEV] Code for ${email}: ${otp}`);
    }

    return res.json({
      success: true,
      message: `A 6-digit code has been sent to ${email}.`,
      ...(NODE_ENV === 'test' ? { test_code: otp } : {}),
    });
  } catch (err) {
    console.error('[OTP] Request error:', err);
    return res.status(500).json({ error: 'Internal server error.' });
  }
});

// ── Admin auth: verify OTP ────────────────────────────────────────────────────
app.post('/api/admin/auth/verify-otp', otpVerifyLimiter, async (req, res) => {
  try {
    const email = String(req.body.email || '').toLowerCase().trim();
    const code  = String(req.body.code  || '').trim();

    if (!code || code.length !== 6 || !/^\d{6}$/.test(code)) {
      return res.status(400).json({ error: 'Enter the 6-digit code sent to your email.' });
    }

    if (!isAdminEmail(email)) {
      return res.status(403).json({ error: 'This email is not authorised for website administration.' });
    }

    // Find latest unused, unexpired OTP for this email
    const otpRow = await store.latestOtp(email);

    if (!otpRow) {
      return res.status(401).json({ error: 'No active code found. Please request a new one.' });
    }

    // Check expiry
    if (new Date() > new Date(otpRow.expires_at)) {
      await store.patch('admin_otps', otpRow.id, { used: 1 });
      return res.status(401).json({ error: 'Code has expired. Please request a new one.' });
    }

    // Constant-time compare of hashes (avoids leaking match progress via timing)
    const expected = Buffer.from(hashOtp(email, code));
    const actual   = Buffer.from(otpRow.otp_hash);
    if (expected.length !== actual.length || !crypto.timingSafeEqual(expected, actual)) {
      return res.status(401).json({ error: 'Incorrect code. Please try again.' });
    }

    // Mark as used
    await store.patch('admin_otps', otpRow.id, { used: 1 });

    const token = generateToken(email);

    logAudit('admin_login', { email }, email, getClientIp(req));

    return res.json({
      success: true,
      token,
      admin:   { email },
    });
  } catch (err) {
    console.error('[OTP] Verify error:', err);
    return res.status(500).json({ error: 'Internal server error.' });
  }
});

// ── Admin: get waitlist entries ───────────────────────────────────────────────
app.get('/api/admin/waitlist', async (req, res) => {
  const claims = verifyToken(req, res);
  if (!claims) return;

  try {
    const page       = Math.max(1, parseInt(req.query.page  || '1', 10));
    const limit      = Math.min(200, Math.max(1, parseInt(req.query.limit || '50', 10)));
    const search     = String(req.query.search     || '').trim();
    const typeFilter = String(req.query.typeFilter || '').trim();
    const offset     = (page - 1) * limit;

    const { rows, total, week } = await store.search('waitlist_entries', { term: search, fields: ['full_name', 'email', 'company', 'role', 'country'], equals: { user_type: typeFilter }, limit, offset });

    // Convert consent integer back to boolean for frontend compatibility
    const formatted = rows.map(r => ({ ...r, consent: !!r.consent }));

    return res.json({ success: true, rows: formatted, total, week, page, limit });
  } catch (err) {
    console.error('[ADMIN] Get waitlist error:', err);
    return res.status(500).json({ error: 'Internal server error.' });
  }
});

// ── Admin: delete entry ───────────────────────────────────────────────────────
app.delete('/api/admin/waitlist/:id', async (req, res) => {
  const claims = verifyToken(req, res);
  if (!claims) return;

  try {
    const { id } = req.params;
    const entry  = await store.get('waitlist_entries', id);

    if (!entry) {
      return res.status(404).json({ error: 'Entry not found.' });
    }

    await store.remove('waitlist_entries', id);

    logAudit('admin_delete',
      { entry_id: id },
      claims.email,
      getClientIp(req)
    );

    return res.json({ success: true, message: 'Entry deleted.', deleted_id: id });
  } catch (err) {
    console.error('[ADMIN] Delete error:', err);
    return res.status(500).json({ error: 'Internal server error.' });
  }
});

// ── Admin: export CSV ─────────────────────────────────────────────────────────
// NOTE: This route MUST be defined before the /:id DELETE route has no effect here,
// but must be before any catch-all. It's a GET so no conflict.
app.get('/api/admin/waitlist/export', async (req, res) => {
  const claims = verifyToken(req, res);
  if (!claims) return;

  try {
    const search     = String(req.query.search     || '').trim();
    const typeFilter = String(req.query.typeFilter || '').trim();

    const { rows } = await store.search('waitlist_entries', { term: search, fields: ['full_name', 'email', 'company', 'role', 'country'], equals: { user_type: typeFilter } });

    const header = 'ID,Full Name,Email,Job Title,Company,Country,Role Type,Profile URL,Use Case,Consent,Submitted At,IP Address\n';
    const csvRows = rows.map(r => [
      r.id,
      csvCell(r.full_name),
      csvCell(r.email),
      csvCell(r.role),
      csvCell(r.company),
      csvCell(r.country),
      csvCell(r.user_type),
      csvCell(r.profile_url),
      csvCell(r.use_case),
      r.consent ? 'Yes' : 'No',
      r.created_at,
      r.ip_address || '',
    ].join(',')).join('\n');

    const filename = `waitlist_${new Date().toISOString().slice(0, 10)}.csv`;
    res.setHeader('Content-Type', 'text/csv; charset=utf-8');
    res.setHeader('Content-Disposition', `attachment; filename="${filename}"`);
    res.send('\uFEFF' + header + csvRows); // BOM for Excel UTF-8 compatibility

    logAudit('admin_export', { count: rows.length, search, typeFilter }, claims.email, getClientIp(req));
  } catch (err) {
    console.error('[ADMIN] Export error:', err);
    return res.status(500).json({ error: 'Internal server error.' });
  }
});

// ── Admin: list contact/demo requests ───────────────────────────────────────────
app.get('/api/admin/contact', async (req, res) => {
  const claims = verifyToken(req, res);
  if (!claims) return;

  try {
    const page   = Math.max(1, parseInt(req.query.page  || '1', 10));
    const limit  = Math.min(200, Math.max(1, parseInt(req.query.limit || '50', 10)));
    const search = String(req.query.search || '').trim();
    const offset = (page - 1) * limit;

    const { rows, total, week } = await store.search('contact_requests', { term: search, fields: ['full_name', 'email', 'company'], limit, offset });

    return res.json({ success: true, rows, total, week, page, limit });
  } catch (err) {
    console.error('[ADMIN] Get contact requests error:', err);
    return res.status(500).json({ error: 'Internal server error.' });
  }
});

// ── Admin: delete contact/demo request ──────────────────────────────────────────
app.delete('/api/admin/contact/:id', async (req, res) => {
  const claims = verifyToken(req, res);
  if (!claims) return;

  try {
    const { id } = req.params;
    const entry  = await store.get('contact_requests', id);

    if (!entry) {
      return res.status(404).json({ error: 'Entry not found.' });
    }

    await store.remove('contact_requests', id);

    logAudit('admin_delete_contact',
      { entry_id: id },
      claims.email,
      getClientIp(req)
    );

    return res.json({ success: true, message: 'Entry deleted.', deleted_id: id });
  } catch (err) {
    console.error('[ADMIN] Delete contact request error:', err);
    return res.status(500).json({ error: 'Internal server error.' });
  }
});

// ── Admin: export contact/demo requests CSV ─────────────────────────────────────
app.get('/api/admin/contact/export', async (req, res) => {
  const claims = verifyToken(req, res);
  if (!claims) return;

  try {
    const search = String(req.query.search || '').trim();
    const { rows } = await store.search('contact_requests', { term: search, fields: ['full_name', 'email', 'company'] });

    const header = 'ID,Full Name,Email,Organisation,Role,Monitors With,Message,Consent,Old: Company Size,Old: SOC Maturity,Old: Deployment Preference,Submitted At,IP Address\n';
    const csvRows = rows.map(r => [
      r.id,
      csvCell(r.full_name),
      csvCell(r.email),
      csvCell(r.company),
      csvCell(r.role),
      csvCell(r.monitoring),
      csvCell(r.message),
      r.consent == null ? '' : (r.consent ? 'yes' : 'no'),
      csvCell(r.company_size),
      csvCell(r.soc_maturity),
      csvCell(r.deployment_preference),
      r.created_at,
      r.ip_address || '',
    ].join(',')).join('\n');

    const filename = `contact_requests_${new Date().toISOString().slice(0, 10)}.csv`;
    res.setHeader('Content-Type', 'text/csv; charset=utf-8');
    res.setHeader('Content-Disposition', `attachment; filename="${filename}"`);
    res.send('﻿' + header + csvRows); // BOM for Excel UTF-8 compatibility

    logAudit('admin_export_contact', { count: rows.length, search }, claims.email, getClientIp(req));
  } catch (err) {
    console.error('[ADMIN] Export contact requests error:', err);
    return res.status(500).json({ error: 'Internal server error.' });
  }
});

// ── Admin: pilot applications ─────────────────────────────────────────────────
function parsePilotRow(r) {
  let answers = {};
  try { answers = JSON.parse(r.answers || '{}'); } catch { /* show the row without its answers */ }
  return { ...r, answers };
}

app.get('/api/admin/pilot', async (req, res) => {
  const claims = verifyToken(req, res);
  if (!claims) return;

  try {
    const page   = Math.max(1, parseInt(req.query.page  || '1', 10));
    const limit  = Math.min(200, Math.max(1, parseInt(req.query.limit || '50', 10)));
    const search = String(req.query.search || '').trim();
    const offset = (page - 1) * limit;

    const { rows, total, week } = await store.search('pilot_applications', { term: search, fields: ['startup_name', 'full_name', 'email'], limit, offset });
    // The questions travel with the rows, so the admin panel shows every answer under its own label.
    const sections = PILOT_SPEC.sections.map(s => ({ title: s.title, fields: s.fields.map(f => ({ name: f.name, label: pilotLabel(f) })) }));

    return res.json({ success: true, rows: rows.map(parsePilotRow), sections, total, week, page, limit });
  } catch (err) {
    console.error('[ADMIN] Get pilot applications error:', err);
    return res.status(500).json({ error: 'Internal server error.' });
  }
});

app.get('/api/admin/pilot/export', async (req, res) => {
  const claims = verifyToken(req, res);
  if (!claims) return;

  try {
    const search = String(req.query.search || '').trim();
    const { rows } = await store.search('pilot_applications', { term: search, fields: ['startup_name', 'full_name', 'email'] });

    const header = ['ID', 'Submitted At', ...PILOT_FIELDS.map(pilotLabel), 'Consent', 'IP Address'].map(csvCell).join(',') + '\n';
    const csvRows = rows.map(parsePilotRow).map(r => [
      r.id,
      r.created_at,
      ...PILOT_FIELDS.map(f => csvCell(pilotAnswerText(f, r.answers))),
      r.consent ? 'yes' : 'no',
      r.ip_address || '',
    ].join(',')).join('\n');

    const filename = `pilot_applications_${new Date().toISOString().slice(0, 10)}.csv`;
    res.setHeader('Content-Type', 'text/csv; charset=utf-8');
    res.setHeader('Content-Disposition', `attachment; filename="${filename}"`);
    res.send('﻿' + header + csvRows); // BOM for Excel UTF-8 compatibility

    logAudit('admin_export_pilot', { count: rows.length, search }, claims.email, getClientIp(req));
  } catch (err) {
    console.error('[ADMIN] Export pilot applications error:', err);
    return res.status(500).json({ error: 'Internal server error.' });
  }
});

app.delete('/api/admin/pilot/:id', async (req, res) => {
  const claims = verifyToken(req, res);
  if (!claims) return;

  try {
    const { id } = req.params;
    const entry  = await store.get('pilot_applications', id);
    if (!entry) return res.status(404).json({ error: 'Entry not found.' });

    await store.remove('pilot_applications', id);
    logAudit('admin_delete_pilot', { entry_id: id }, claims.email, getClientIp(req));

    return res.json({ success: true, message: 'Entry deleted.', deleted_id: id });
  } catch (err) {
    console.error('[ADMIN] Delete pilot application error:', err);
    return res.status(500).json({ error: 'Internal server error.' });
  }
});

// ── Admin: audit logs ─────────────────────────────────────────────────────────
app.get('/api/admin/logs', async (req, res) => {
  const claims = verifyToken(req, res);
  if (!claims) return;

  try {
    const limit = Math.min(500, Math.max(1, parseInt(req.query.limit || '200', 10)));

    const { rows, total } = await store.search('audit_logs', { limit });

    return res.json({ success: true, rows, total });
  } catch (err) {
    console.error('[ADMIN] Logs error:', err);
    return res.status(500).json({ error: 'Internal server error.' });
  }
});

// ─────────────────────────────────────────────────────────────────────────────
//  STATIC SITE (public marketing pages + admin panel HTML/JS)
//  API routes above already take precedence; auth for admin *data* is enforced
//  by verifyToken on each /api/admin/* route, not by hiding this HTML.
// ─────────────────────────────────────────────────────────────────────────────
// Pages that were merged or renamed. Permanent redirects so old links and search results still work.
const MOVED = {
  '/pages/platform.html':     '/pages/how-it-works.html',
  '/pages/agents.html':       '/pages/how-it-works.html',
  '/pages/architecture.html': '/pages/how-it-works.html',
  '/pages/pricing.html':      '/pages/working-with-us.html',
  '/pages/services.html':     '/',
  '/pages/sectors.html':      '/pages/solutions.html',
};
app.get(Object.keys(MOVED), (req, res) => res.redirect(301, MOVED[req.path]));

// One address per page, so search engines do not split the site in two. The API and the admin panel are left alone.
app.use((req, res, next) => {
  if (!['GET', 'HEAD'].includes(req.method) || /^\/(api|admin)(\/|$)/.test(req.path)) return next();
  const home = req.path === '/index.html';
  if (req.hostname !== 'www.radiantinnovatech.com' && !home) return next();
  const url = home ? req.originalUrl.replace('/index.html', '/') : req.originalUrl;
  res.redirect(301, req.hostname === 'www.radiantinnovatech.com' ? `https://radiantinnovatech.com${url}` : url);
});

// express.static skips dot-directories, so serve security.txt (RFC 9116) directly.
app.get('/.well-known/security.txt', (_req, res) => {
  res.type('text/plain; charset=utf-8').sendFile(path.join(__dirname, '..', 'public-site', '.well-known', 'security.txt'));
});

// The pilot form is reached only by link: tell search engines not to list it (the page says so too).
app.use('/pilot', (_req, res, next) => { res.set('X-Robots-Tag', 'noindex, nofollow'); next(); });

// Pages are always re-checked. Files whose address carries a version (?v=) and fonts never change; other files keep for a day.
app.use(express.static(path.join(__dirname, '..', 'public-site'), {
  setHeaders: (res, file) => {
    if (file.endsWith('404.html')) res.set('X-Robots-Tag', 'noindex');
    if (/\.(html|txt|xml)$/.test(file)) res.set('Cache-Control', 'no-cache');
    else if (file.endsWith('.woff2') || res.req.query.v) res.set('Cache-Control', 'public, max-age=31536000, immutable');
    else res.set('Cache-Control', 'public, max-age=86400');
  },
}));
app.use('/admin', express.static(path.join(__dirname, '..', 'admin')));

// ─────────────────────────────────────────────────────────────────────────────
//  ERROR HANDLERS
// ─────────────────────────────────────────────────────────────────────────────
app.use((req, res) => {
  if (req.method === 'GET' && !req.path.startsWith('/api/')) {
    return res.status(404).sendFile(path.join(__dirname, '..', 'public-site', '404.html'));
  }
  res.status(404).json({ error: `Endpoint not found: ${req.method} ${req.path}` });
});

// eslint-disable-next-line no-unused-vars
app.use((err, req, res, _next) => {
  console.error('[ERROR]', err);
  res.status(500).json({ error: 'Internal server error.' });
});

// ─────────────────────────────────────────────────────────────────────────────
//  START
// ─────────────────────────────────────────────────────────────────────────────
const server = app.listen(PORT, '0.0.0.0', () => {
  console.log(`[SERVER] Radiant InnovaTech website backend running in ${NODE_ENV} mode`);
  console.log(`[SERVER] Listening on http://0.0.0.0:${PORT}`);
  console.log(`[SERVER] Health check: http://localhost:${PORT}/api/health`);
});

// Graceful shutdown
process.on('SIGTERM', () => {
  console.log('[SERVER] SIGTERM received — shutting down gracefully...');
  server.close(() => {
    console.log('[SERVER] Shutdown complete.');
    process.exit(0);
  });
});

process.on('SIGINT', () => {
  console.log('[SERVER] SIGINT received — shutting down...');
  server.close(() => {
    process.exit(0);
  });
});

module.exports = app; // for testing
