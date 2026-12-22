'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const tls = require('node:tls');

// Hydra docs/78 (autonomous-ai-soc-copilot): every outbound TLS connection the website backend makes (Brevo SMTP,
// Firestore and others) uses Node's default client settings. Those must offer the hybrid post-quantum key exchange
// X25519MLKEM768, so a connection to a service that supports it is protected even if X25519 alone is weakened.
// Node 18 and 20 (OpenSSL 3.0) could not offer it; Node 24 (OpenSSL 3.5) does by default. This fails if the runtime is
// ever downgraded or the default is overridden. A pre-shared key stands in for a certificate: the key exchange is
// negotiated the same way.

function handshake(serverGroups) {
  const key = Buffer.alloc(32, 7);
  const ciphers = 'TLS_AES_128_GCM_SHA256';
  return new Promise((resolve) => {
    const server = tls.createServer(
      { pskCallback: (_socket, id) => (id === 'test' ? key : null), ecdhCurve: serverGroups, minVersion: 'TLSv1.3', ciphers },
      (socket) => socket.end('ok'),
    );
    server.listen(0, '127.0.0.1', () => {
      const client = tls.connect(
        // Only what a PSK test needs; the key exchange groups are left at Node's defaults, as in production.
        { port: server.address().port, host: '127.0.0.1', minVersion: 'TLSv1.3', ciphers, checkServerIdentity: () => undefined, pskCallback: () => ({ psk: key, identity: 'test' }) },
        () => {
          const info = client.getEphemeralKeyInfo();
          client.end();
          server.close();
          resolve(info);
        },
      );
      client.on('error', (err) => {
        server.close();
        resolve(err);
      });
    });
  });
}

test('the default TLS client offers the hybrid post-quantum key exchange and uses it when the server has it', async () => {
  const info = await handshake('X25519MLKEM768');
  // The proof is that the handshake completes: the server accepts nothing else. Some Node 24 builds report no name for
  // a hybrid group, so the name is checked only when present.
  assert.ok(!(info instanceof Error), `a server offering only X25519MLKEM768 was refused: ${info instanceof Error ? info.message : ''}`);
  if (info.name !== undefined) assert.equal(info.name, 'X25519MLKEM768');
});

test('a server without it still gets a classical connection', async () => {
  const info = await handshake('X25519');
  assert.ok(!(info instanceof Error), `a classical-only server was refused: ${info instanceof Error ? info.message : ''}`);
});
