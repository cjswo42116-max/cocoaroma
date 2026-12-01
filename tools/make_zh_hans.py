"""Generate zh-hans/index.html from zh-hant/index.html.

Run from Output/website:  python tools/make_zh_hans.py
Edit the Traditional page first, then re-run this script.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / "zh-hant" / "index.html").read_text(encoding="utf-8")

# 1) page-level swaps (locale, URLs, fonts, active language)
PAGE = [
    ('<html lang="zh-Hant">', '<html lang="zh-Hans">'),
    ('<link rel="canonical" href="https://spacocoaroma.com/zh-hant/">',
     '<link rel="canonical" href="https://spacocoaroma.com/zh-hans/">'),
    ('<meta property="og:url" content="https://spacocoaroma.com/zh-hant/">',
     '<meta property="og:url" content="https://spacocoaroma.com/zh-hans/">'),
    ('"url": "https://spacocoaroma.com/zh-hant/"', '"url": "https://spacocoaroma.com/zh-hans/"'),
    ('content="zh_TW"', 'content="zh_CN"'),
    ('Noto+Serif+TC', 'Noto+Serif+SC'),
    ('Noto+Sans+TC', 'Noto+Sans+SC'),
    ('<a href="./" hreflang="zh-Hant" lang="zh-Hant" aria-current="page">繁</a>',
     '<a href="../zh-hant/" hreflang="zh-Hant" lang="zh-Hant">繁</a>'),
    ('<a href="../zh-hans/" hreflang="zh-Hans" lang="zh-Hans">简</a>',
     '<a href="./" hreflang="zh-Hans" lang="zh-Hans" aria-current="page">简</a>'),
]

# 2) vocabulary that differs between Taiwan/HK and mainland usage
WORDS = [
    ("計程車／的士", "出租车"), ("額外儲值", "额外充值"), ("公營停車場", "公共停车场"),
    ("私訊", "私信"), ("範本", "模板"), ("影片", "视频"), ("藉由", "通过"),
    ("拖吊", "拖走"), ("包廂", "包间"), ("付現", "付现金"), ("回覆", "回复"),
    ("一則訊息", "一条消息"), ("傳訊息", "发消息"), ("傳WhatsApp", "发WhatsApp"),
    ("公車站", "公交站"), ("翻譯軟體", "翻译软件"),
    ("彷彿", "仿佛"), ("乾燥", "干燥"), ("帳", "账"),
]

# 3) character map (only characters used on this page that differ)
T = ("來個們備傳僅價儲兒內兩別則動務區協卻員問啟喚單嗎國圖場塊夠寫將專對島師帶幫廂後從憊懇懷擇擊數時會條業樂樓樣機歡殘氣沒況淨準溝溫滿漸濕濟為無煥熱營狀現當療發盡盤確礦積節範簡約純細結絡給經緊線繃義習聯腳膚臉臨與艙薦處裡覆見親覺觸訂計訊訴評詢話認誕語說請諒諮譯議護變讓買費貼購跡輕輪轉這連進過達適選還邊釋鈕鎖鎮鐘長門開間關隨雙離靜韓頁預頭頸題額顎顧風饋驗驟體鬆鮮鹽麼點東脫著於涼學慣車癒")
S = ("来个们备传仅价储儿内两别则动务区协却员问启唤单吗国图场块够写将专对岛师带帮厢后从惫恳怀择击数时会条业乐楼样机欢残气没况净准沟温满渐湿济为无焕热营状现当疗发尽盘确矿积节范简约纯细结络给经紧线绷义习联脚肤脸临与舱荐处里复见亲觉触订计讯诉评询话认诞语说请谅咨译议护变让买费贴购迹轻轮转这连进过达适选还边释钮锁镇钟长门开间关随双离静韩页预头颈题额颚顾风馈验骤体松鲜盐么点东脱着于凉学惯车愈")
assert len(T) == len(S), (len(T), len(S))
CMAP = str.maketrans(T, S)

out = src
for a, b in PAGE:
    assert a in out, a
    out = out.replace(a, b)
for a, b in WORDS:
    out = out.replace(a, b)

# keep the "繁" switcher label and the Korean taxi box untouched by the char map
out = out.translate(CMAP)

dest = ROOT / "zh-hans" / "index.html"
dest.parent.mkdir(exist_ok=True)
dest.write_text(out, encoding="utf-8")
print("wrote", dest)
