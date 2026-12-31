'use strict';

// One address per page, a real "not found" page, compressed files, and caching that never serves an old page.
const test = require('node:test');
const assert = require('node:assert/strict');
const http = require('node:http');
const path = require('node:path');
const { spawn } = require('node:child_process');

const PORT = 39126;
let child;

function get(url, headers = {}, method = 'GET') { // http.get, because fetch will not send a Host header
  return new Promise((resolve, reject) => {
    const req = http.request({ host: '127.0.0.1', port: PORT, path: url, method, headers }, (res) => {
      let body = ''; res.on('data', (c) => { body += c; }); res.on('end', () => resolve({ status: res.statusCode, headers: res.headers, body }));
    });
    req.on('error', reject); req.end();
  });
}

test.before(async () => {
  child = spawn(process.execPath, ['server.js'], {
    cwd: path.join(__dirname, '..'),
    env: { ...process.env, PORT: String(PORT), NODE_ENV: 'test', DATA_STORE: 'memory', JWT_SECRET: 'test-only-secret-with-enough-entropy' },
    stdio: 'ignore',
  });
  for (let i = 0; i < 50; i++) {
    try { await get('/api/health'); return; } catch { await new Promise((r) => setTimeout(r, 100)); }
  }
  throw new Error('server did not start');
});
test.after(() => child.kill());

const WWW = { host: 'www.radiantinnovatech.com' };

test('www goes to the plain address for good, keeping the page and the query', async () => {
  const r = await get('/pages/about.html?a=1', WWW);
  assert.equal(r.status, 301);
  assert.equal(r.headers.location, 'https://radiantinnovatech.com/pages/about.html?a=1');
  assert.equal((await get('/index.html', WWW)).headers.location, 'https://radiantinnovatech.com/');
});

test('the API and the admin panel still answer on www', async () => {
  assert.equal((await get('/api/health', WWW)).status, 200);
  assert.notEqual((await get('/admin/', WWW)).status, 301);
});

test('the plain address serves the page, and /index.html points to /', async () => {
  assert.equal((await get('/', { host: 'radiantinnovatech.com' })).status, 200);
  const r = await get('/index.html');
  assert.equal(r.status, 301);
  assert.equal(r.headers.location, '/');
});

test('a double slash never sends a visitor to another site', async () => {
  const r = await get('//evil.example/index.html');
  assert.ok(!(r.headers.location || '').startsWith('//'));
});

test('a missing page is a 404 that says so', async () => {
  const r = await get('/no-such-page');
  assert.equal(r.status, 404);
  assert.match(r.body, /This page does not exist/);
  assert.match(r.body, /noindex/);
});

test('pages are re-checked, versioned files and fonts are kept, and text is compressed', async () => {
  const page = await get('/', { 'accept-encoding': 'gzip' });
  assert.equal(page.headers['cache-control'], 'no-cache');
  assert.equal(page.headers['content-encoding'], 'gzip');
  assert.match((await get('/css/site.css?v=abc')).headers['cache-control'], /immutable/);
  assert.doesNotMatch((await get('/css/site.css')).headers['cache-control'], /immutable/);
  assert.match((await get('/assets/fonts/archivo-latin.woff2')).headers['cache-control'], /immutable/);
});

test('the site may load its own fonts on any address it is served from, and other sites still may not call it', async () => {
  const font = '/assets/fonts/archivo-latin.woff2';
  assert.equal((await get(font, { host: 'preview.example', origin: 'https://preview.example' })).status, 200);
  assert.equal((await get(font, { host: 'preview.example', origin: 'https://evil.example' })).status, 500);
  assert.equal((await get(font, { host: 'preview.example', origin: 'null' })).status, 500);
});

test('a changed download is never served from an old copy', async () => {
  const pdf = '/assets/documents/hydra-security-overview.pdf';
  assert.equal((await get(pdf)).headers['cache-control'], 'no-cache');
  assert.match((await get('/pages/security.html')).body, /hydra-security-overview\.pdf\?v=[0-9a-f]{10}"/);
  assert.equal((await get('/pages/security.html?v=1')).headers['cache-control'], 'no-cache');
});
