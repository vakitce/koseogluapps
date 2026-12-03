# koseogluapps.com

Köseoğlu Apps çatı sitesi (GitHub Pages, `vakitce/koseogluapps`, alan adı GoDaddy).

- `/` — tüm uygulamalar
- `/vakitce/` — tanıtım; asıl site ve KVKK **vakitce.com**'da kalır (SEO + marka; Vakitçe sayfalarında Fincan Atlası geçmez)
- `/dolu-dolu/` + `gizlilik/` + `privacy/` — vakitce.com/doludolu/'dan kopyalandı (eski adres Play'de hâlâ kayıtlı; Play güncellenince eski sayfalar yönlendirmeye çevrilecek)
- `/fincan-atlasi/` — tanıtım; yasal metinler ve uygulama derin bağlantıları (`.well-known`, `/f/…`) **fincanatlasi.github.io**'da kalır

Statik HTML + `assets/site.css`; derleme adımı yok.

## Marka
- Logo **K2** (1 Ara 2026): `assets/marka/` — şeffaf (açık zemin), `-koyu-zemin` (koyu zemin), `-siyah` (siyah kare); favicon.ico/32/48, apple-touch-icon.
- Kullanıcı kopyası ve renk kodları: `cODEX/Koseoglu Apps logolar/BENIOKU.txt`.
- Uygulama sitelerinin alt bilgisinde "Bir Köseoğlu Apps uygulamasıdır" + `koyu-zemin` logo var (vakitce.com, fincanatlasi.github.io).

## Platform rozetleri
- Android: `badge live` "Google Play'de" (yalnız Play'de herkese açık uygulama) ya da `badge` "Yakında Google Play'de" (kapalı test).
- iOS: `badge ios` "iOS — Yakında" (İngilizce sayfalarda "Coming soon to iOS"). Yalnız yazı; Apple logosu/simgesi kullanılmaz (Apple marka kuralları, 03.12 kararı).
- App Store'a çıkmamış uygulamaya App Store bağlantısı konmaz; test (`APP_STORE_IZINLI`) bunu engeller.

## Test
`python tools/site_check.py` (dış bağlantılarla: `--dis`). Korunan eski URL'ler, iç bağlantılar, sitemap, SEO alanları,
taslak sayfaların main'e girmemesi (`data-taslak` + noindex), eski çalışma adları ve sahte App Store bağlantıları.
Görseller: her PNG/JPG'nin yanında `.webp` (`<picture>`); yeni görselde aynı düzen.
