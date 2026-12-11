"""Generate both Chinese pages from one template.

    tools/zh-template.html  (Traditional Chinese, WhatsApp booking)  ← edit this
        → zh-hant/index.html   Traditional, booking via LINE   (Taiwan / Hong Kong)
        → zh-hans/index.html   Simplified,  booking via WhatsApp

Run from Output/website, then rebuild the structured data:
    python tools/make_zh.py
    python tools/build_seo.py
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATE = (ROOT / "tools" / "zh-template.html").read_text(encoding="utf-8")
TEMPLATE = re.sub(r'\n  <script type="application/ld\+json"[^>]*>.*?</script>', "", TEMPLATE, flags=re.S)

LINE_URL = "https://line.me/ti/p/v2SKkwt7xD"
LINE_SVG = ('<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 5C9.37 5 4 9.33 4 14.67c0 4.78 4.24 8.79 '
            '9.97 9.55.39.08.92.26 1.05.59.12.3.08.78.04 1.09l-.17 1.02c-.05.3-.24 1.18 1.04.64 1.28-.54 6.9-4.06 '
            '9.41-6.95C27.07 18.71 28 16.8 28 14.67 28 9.33 22.63 5 16 5z"/></svg>')


def replace_once(s, a, b):
    assert s.count(a) == 1, a
    return s.replace(a, b)


def to_line(s):
    """Swap every WhatsApp booking path for LINE (Traditional page)."""
    s = re.sub(r'href="https://wa\.me/821030721527[^"]*"', f'href="{LINE_URL}"', s)
    s = replace_once(s, "點擊按鈕 — 會自動填好簡短的英文範本。只要填上姓名、日期和療程。",
                     "點擊按鈕加入LINE好友 — 傳訊息告訴我們姓名、日期、療程和人數。")
    s = replace_once(s, "<p class=\"book-alt\">WhatsApp +82 10-3072-1527 · 或在",
                     "<p class=\"book-alt\">加入LINE好友後直接傳訊息即可 · 或在")
    s = replace_once(s, "<!-- Floating WhatsApp -->", "<!-- Floating LINE -->")
    s = replace_once(s, '<a class="wa-float"', '<a class="wa-float line-float"')
    s = re.sub(r'(<a class="wa-float line-float".*?)<svg viewBox="0 0 32 32".*?</svg>',
               lambda m: m.group(1) + LINE_SVG, s, flags=re.S)
    s = s.replace("WhatsApp", "LINE")
    assert "wa.me" not in s
    return s


# ---- Simplified: page-level swaps, mainland vocabulary, character map ----
PAGE = [
    ('<html lang="zh-Hant">', '<html lang="zh-Hans">'),
    ('<link rel="canonical" href="https://spacocoaroma.com/zh-hant/">',
     '<link rel="canonical" href="https://spacocoaroma.com/zh-hans/">'),
    ('<meta property="og:url" content="https://spacocoaroma.com/zh-hant/">',
     '<meta property="og:url" content="https://spacocoaroma.com/zh-hans/">'),
    ('content="zh_TW"', 'content="zh_CN"'),
    ('Noto+Serif+TC', 'Noto+Serif+SC'),
    ('Noto+Sans+TC', 'Noto+Sans+SC'),
    ('<a href="./" hreflang="zh-Hant" lang="zh-Hant" aria-current="page">繁</a>',
     '<a href="../zh-hant/" hreflang="zh-Hant" lang="zh-Hant">繁</a>'),
    ('<a href="../zh-hans/" hreflang="zh-Hans" lang="zh-Hans">简</a>',
     '<a href="./" hreflang="zh-Hans" lang="zh-Hans" aria-current="page">简</a>'),
]

WORDS = [
    ("計程車／的士", "出租车"), ("額外儲值", "额外充值"), ("公營停車場", "公共停车场"),
    ("私訊", "私信"), ("範本", "模板"), ("影片", "视频"), ("藉由", "通过"),
    ("拖吊", "拖走"), ("包廂", "包间"), ("付現", "付现金"), ("回覆", "回复"),
    ("一則訊息", "一条消息"), ("傳訊息", "发消息"), ("傳WhatsApp", "发WhatsApp"),
    ("公車站", "公交站"), ("翻譯軟體", "翻译软件"),
    ("彷彿", "仿佛"), ("乾燥", "干燥"), ("帳", "账"),
]

T = ("來個們備傳僅價儲兒內兩別則動務區協卻員問啟喚單嗎國圖場塊夠寫將專對島師帶幫廂後從憊懇懷擇擊數時會條業樂樓樣機歡殘氣沒況淨準溝溫滿漸濕濟為無煥熱營狀現當療發盡盤確礦積節範簡約純細結絡給經緊線繃義習聯腳膚臉臨與艙薦處裡覆見親覺觸訂計訊訴評詢話認誕語說請諒諮譯議護變讓買費貼購跡輕輪轉這連進過達適選還邊釋鈕鎖鎮鐘長門開間關隨雙離靜韓頁預頭頸題額顎顧風饋驗驟體鬆鮮鹽麼點東脫著於涼學慣車癒寶")
S = ("来个们备传仅价储儿内两别则动务区协却员问启唤单吗国图场块够写将专对岛师带帮厢后从惫恳怀择击数时会条业乐楼样机欢残气没况净准沟温满渐湿济为无焕热营状现当疗发尽盘确矿积节范简约纯细结络给经紧线绷义习联脚肤脸临与舱荐处里复见亲觉触订计讯诉评询话认诞语说请谅咨译议护变让买费贴购迹轻轮转这连进过达适选还边释钮锁镇钟长门开间关随双离静韩页预头颈题额颚顾风馈验骤体松鲜盐么点东脱着于凉学惯车愈宝")
assert len(T) == len(S), (len(T), len(S))
CMAP = str.maketrans(T, S)


def to_hans(s):
    for a, b in PAGE:
        s = replace_once(s, a, b)
    for a, b in WORDS:
        s = s.replace(a, b)
    # the Japanese switcher label must stay in Japanese script
    s = s.translate(CMAP).replace('lang="ja">日本语</a>', 'lang="ja">日本語</a>')
    # mainland guests may not have WhatsApp: hotel front desk can phone the shop
    s, n = re.subn(r'(<p class="book-alt">.*?</p>)',
                   r'\1\n      <p class="book-alt book-hotel">没有WhatsApp？请酒店前台帮您致电预约：'
                   r'<a href="tel:+82647838782">064-783-8782</a></p>', s, count=1, flags=re.S)
    assert n == 1
    return s


for folder, html in (("zh-hant", to_line(TEMPLATE)), ("zh-hans", to_hans(TEMPLATE))):
    dest = ROOT / folder / "index.html"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(html, encoding="utf-8")
    print("wrote", dest.relative_to(ROOT))
