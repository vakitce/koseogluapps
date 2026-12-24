# koseogluapps.com

Köseoğlu Apps çatı sitesi (GitHub Pages, `vakitce/koseogluapps`, alan adı GoDaddy).

- `/` — tüm uygulamalar
- `/vakitce/` — tanıtım; asıl site ve KVKK **vakitce.com**'da kalır (SEO + marka; Vakitçe sayfalarında Fincan Atlası geçmez)
- `/yumlings/` + `gizlilik/` + `privacy/` — oyunun adı 10.12.2026'da Dolu Dolu → Yumlings oldu (paket app.doludolu aynı).
- `/dolu-dolu/` — eski adres: ana sayfa /yumlings/'e yönlenir; `gizlilik/` + `privacy/` Play'de kayıtlı olduğu için tam içerikle (yeni adla) duruyor, Play'deki gizlilik adresi /yumlings/gizlilik/ yapılınca yönlendirmeye çevrilecek. (Daha eski vakitce.com/doludolu/ da buraya yönlenir.)
- `/damlix/gizlilik/` + `privacy/` — Damlix (renk sıralama oyunu, paket com.damlix.colorsort) gizlilik politikası; Play'e bu adres girilir. Tanıtım `/damlix/` + ana sayfa kartı (slogan "Her damla yerini bulsun!"; rozetler: Yakında Google Play'de + iOS — Yakında). Destek: koseogluapps@gmail.com.
- `/torkix/gizlilik/` + `privacy/` — Torkix (somun sıralama oyunu, paket com.torkix.nutsort) gizlilik politikası. Tanıtım `/torkix/` + ana sayfa kartı (slogan "Her somun kendi cıvatasına!"). Destek: koseogluapps@gmail.com (ortak adres, konu satırında [Torkix]).
- `/bakis/` + `gizlilik/` (KVKK aydınlatma dahil) + `privacy/` — Bakış (İngilizce kelime widget'ı, paket com.koseogluapps.bakis). Slogan TR "Her bakışta bir kelime", EN "One word at every glance"; ad her iki dilde "Bakış". Rozetler: Yakında Google Play'de + iOS — Yakında. Destek: koseogluapps@gmail.com (ortak adres, konu satırında [Bakış]). Görseller uygulama deposundaki `veri/araclar/site_gorselleri.py` ile üretilir.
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

## Yeni uygulama ekleme (hepsi aynı düzende)
Klasör (`/<uygulama>/` + `gizlilik/` KVKK aydınlatmalı + `privacy/`), ana sayfa kartı, **her sayfadaki menü** (aynı sıra), ana sayfa `title`/description/og, alt bilgide gizlilik bağlantısı, `sitemap.xml`. Vakitçe her listede ilk sırada kalır. Test menü ve sitemap tutarlılığını denetler.

## Test
`python tools/site_check.py` (dış bağlantılarla: `--dis`). Korunan eski URL'ler, iç bağlantılar, sitemap, SEO alanları,
taslak sayfaların main'e girmemesi (`data-taslak` + noindex), eski çalışma adları ve sahte App Store bağlantıları.
Görseller: her PNG/JPG'nin yanında `.webp` (`<picture>`); yeni görselde aynı düzen.

## PERONYA ön tanıtımı (3 Ara 2026)
- Yayında yalnız tanıtım: `/peronya/` (TR), `/peronya/en/` (EN) ve ana sayfadaki geniş kart (`.card.genis`). Gizlilik ve KVKK metni yayında (24 Ara 2026): `/peronya/gizlilik/`, `/peronya/privacy/`; oyun deposundaki `tools/privacy_page.py` ile oyundaki metinden üretilir, elle değiştirilmez. Kullanım koşulları henüz yayımlanmadı.
- Logo (24 Ara 2026): P monogramı, `peronya/marka/` (sayfa başlığı, sayfanın favicon'u, dokunmatik simge, ana sayfa kartı). Kaynağı oyun deposunda `brand/logo/`; elle değiştirilmez.
- Tanıtım görseli oyunun kendi görselidir: `peronya/gorsel/filo-*` (iki sayfa + ana sayfa kartı). Paylaşım görseli logoludur: `paylasim_tr/en_1200x630.jpg`. Eski `tanitim-*` konsept dosyaları, eski paylaşımlar kırılmasın diye yerinde durur.
- Yeni görsel yeni dosya adıyla konur (önbellekte eskisi kalmasın).
- Destek: `koseogluapps@gmail.com` (konu `[Peronya]`). Kesin çıkış tarihi ve mağaza bağlantısı yok; mağazaya çıkınca rozet `badge live` + gerçek bağlantı olur.
