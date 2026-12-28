#!/usr/bin/env python3
"""koseogluapps.com site testi (derleme adımı yok; yalnız Python standart kitaplığı).

Kullanım (depo kökünden):
    python tools/site_check.py            # yerel kontroller
    python tools/site_check.py --dis      # + dış bağlantıların HTTP durumu
    python tools/site_check.py --canli    # main kurallarını her dalda uygula (birleştirme öncesi deneme)

Kontroller:
  1. Korunması gereken adresler (eski URL'ler, CNAME, doğrulama dosyası) duruyor.
  2. Her sayfada lang, viewport ve <title>; dizine açık sayfalarda açıklama ve canonical.
  3. İç bağlantılar, görseller ve srcset dosyaları var.
  4. sitemap.xml'deki her adres var ve noindex değil.
  5. Taslak sayfalar (data-taslak) noindex taşır, sitemap'te yoktur ve main dalında hiç bulunmaz;
     taslak olmayan sayfada karar kutusu/eksik alan/taslak bandı kalmaz; taslak-notlari/ main'de olmaz.
  6. Eski çalışma adları (RotaPiko, PikoStar) yayımlanan dosyalarda geçmez.
  7. App Store bağlantısı yalnız izin listesindeki (yayımlanmış) uygulamalar için olabilir.
  8. Diğer uygulamaların hukuki metin adresleri yerinde (bağlantı silinmemiş).
  9. Uygulama menüsü her sayfada aynı; sitemap'teki her uygulama klasörü menüde.
Çıkış kodu: hata varsa 1.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://koseogluapps.com"

# Yayında olan ve adresi değişmemesi gereken dosyalar.
KORUNAN = [
    "index.html", "404.html", "CNAME", ".nojekyll", "robots.txt", "sitemap.xml",
    "googlee47fc3157b10930f.html",
    "vakitce/index.html", "dolu-dolu/index.html", "dolu-dolu/gizlilik/index.html",
    "dolu-dolu/privacy/index.html", "fincan-atlasi/index.html",
    "assets/site.css", "assets/marka/favicon.ico", "assets/marka/apple-touch-icon.png",
]

# Başka sitelerdeki hukuki metinler: sitede en az bir yerden bağlantı vermeye devam etmeli.
DIS_HUKUKI = [
    "https://vakitce.com/privacy.html",
    "https://vakitce.com/terms.html",
    "https://fincan.koseogluapps.com/gizlilik/",
    "https://fincan.koseogluapps.com/kosullar/",
    "https://fincan.koseogluapps.com/acik-riza/",
    "https://fincan.koseogluapps.com/hesap-silme/",
]

# Açıklama/canonical zorunlu olmayan sayfalar: kopyalanmış eski hukuki metinler,
# hata sayfası ve Search Console doğrulama dosyası (içerikleri değiştirilmez).
SEO_MUAF = {"404.html", "googlee47fc3157b10930f.html",
            "dolu-dolu/gizlilik/index.html", "dolu-dolu/privacy/index.html"}

# Yayımlanmış iOS uygulamaları. Bir uygulama App Store'a çıkınca buraya eklenir;
# o zamana kadar App Store bağlantısı (sahte ya da tahmini) hata sayılır.
APP_STORE_IZINLI: set[str] = {
    "https://apps.apple.com/tr/app/id6813171332",  # Vakitçe (onay 17.12.2026)
    "https://apps.apple.com/tr/app/id6816379260",  # Fincan Atlası (iTunes lookup TR resultCount=1, 18.12.2026)
    "https://apps.apple.com/tr/app/id6848349839",  # Bakış (iTunes lookup TR resultCount=1, 18.12.2026)
    "https://apps.apple.com/tr/app/id6850820796",  # Bakış Almanca (iTunes lookup TR resultCount=1, 29.12.2026)
    "https://apps.apple.com/tr/app/id6848823618",  # Zipzix (iTunes lookup TR resultCount=1, 21.12.2026)
    "https://apps.apple.com/tr/app/id6848377942",  # Torkix (READY_FOR_SALE 21.12.2026; lookup ile doğrulandı)
    "https://apps.apple.com/tr/app/id6849131982",  # Yumlings (sayfa 200, Ahmet Koseoglu, 22.12.2026)
    "https://apps.apple.com/tr/app/id6848377817",  # Damlix (READY_FOR_SALE 21.12.2026; lookup ile doğrulandı)
}

ESKI_ADLAR = re.compile(r"rota\s*p[iı]ko|pikostar", re.I)
APP_STORE = re.compile(r"https?://(apps|itunes)\.apple\.com/[^\s\"'<>]+", re.I)
METIN_UZANTILARI = {".html", ".css", ".js", ".json", ".xml", ".txt", ".svg", ".webmanifest"}
HARIC_KLASORLER = {".git", "tools", "node_modules"}


class Sayfa(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.refs: list[str] = []
        self.meta: dict[str, str] = {}
        self.title = ""
        self._in_title = False
        self.lang = ""
        self.canonical = ""
        self.taslak = False
        self.imgs_boyutsuz: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "html":
            self.lang = a.get("lang", "")
        if "data-taslak" in a:
            self.taslak = True
        if tag == "title":
            self._in_title = True
        if tag == "meta":
            key = a.get("name") or a.get("property")
            if key:
                self.meta[key.lower()] = a.get("content", "")
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href", "")
        # preconnect/dns-prefetch yalnız sunucuya bağlantı ipucudur, açılan sayfa değil:
        # kök adres (ör. fonts.gstatic.com) 404 dönse de bağlantı kırık sayılmaz.
        ipucu = tag == "link" and set(a.get("rel", "").lower().split()) & {"preconnect", "dns-prefetch"}
        for attr in ("href", "src"):
            if a.get(attr) and not ipucu:
                self.refs.append(a[attr])
        if a.get("srcset"):
            self.refs += [p.strip().split()[0] for p in a["srcset"].split(",") if p.strip()]
        if tag == "img" and not (a.get("width") and a.get("height")):
            self.imgs_boyutsuz.append(a.get("src", "?"))

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def yayimlanan_dosyalar() -> list[Path]:
    out = []
    for p in ROOT.rglob("*"):
        if p.is_file() and not (set(p.relative_to(ROOT).parts[:-1]) & HARIC_KLASORLER) \
                and not p.name.startswith("."):
            out.append(p)
    return out


def hedef_dosya(sayfa: Path, ref: str) -> Path | None:
    """İç bağlantının işaret ettiği dosya; dış/özel bağlantılarda None."""
    ref = ref.split("#")[0].split("?")[0]
    if not ref or re.match(r"^[a-z][a-z0-9+.-]*:", ref, re.I) or ref.startswith("//"):
        return None
    base = ROOT if ref.startswith("/") else sayfa.parent
    p = (base / ref.lstrip("/")).resolve()
    if ref.endswith("/") or p.is_dir():
        p = p / "index.html"
    return p


def url_dosya(loc: str) -> Path:
    yol = loc.replace(SITE, "", 1) or "/"
    p = ROOT / yol.lstrip("/")
    return p / "index.html" if yol.endswith("/") else p


def git_dali() -> str:
    try:
        return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--abbrev-ref", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return "?"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dis", action="store_true", help="dış bağlantıların HTTP durumunu da kontrol et")
    ap.add_argument("--canli", action="store_true", help="dal adı ne olursa olsun canlı (main) kurallarını uygula")
    args = ap.parse_args()

    hatalar: list[str] = []
    uyarilar: list[str] = []
    dal = "main" if args.canli else git_dali()

    for k in KORUNAN:
        if not (ROOT / k).exists():
            hatalar.append(f"korunan dosya yok: {k}")

    if dal == "main" and any(p.is_file() for p in (ROOT / "taslak-notlari").rglob("*")):
        hatalar.append("taslak-notlari/ klasörü main dalında (yayına alınmadan önce silinmeli)")

    dosyalar = yayimlanan_dosyalar()
    sayfalar = {p: Sayfa() for p in dosyalar if p.suffix == ".html"}
    dis_baglantilar: dict[str, set[str]] = {}
    tum_metin = ""

    for p, s in sayfalar.items():
        rel = p.relative_to(ROOT).as_posix()
        html = p.read_text(encoding="utf-8")
        s.feed(html)
        tum_metin += html
        if rel == "googlee47fc3157b10930f.html":
            continue
        if not s.lang:
            hatalar.append(f"{rel}: <html lang> yok")
        if "viewport" not in s.meta:
            hatalar.append(f"{rel}: viewport meta yok")
        if not s.title.strip():
            hatalar.append(f"{rel}: <title> boş")
        noindex = "noindex" in s.meta.get("robots", "")
        taslak_izi = any(k in html for k in ('class="karar"', 'class="eksik"', "taslak-bant"))
        if taslak_izi and not s.taslak:
            hatalar.append(f"{rel}: taslak işareti (karar/eksik/taslak-bant) kalmış ama sayfa taslak değil")
        if s.taslak:
            if not noindex:
                hatalar.append(f"{rel}: taslak sayfa noindex değil")
            if dal == "main":
                hatalar.append(f"{rel}: taslak sayfa main dalında (canlıya çıkar!)")
        if rel not in SEO_MUAF and not noindex:
            d = s.meta.get("description", "")
            if not d:
                hatalar.append(f"{rel}: meta description yok")
            elif not 70 <= len(d) <= 200:
                uyarilar.append(f"{rel}: description uzunluğu {len(d)} (öneri 70–200)")
            if not s.canonical:
                hatalar.append(f"{rel}: canonical yok")
            elif url_dosya(s.canonical).resolve() != p.resolve():
                hatalar.append(f"{rel}: canonical başka sayfayı gösteriyor ({s.canonical})")
            if "og:title" not in s.meta:
                uyarilar.append(f"{rel}: og:title yok")
        for img in s.imgs_boyutsuz:
            uyarilar.append(f"{rel}: width/height'sız görsel {img}")
        for ref in s.refs:
            hedef = hedef_dosya(p, ref)
            if hedef is None:
                if ref.startswith(SITE):  # kendi sitemiz: yerel dosyadan doğrula (taslaklar henüz yayında değil)
                    if not url_dosya(ref.split("#")[0].split("?")[0]).exists():
                        hatalar.append(f"{rel}: kırık site içi mutlak bağlantı {ref}")
                elif ref.startswith(("http://", "https://")):
                    dis_baglantilar.setdefault(ref, set()).add(rel)
                continue
            if not hedef.exists():
                hatalar.append(f"{rel}: kırık iç bağlantı {ref}")

    # Diğer metin dosyaları (css/json/xml) da eski ad ve App Store kontrolüne girer.
    for p in dosyalar:
        if p.suffix in METIN_UZANTILARI and p.suffix != ".html":
            tum_metin += p.read_text(encoding="utf-8", errors="ignore")
    for p in dosyalar:
        if p.suffix in METIN_UZANTILARI:
            m = ESKI_ADLAR.search(p.read_text(encoding="utf-8", errors="ignore"))
            if m:
                hatalar.append(f"{p.relative_to(ROOT).as_posix()}: eski çalışma adı geçiyor ({m.group(0)})")
        if re.search(r"rota.?p[iı]ko|concept", p.name, re.I) and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            hatalar.append(f"{p.relative_to(ROOT).as_posix()}: onaysız konsept/eski marka görseli")
    for m in APP_STORE.finditer(tum_metin):
        if m.group(0) not in APP_STORE_IZINLI:
            hatalar.append(f"izin listesinde olmayan App Store bağlantısı: {m.group(0)}")

    for url in DIS_HUKUKI:
        if url not in tum_metin:
            hatalar.append(f"hukuki metin bağlantısı kaldırılmış: {url}")

    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    for loc in re.findall(r"<loc>([^<]+)</loc>", sm):
        f = url_dosya(loc)
        if not f.exists():
            hatalar.append(f"sitemap: dosyası olmayan adres {loc}")
        elif f in sayfalar and ("noindex" in sayfalar[f].meta.get("robots", "") or sayfalar[f].taslak):
            hatalar.append(f"sitemap: noindex/taslak sayfa listelenmiş {loc}")

    # 9. Uygulama menüsü: her sayfadaki menü aynı uygulamaları aynı sırayla listeler (yeni uygulama her yere eklenir).
    menuler = {}
    for p in sayfalar:
        m = re.search(r'<nav class="nav"[^>]*>(.*?)</nav>', p.read_text(encoding="utf-8"), re.S)
        if m:
            menuler[p.relative_to(ROOT).as_posix()] = [re.sub(r"/en/$", "/", h) for h in re.findall(r'href="([^"]+)"', m.group(1))]
    ana_menu = menuler.get("index.html", [])
    for rel, liste in menuler.items():
        if liste != ana_menu:
            hatalar.append(f"{rel}: uygulama menüsü ana sayfadakiyle aynı değil ({', '.join(liste)})")
    for loc in re.findall(r"<loc>https://koseogluapps\.com/([^/<]+)/</loc>", (ROOT / "sitemap.xml").read_text(encoding="utf-8")):
        if ana_menu and f"/{loc}/" not in ana_menu:
            hatalar.append(f"sitemap'teki /{loc}/ ana sayfa menüsünde yok")

    if args.dis:
        for url, kaynak in sorted(dis_baglantilar.items()):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (site-check)"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    kod = r.status
            except urllib.error.HTTPError as e:
                kod = e.code
            except Exception as e:  # ağ hatası
                kod = f"hata: {e.__class__.__name__}"
            durum = "ok" if isinstance(kod, int) and kod < 400 else "KIRIK"
            print(f"  [{durum}] {kod} {url}")
            if durum != "ok":
                hatalar.append(f"kırık dış bağlantı {url} ({kod}) — {', '.join(sorted(kaynak))}")

    print(f"Dal: {dal} · {len(sayfalar)} sayfa · {len(dis_baglantilar)} dış bağlantı")
    for u in uyarilar:
        print(f"  UYARI {u}")
    for h in hatalar:
        print(f"  HATA  {h}")
    print("SONUÇ:", "GEÇTİ" if not hatalar else f"{len(hatalar)} HATA")
    return 1 if hatalar else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
