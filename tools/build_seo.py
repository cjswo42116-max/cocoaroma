"""Rebuild the structured data (JSON-LD) in every language page.

Run from Output/website after editing any page:
    python tools/make_zh_hans.py   # if zh-hant changed
    python tools/build_seo.py

It reads the visible menu rows and FAQ of each page and writes two
<script type="application/ld+json"> blocks into its <head>:
  1. DaySpa  — name, address, hours, phone, WhatsApp booking, menu & prices
  2. FAQPage — the page's own FAQ, question by question
So the data AI search reads always matches what visitors see.
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://spacocoaroma.com"
WA = "https://wa.me/821030721527"
LINE = "https://line.me/ti/p/v2SKkwt7xD"

PAGES = {
    "en": {
        "file": "index.html", "url": f"{SITE}/", "lang": "en", "book": "whatsapp",
        "desc": ("Private aroma spa near Hamdeok Beach, Jeju Island, Korea. Bamboo therapy "
                 "(Signature Reset), Jeju aroma therapy with hot stones, and warm aroma sauna. "
                 "English menu and consultation. Book via WhatsApp."),
    },
    "ja": {
        "file": "ja/index.html", "url": f"{SITE}/ja/", "lang": "ja", "book": "line",
        "desc": "韓国・済州島の咸徳（ハムドク）ビーチ近くのプライベートアロマスパ。バンブーセラピー（Signature Reset）、ホットストーンを使う済州アロマセラピー、アロマサウナ。英語メニューとカウンセリング、LINEで予約。",
    },
    "zh-hant": {
        "file": "zh-hant/index.html", "url": f"{SITE}/zh-hant/", "lang": "zh-Hant", "book": "line",
        "desc": "位於韓國濟州島咸德海水浴場旁的私人芳療SPA。竹子療程（Signature Reset）、濟州芳香療法與熱石、芳香桑拿。英文菜單與諮詢，WhatsApp預約。",
    },
    "zh-hans": {
        "file": "zh-hans/index.html", "url": f"{SITE}/zh-hans/", "lang": "zh-Hans", "book": "whatsapp",
        "desc": "位于韩国济州岛咸德海水浴场旁的私人芳疗SPA。竹子疗程（Signature Reset）、济州芳香疗法与热石、芳香桑拿。英文菜单与咨询，WhatsApp预约。",
    },
}

BLOCK = re.compile(r'\n  <script type="application/ld\+json"[^>]*>.*?</script>', re.S)


def text(s):
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def menu(page_html):
    """Each .menu-cat → (category, [(name, minutes, price)])."""
    cats = []
    for block in re.findall(r'<div class="menu-cat reveal">(.*?)</ul>', page_html, re.S):
        cat = text(re.search(r"<h3>(.*?)</h3>", block, re.S).group(1))
        items = []
        for name_html, meta in re.findall(
                r'<div class="row-name">(.*?)</div><div class="row-meta">(.*?)</div>', block, re.S):
            name = text(name_html.split("<span")[0])
            mins = re.search(r"(\d+)", meta).group(1)
            price = re.search(r"₩([\d,]+)", meta).group(1).replace(",", "")
            note = re.search(r'<span class="row-note">(.*?)</span>', name_html, re.S)
            items.append((name, int(mins), int(price), text(note.group(1)) if note else ""))
        cats.append((cat, items))
    return cats


def faq(page_html):
    return [(text(q), text(a)) for q, a in re.findall(
        r"<details>\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>\s*</details>", page_html, re.S)]


def build(key, cfg):
    path = ROOT / cfg["file"]
    src = path.read_text(encoding="utf-8")

    catalog = []
    for cat, items in menu(src):
        catalog.append({
            "@type": "OfferCatalog",
            "name": cat,
            "itemListElement": [{
                "@type": "Offer",
                "price": price,
                "priceCurrency": "KRW",
                "itemOffered": {
                    "@type": "Service",
                    "name": name,
                    **({"description": note} if note else {}),
                    "duration": f"PT{mins}M",
                },
            } for name, mins, price, note in items],
        })

    wa_contact = {
        "@type": "ContactPoint",
        "contactType": "reservations",
        "telephone": "+82-10-3072-1527",
        "url": WA,
        "availableLanguage": ["English", "Korean"],
        "description": "Bookings and questions by WhatsApp message",
    }
    line_contact = {
        "@type": "ContactPoint",
        "contactType": "reservations",
        "url": LINE,
        "availableLanguage": ["English", "Korean"],
        "description": "Bookings and questions by LINE message (for guests from Japan, Taiwan and Hong Kong)",
    }
    if cfg["book"] == "line":
        contacts, book_url = [line_contact, wa_contact], LINE
    else:
        contacts, book_url = [wa_contact, line_contact], WA

    spa = {
        "@context": "https://schema.org",
        "@type": "DaySpa",
        "@id": f"{SITE}/#spa",
        "name": "SPA CoCoAroma",
        "alternateName": ["함덕코코아로마", "코코아로마", "Hamdeok CoCoAroma", "CoCoAroma Spa Jeju"],
        "url": cfg["url"],
        "inLanguage": cfg["lang"],
        "description": cfg["desc"],
        "image": [f"{SITE}/assets/img/hero.jpg", f"{SITE}/assets/img/traveler.jpg"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "2F, Shinhyup Bank Building, 550 Sinbuk-ro, Jocheon-eup",
            "addressLocality": "Jeju-si",
            "addressRegion": "Jeju-do",
            "addressCountry": "KR",
        },
        "hasMap": "https://maps.google.com/?q=SPA+CoCoAroma+550+Sinbuk-ro+Jocheon-eup+Jeju",
        "telephone": "+82-64-783-8782",
        "contactPoint": contacts,
        "openingHoursSpecification": [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": "11:00",
            "closes": "21:00",
        }],
        "priceRange": "₩50,000–₩300,000",
        "currenciesAccepted": "KRW",
        "paymentAccepted": "Cash, Credit Card, Apple Pay, Alipay, WeChat Pay",
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Treatments", "itemListElement": catalog},
        "potentialAction": {
            "@type": "ReserveAction",
            "target": {
                "@type": "EntryPoint",
                "urlTemplate": book_url,
                "actionPlatform": ["https://schema.org/DesktopWebPlatform",
                                   "https://schema.org/MobileWebPlatform"],
            },
            "result": {"@type": "Reservation", "name": "Spa treatment booking"},
        },
        "sameAs": [
            "https://www.instagram.com/_coco_aroma",
            "https://www.tripadvisor.com/Attraction_Review-g297885-d32988429-Reviews-Hamdeok_Coco_Aroma-Jeju_Jeju_Island.html",
        ],
    }

    qa = faq(src)
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "inLanguage": cfg["lang"],
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa],
    }

    def tag(obj, id_):
        body = json.dumps(obj, ensure_ascii=False, indent=2).replace("</", "<\\/")
        body = "\n".join("  " + line for line in body.splitlines())
        return f'\n  <script type="application/ld+json" id="{id_}">\n{body}\n  </script>'

    new_blocks = tag(spa, "ld-spa") + tag(faq_ld, "ld-faq")
    stripped = BLOCK.sub("", src)
    assert "</head>" in stripped
    out = stripped.replace("\n</head>", new_blocks + "\n</head>", 1)
    path.write_text(out, encoding="utf-8")
    n_items = sum(len(c["itemListElement"]) for c in catalog)
    print(f"{key}: {len(catalog)} categories, {n_items} treatments, {len(qa)} FAQ")


for k, c in PAGES.items():
    build(k, c)
