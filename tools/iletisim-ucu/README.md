# Ortak "Bize Ulaşın" ucu

Köseoğlu Apps uygulamalarındaki uygulama içi form (Bakış İngilizce, Bakış Almanca, Damlix, Torkix,
Zipzix, Yumlings, Peronya) mesajı buraya yollar; uç onu **koseogluapps@gmail.com**'a e-postalar.
Konu satırı: `[Uygulama] Konu — Ad`. Kullanıcı e-posta yazdıysa "Yanıtla" doğrudan ona gider.

- `Code.gs` — Google Apps Script web uygulaması (koseogluapps@gmail.com hesabında çalışır).
- `appsscript.json` — betiğin ayarları (yalnız "e-posta gönder" izni ister).
- `test.js` — karar mantığının testi: `node tools/iletisim-ucu/test.js`.

## Yayındaki uç (24.12.2026)
- Proje: "Köseoğlu Apps İletişim" (koseogluapps@gmail.com, script.google.com), dağıtım "Bize Ulaşın ucu v1".
- Adres: `https://script.google.com/macros/s/AKfycbznAOnVlL7DIXCyQdIOKtNoWuW0RZJKQaL40scQJim5RARwDt7AklCj3rqQZl2g6MoG/exec`
- Kodu güncellerken aynı dağıtımı yeni sürüme al (adres değişmesin).

## Neden Apps Script
- Ücretsiz: tüketici Gmail hesabında günde 100 e-posta; sunucu, kart ya da alan adı ayarı gerekmez.
- Şifre/anahtar yok: e-posta, hesabın sahibinin yayınlarken verdiği Google izniyle gider. Gmail
  uygulama şifresi oluşturmak gerekmez.
- Markalar ayrı kalır: Vakitçe'nin Firebase'i/Gmail'i ve Fincan Atlası'nın Supabase'i kullanılmaz.

## Spam koruması
Bal tuzağı alanı (`website`), 3 sn'den hızlı doldurulan form, uzunluk sınırları (mesaj 3000, ad 100,
e-posta 200), uygulama listesi, hız sınırı: uygulama başına saatte 10, toplam saatte 25, günde 80.
Apps Script istemcinin IP adresini görmez; bu yüzden sınırlar uygulama ve toplam düzeyindedir.

## Kurulum (bir kez, koseogluapps@gmail.com hesabıyla)
1. https://script.google.com → **Yeni proje**. Adı: `Köseoğlu Apps İletişim`.
2. `Kod.gs` içeriğini silip bu klasördeki `Code.gs`'yi yapıştır.
3. Proje ayarları (dişli) → "appsscript.json manifest dosyasını düzenleyicide göster" → açılan
   `appsscript.json`'a bu klasördekini yapıştır. Kaydet.
4. Üstten `denemeMesajiGonder` işlevini seç → **Çalıştır** → izin iste­ğini onayla
   ("Bu uygulama doğrulanmadı" çıkarsa: Gelişmiş → Köseoğlu Apps İletişim'e git). Gelen kutusuna
   `[Torkix] Bize Ulaşın` konulu deneme e-postası düşmeli.
5. **Dağıt → Yeni dağıtım** → tür: Web uygulaması; "Şu kullanıcı olarak çalıştır: Ben", "Erişimi olan:
   Herkes" → Dağıt. Çıkan `https://script.google.com/macros/s/…/exec` adresini kopyala.
6. Adres uygulamalara yazılır (`IletisimIstemcisi.varsayilanAdres`, Yumlings'te `contact_client.gd`
   `ENDPOINT`). Adres gizli değildir.

Kodu değiştirince: Dağıt → Dağıtımları yönet → kalem → Sürüm: Yeni sürüm. (Yeni dağıtım açılırsa adres değişir.)

## İstek / yanıt
POST, gövde JSON: `{app, version, platform, lang, topic, name, email, message, website, elapsedMs}`.
Yanıt `{ok:true}` ya da `{ok:false, error}`; hata kodları: `bad_request, unknown_app, empty_message,
too_long, bad_email, rate_limited, send_failed`. Apps Script POST'a 302 verir; sonuç Location'daki GET'tedir.
