/**
 * Köseoğlu Apps — ortak "Bize Ulaşın" ucu (Google Apps Script web uygulaması).
 *
 * Uygulamalardaki form buraya JSON gönderir; betik mesajı koseogluapps@gmail.com'a e-postalar.
 * Betik koseogluapps@gmail.com hesabında, "Beni olarak çalıştır" ile yayınlanır; e-posta o hesabın
 * kendi MailApp kotasıyla gider. Şifre, uygulama şifresi ya da anahtar YOKTUR: yetki, hesabın
 * sahibinin yayınlarken verdiği Google izninden gelir.
 *
 * Neden burası: ücretsiz (tüketici hesabında günde 100 e-posta), sunucu bakımı yok, Vakitçe'nin
 * Firebase'i ve Gmail'i ile Fincan Atlası'nın Supabase'i kullanılmaz (markalar arası veri yok).
 *
 * İstek (POST, gövde JSON):
 *   { app, version, platform, lang, topic, name, email, message, website, elapsedMs }
 *   - topic: isteğe bağlı konu (ör. "Hata bildir"); konu satırına yazılır.
 *   - website: bal tuzağı (formda gizli). Doluysa sessizce "tamam" denir, e-posta gitmez.
 *   - elapsedMs: form açıldıktan gönderime kadar geçen süre; 3 sn'den kısaysa bot sayılır.
 * Yanıt: { ok: true } ya da { ok: false, error: '<kod>' }
 *   Hata kodları: bad_request, unknown_app, empty_message, too_long, bad_email, rate_limited, send_failed
 *
 * Not: Apps Script POST'a 302 ile yanıt verir; asıl JSON, Location adresine yapılan GET'tedir.
 * Uygulamalardaki istemci bunu böyle okur.
 */

var ALICI = 'koseogluapps@gmail.com';

/** Uygulama adı → konu satırındaki ad. Listede olmayan uygulamanın mesajı reddedilir. */
var UYGULAMALAR = {
  'Bakış İngilizce': 'Bakış İngilizce',
  'Bakış Almanca': 'Bakış Almanca',
  'Damlix': 'Damlix',
  'Torkix': 'Torkix',
  'Zipzix': 'Zipzix',
  'Yumlings': 'Yumlings',
  'Peronya': 'Peronya',
};

var SINIR = { topic: 40, name: 100, email: 200, message: 3000, version: 40, platform: 40, lang: 10 };
var EN_AZ_SURE_MS = 3000;

// Hız sınırları (CacheService, en çok 6 saat tutar; günlük sayaç PropertiesService'te).
var SAATLIK_UYGULAMA = 10; // bir uygulamadan saatte en çok
var SAATLIK_TOPLAM = 25; // tüm uygulamalardan saatte en çok
var GUNLUK_TOPLAM = 80; // MailApp kotası 100; 20'si başka işler için pay

var EPOSTA_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

function doPost(e) {
  try {
    return json_(isle_(govdeyiOku_(e)));
  } catch (err) {
    console.error('doPost', err);
    return json_({ ok: false, error: 'send_failed' });
  }
}

/** Tarayıcıdan açılınca çalıştığı görülsün; veri almaz. */
function doGet() {
  return json_({ ok: true, service: 'koseogluapps-iletisim' });
}

function govdeyiOku_(e) {
  if (!e || !e.postData || !e.postData.contents) return null;
  if (e.postData.contents.length > 20000) return null;
  try {
    return JSON.parse(e.postData.contents);
  } catch (_) {
    return null;
  }
}

/** Saf karar + gönderim. Testte `gonder` ve `sayac` yerine sahteleri verilebilir. */
function isle_(b, gonder, sayac) {
  gonder = gonder || epostaGonder_;
  sayac = sayac || hizSayaci_();
  if (!b || typeof b !== 'object') return { ok: false, error: 'bad_request' };

  // Bal tuzağı ve çok hızlı doldurulan form: bota ipucu vermemek için "tamam" de, gönderme.
  if (metin_(b.website, 200)) return { ok: true };
  if (typeof b.elapsedMs === 'number' && b.elapsedMs < EN_AZ_SURE_MS) return { ok: true };

  var uygulama = UYGULAMALAR[metin_(b.app, 60)];
  if (!uygulama) return { ok: false, error: 'unknown_app' };

  var hamMesaj = String(b.message == null ? '' : b.message).trim();
  if (!hamMesaj) return { ok: false, error: 'empty_message' };
  if (hamMesaj.length > SINIR.message) return { ok: false, error: 'too_long' };

  var ad = metin_(b.name, SINIR.name);
  var eposta = metin_(b.email, SINIR.email);
  if (eposta && !EPOSTA_RE.test(eposta)) return { ok: false, error: 'bad_email' };

  if (!sayac.izinVer(uygulama)) return { ok: false, error: 'rate_limited' };

  var surum = metin_(b.version, SINIR.version);
  var platform = metin_(b.platform, SINIR.platform);
  var dil = metin_(b.lang, SINIR.lang);
  var baslik = metin_(b.topic, SINIR.topic) || 'Bize Ulaşın';
  var konu = '[' + uygulama + '] ' + baslik + (ad ? ' — ' + ad : '');
  var bilgi = [
    'Uygulama: ' + uygulama + (surum ? ' ' + surum : ''),
    platform ? 'Platform: ' + platform : '',
    dil ? 'Dil: ' + dil : '',
    'Ad: ' + (ad || '—'),
    'E-posta: ' + (eposta || '— (yanıt adresi vermedi)'),
  ].filter(Boolean);

  try {
    gonder({
      to: ALICI,
      subject: konu,
      replyTo: eposta || undefined,
      body: hamMesaj + '\n\n———\n' + bilgi.join('\n'),
      htmlBody:
        '<p style="white-space:pre-wrap">' + kacir_(hamMesaj) + '</p><hr><p style="color:#666">' +
        bilgi.map(kacir_).join('<br>') + '</p>',
    });
  } catch (err) {
    console.error('gönderilemedi', err);
    return { ok: false, error: 'send_failed' };
  }
  return { ok: true };
}

function epostaGonder_(m) {
  var secenek = { to: m.to, subject: m.subject, body: m.body, htmlBody: m.htmlBody, name: 'Köseoğlu Apps Form' };
  if (m.replyTo) secenek.replyTo = m.replyTo;
  MailApp.sendEmail(secenek);
}

function hizSayaci_() {
  var cache = CacheService.getScriptCache();
  var props = PropertiesService.getScriptProperties();
  return {
    izinVer: function (uygulama) {
      var kilit = LockService.getScriptLock();
      kilit.waitLock(5000);
      try {
        var saat = Utilities.formatDate(new Date(), 'Etc/UTC', 'yyyyMMddHH');
        var gun = saat.substring(0, 8);
        var kU = 'u:' + uygulama + ':' + saat;
        var kT = 't:' + saat;
        var kG = 'g:' + gun;
        var u = Number(cache.get(kU) || 0);
        var t = Number(cache.get(kT) || 0);
        var g = Number(props.getProperty(kG) || 0);
        if (u >= SAATLIK_UYGULAMA || t >= SAATLIK_TOPLAM || g >= GUNLUK_TOPLAM) return false;
        if (MailApp.getRemainingDailyQuota() < 5) return false;
        cache.put(kU, String(u + 1), 3700);
        cache.put(kT, String(t + 1), 3700);
        props.setProperty(kG, String(g + 1));
        return true;
      } finally {
        kilit.releaseLock();
      }
    },
  };
}

/** Eski günlük sayaçları siler. İsteğe bağlı: günde bir çalışan bir tetikleyiciye bağlanabilir. */
function eskiSayaclariSil() {
  var props = PropertiesService.getScriptProperties();
  var bugun = Utilities.formatDate(new Date(), 'Etc/UTC', 'yyyyMMdd');
  Object.keys(props.getProperties()).forEach(function (k) {
    if (k.indexOf('g:') === 0 && k !== 'g:' + bugun) props.deleteProperty(k);
  });
}

/** Düzenleyiciden elle çalıştırılır: koseogluapps@gmail.com'a bir deneme mesajı yollar. */
function denemeMesajiGonder() {
  var s = isle_({ app: 'Torkix', version: 'deneme', platform: 'düzenleyici', message: 'Deneme mesajı: uç çalışıyor.' });
  console.log(JSON.stringify(s));
}

function metin_(v, sinir) {
  return String(v == null ? '' : v).replace(/[\r\n\t]+/g, ' ').trim().slice(0, sinir);
}

function kacir_(s) {
  return String(s).replace(/[&<>"']/g, function (c) {
    return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
  });
}

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

// Node testinden (tools/iletisim-ucu/test.js) yüklenebilsin diye; Apps Script'te `module` yoktur.
if (typeof module !== 'undefined') module.exports = { isle_: isle_, kacir_: kacir_ };
