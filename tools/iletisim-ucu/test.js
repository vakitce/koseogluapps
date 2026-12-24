// node tools/iletisim-ucu/test.js — ucun karar mantığı (Apps Script olmadan).
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const m = { exports: {} };
new Function('module', 'console', fs.readFileSync(path.join(__dirname, 'Code.gs'), 'utf8'))(m, console);
const { isle_, kacir_ } = m.exports;

const gidenler = [];
const gonder = (x) => gidenler.push(x);
let izin = true;
const sayac = { izinVer: () => izin };
const temel = { app: 'Torkix', version: '1.0.2 (12)', platform: 'android', lang: 'tr', message: 'Merhaba', elapsedMs: 9000 };
const dene = (b) => isle_(b, gonder, sayac);

assert.deepStrictEqual(dene(temel), { ok: true });
assert.strictEqual(gidenler.length, 1);
assert.strictEqual(gidenler[0].to, 'koseogluapps@gmail.com');
assert.strictEqual(gidenler[0].subject, '[Torkix] Bize Ulaşın');
assert.ok(gidenler[0].body.includes('Uygulama: Torkix 1.0.2 (12)'));
assert.strictEqual(gidenler[0].replyTo, undefined);

dene({ ...temel, name: 'Ayşe', email: 'a@b.co' });
assert.strictEqual(gidenler[1].subject, '[Torkix] Bize Ulaşın — Ayşe');
assert.strictEqual(gidenler[1].replyTo, 'a@b.co');
dene({ ...temel, topic: 'Hata bildir' });
assert.strictEqual(gidenler[2].subject, '[Torkix] Hata bildir');

// Bal tuzağı ve hızlı doldurma: "tamam" ama gönderim yok.
const once = gidenler.length;
assert.deepStrictEqual(dene({ ...temel, website: 'http://spam' }), { ok: true });
assert.deepStrictEqual(dene({ ...temel, elapsedMs: 500 }), { ok: true });
assert.strictEqual(gidenler.length, once);

assert.deepStrictEqual(dene(null), { ok: false, error: 'bad_request' });
assert.deepStrictEqual(dene({ ...temel, app: 'Vakitçe' }), { ok: false, error: 'unknown_app' });
assert.deepStrictEqual(dene({ ...temel, message: '   ' }), { ok: false, error: 'empty_message' });
assert.deepStrictEqual(dene({ ...temel, message: 'x'.repeat(3001) }), { ok: false, error: 'too_long' });
assert.deepStrictEqual(dene({ ...temel, email: 'yanlis' }), { ok: false, error: 'bad_email' });
izin = false;
assert.deepStrictEqual(dene(temel), { ok: false, error: 'rate_limited' });
izin = true;

// HTML kaçışı ve konu satırına satır sonu sızmaması.
dene({ ...temel, name: 'A\r\nBcc: x@y.z', message: '<b>x</b>' });
const son = gidenler[gidenler.length - 1];
assert.ok(!/[\r\n]/.test(son.subject));
assert.ok(son.htmlBody.includes('&lt;b&gt;x&lt;/b&gt;'));
assert.strictEqual(kacir_(`"'&`), '&quot;&#39;&amp;');

assert.deepStrictEqual(isle_(temel, () => { throw new Error('kota'); }, sayac), { ok: false, error: 'send_failed' });
console.log('iletisim-ucu: tüm testler geçti');
