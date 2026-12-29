import datetime
import re
from html import escape
from pathlib import Path

# Generates every page of the EON site. The document bodies (changelog / privacy /
# terms) are read back from the current pages themselves — edit those <article>s in
# place (e.g. add a new release to changelog.html), then re-run this to refresh the
# shared header / footer across all pages.
OUT = Path(__file__).resolve().parent.parent
SRC = OUT

APP_EN = "https://apps.apple.com/app/id6771706897"
APP_ZH = "https://apps.apple.com/cn/app/id6771706897"
SITE_URL = "https://eatlei.github.io/eon-site/"
SITE_DESCRIPTION = "EON tracks your subscriptions, reminds you before renewals and shows where your money goes. Free, private, on iPhone, iPad and Mac."

HEAD = """<!DOCTYPE html>
<html lang="en" data-lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
  <title>{title_en}</title>
  <meta name="description" content="{description}" />{page_metadata}
  <script>
    (function () {{
      var l;
      try {{ l = localStorage.getItem("eon-lang"); }} catch (e) {{}}
      if (l !== "zh" && l !== "en") l = (navigator.language || "en").toLowerCase().indexOf("zh") === 0 ? "zh" : "en";
      var h = document.documentElement;
      h.setAttribute("data-lang", l);
      h.setAttribute("lang", l === "zh" ? "zh-Hans" : "en");
      h.dataset.titleEn = {title_en_js};
      h.dataset.titleZh = {title_zh_js};
      document.title = l === "zh" ? h.dataset.titleZh : h.dataset.titleEn;
    }})();
  </script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap" rel="stylesheet" />
  <link rel="preload" href="fonts/Fraunces-Display.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="preload" href="fonts/Fraunces-Display-Italic.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" integrity="sha512-SnH5WK+bZxgPHs44uWIX+LLJAJ9/2PkPKZ5QiAj6Ta86w+fsb2TkcmfRyVX3pBnMFcV7oQPJkl9QevSCWr3W6A==" crossorigin="anonymous" referrerpolicy="no-referrer" />
  <link rel="icon" href="assets/favicon.png" type="image/png" />
  <link rel="apple-touch-icon" href="icon.png" />
  <link rel="stylesheet" href="styles.css" />
</head>
<body class="{body_class}">
  <!-- Night sky + a moon that slowly walks through its phases (drawn in main.js). -->
  <div class="bg" aria-hidden="true">
    <canvas class="sky" data-moon="{moon}"></canvas>
    <div class="bg-grain"></div>
  </div>
"""

NAV = [
    ("home", "index.html", "Home", "首页"),
    ("calculator", "purchase-cost-calculator.html", "Calculator", "买断计算器"),
    ("changelog", "changelog.html", "Changelog", "更新日志"),
    ("privacy", "privacy.html", "Privacy", "隐私"),
    ("contact", "contact.html", "Contact", "联系"),
]


def bi(en, zh):
    return f'<span class="en">{en}</span><span class="zh">{zh}</span>'


def app_link(cls, inner, extra=""):
    return (f'<a class="{cls}" href="{APP_EN}" data-href-en="{APP_EN}" data-href-zh="{APP_ZH}"'
            f' target="_blank" rel="noopener"{extra}>{inner}</a>')


def header(active):
    links = []
    for key, href, en, zh in NAV:
        a = ' is-active" aria-current="page' if key == active else ""
        links.append(f'        <a class="nav-link{a}" href="{href}">{bi(en, zh)}</a>')
    mlinks = []
    for i, (key, href, en, zh) in enumerate(NAV):
        a = ' is-active" aria-current="page' if key == active else ""
        mlinks.append(f'      <a class="mobile-link{a}" href="{href}" style="--i: {i}">{bi(en, zh)}</a>')
    apple = '<i class="fa-brands fa-apple" aria-hidden="true"></i>'
    download_order = f' style="--i: {len(NAV)}"'
    return f"""
  <div class="page">
    <header class="header">
      <a class="logo" href="index.html" aria-label="EON">
        <img src="assets/logo.webp" alt="" width="52" height="52" />
      </a>

      <nav class="nav" aria-label="Primary">
{chr(10).join(links)}
      </nav>

      <div class="header-end">
      {app_link("sign-in", apple + " " + bi("Download", "下载"))}

      <div class="lang">
        <button class="lang-toggle" type="button" aria-haspopup="menu" aria-expanded="false" aria-controls="lang-menu" aria-label="Language / 语言">
          <i class="fa-solid fa-globe" aria-hidden="true"></i>
          <span class="lang-current">{bi("EN", "中")}</span>
          <i class="fa-solid fa-chevron-down lang-chevron" aria-hidden="true"></i>
        </button>
        <div class="lang-menu" id="lang-menu" role="menu" aria-label="Language / 语言">
          <button type="button" role="menuitemradio" data-l="zh" lang="zh-Hans">简体中文 <i class="fa-solid fa-check" aria-hidden="true"></i></button>
          <button type="button" role="menuitemradio" data-l="en" lang="en">English <i class="fa-solid fa-check" aria-hidden="true"></i></button>
        </div>
      </div>

      <button class="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="mobile-menu">
        <span></span><span></span><span></span>
      </button>
      </div>
    </header>

    <div class="menu-overlay" hidden></div>
    <nav class="mobile-menu" id="mobile-menu" aria-label="Mobile" hidden>
{chr(10).join(mlinks)}
      {app_link("mobile-sign-in", apple + " " + bi("Download on the App Store", "在 App Store 下载"), download_order)}
    </nav>
"""


FOOT_SCRIPT = """
  <script src="main.js"></script>
</body>
</html>
"""


def doc_footer():
    return f"""
    <footer class="doc-footer">
      <div class="doc-footer-links">
        <a href="index.html">{bi("Home", "首页")}</a>
        <a href="purchase-cost-calculator.html">{bi("Calculator", "买断计算器")}</a>
        <a href="changelog.html">{bi("Changelog", "更新日志")}</a>
        <a href="privacy.html">{bi("Privacy", "隐私政策")}</a>
        <a href="terms.html">{bi("Terms", "使用条款")}</a>
        <a href="contact.html">{bi("Contact", "联系")}</a>
      </div>
      <p>© 2026 EON · <a href="mailto:hi@thisleon.com">hi@thisleon.com</a></p>
    </footer>
  </div>
"""


def js(s):
    return '"' + s.replace('"', '\\"') + '"'


def head(title_en, title_zh, body_class, moon, description=SITE_DESCRIPTION, page_metadata=""):
    return HEAD.format(title_en=title_en, title_en_js=js(title_en), title_zh_js=js(title_zh),
                       body_class=body_class, moon=moon, description=escape(description, quote=True),
                       page_metadata=page_metadata)


# ---------- Home ----------
#
# The home page is one long scroll: the hero (moon + headline + a pile of falling
# subscription icons), the numbers, a run of feature sections built from the
# App Store screenshots (assets/shots/<en|zh>, exported from the store-shots project),
# a grid of smaller features, privacy, real App Store reviews and a closing CTA.

import json as _json

APP_REVIEWS_ZH = "https://apps.apple.com/cn/app/id6771706897?see-all=reviews"
RATINGS = _json.loads((OUT / "data" / "ratings.json").read_text(encoding="utf-8"))  # tools/fetch_ratings.py
APPLE_ICON = '<i class="fa-brands fa-apple" aria-hidden="true"></i>'

REGIONS = {  # storefront code -> (English, Chinese)
    "cn": ("China", "中国"), "us": ("United States", "美国"), "jp": ("Japan", "日本"),
    "hk": ("Hong Kong", "中国香港"), "sg": ("Singapore", "新加坡"), "nz": ("New Zealand", "新西兰"),
    "es": ("Spain", "西班牙"), "fi": ("Finland", "芬兰"), "tw": ("Taiwan", "中国台湾"),
    "gb": ("United Kingdom", "英国"), "ca": ("Canada", "加拿大"), "au": ("Australia", "澳大利亚"),
    "de": ("Germany", "德国"), "fr": ("France", "法国"), "kr": ("Korea", "韩国"), "it": ("Italy", "意大利"),
    "nl": ("Netherlands", "荷兰"), "se": ("Sweden", "瑞典"), "ch": ("Switzerland", "瑞士"),
    "my": ("Malaysia", "马来西亚"), "mo": ("Macao", "中国澳门"), "in": ("India", "印度"),
    "br": ("Brazil", "巴西"), "mx": ("Mexico", "墨西哥"),
}


def region(cc):
    en, zh = REGIONS.get(cc, (cc.upper(), cc.upper()))
    return en, zh


def as_of():
    d = datetime.date.fromisoformat(RATINGS["asOf"])
    return d.strftime("%b %-d, %Y"), f"{d.year} 年 {d.month} 月 {d.day} 日"


def rating_text():
    return f'{RATINGS["average"]:.1f}'


def shot(name, alt_en, alt_zh, cls="phone"):
    """A phone-framed app screenshot; the image follows the page language."""
    return (f'<figure class="{cls}">'
            f'<img class="en" src="assets/shots/en/{name}.webp" alt="{alt_en}" loading="lazy" decoding="async" width="600" height="1304" />'
            f'<img class="zh" src="assets/shots/zh/{name}.webp" alt="{alt_zh}" loading="lazy" decoding="async" width="600" height="1304" />'
            f'</figure>')


def stars_html():
    return '<span class="stars" aria-hidden="true">' + "".join('<i class="fa-solid fa-star"></i>' for _ in range(5)) + "</span>"


# ----- Hero -----
#
# The first screen: headline over the night sky while the icons of real subscription
# services rain down and pile up along the bottom (rain.js, Matter.js physics).
# Click to drop another; scroll away and the pile falls out of sight.
# Icons: tools/fetch_rain_icons.py -> assets/rain/*.webp + data/rain-icons.json.

RAIN_ICONS = _json.dumps(_json.loads((OUT / "data" / "rain-icons.json").read_text(encoding="utf-8")),
                         separators=(",", ":"))

def hero():
    count = RATINGS["count"]
    return f"""
    <div class="hero-screen">
    <main class="hero">
      <a class="trust anim" href="#reviews" style="--d: 0.05s">
        <span class="trust-rating">{stars_html()}<b>{rating_text()}</b></span>
        <span class="trust-text">{bi(f"{count} ratings worldwide", f"全球 {count} 个评分")}</span>
        <span class="trust-sep" aria-hidden="true"></span>
        <span class="trust-text">{bi("Free on iPhone, iPad &amp; Mac", "iPhone · iPad · Mac 免费")}</span>
      </a>

      <h1 class="headline anim">
        <span class="en">
          <span class="line" style="--ld: 0.12s">Every subscription,</span>
          <span class="line" style="--ld: 0.3s">in its <em>phase</em>.</span>
        </span>
        <span class="zh">
          <span class="line" style="--ld: 0.12s">每一笔订阅，</span>
          <span class="line" style="--ld: 0.3s">都有它的<em>月相</em>。</span>
        </span>
      </h1>

      <p class="subhead anim" style="--d: 0.28s">
        {bi("Track every renewal, get reminded before you're charged, and see where your money goes — private by design, synced through your own iCloud.",
            "记下每一次续费，扣费前提醒你，看清钱都花在了哪里 —— 隐私优先，只通过你自己的 iCloud 同步。")}
      </p>

      <div class="cta-row anim" style="--d: 0.4s">
        {app_link("cta", APPLE_ICON + " " + bi("Get EON free", "免费下载"))}
        <a class="cta-ghost" href="#features">{bi("See what it does", "看看它能做什么")} <i class="fa-solid fa-arrow-down" aria-hidden="true"></i></a>
      </div>
    </main>
    </div>

    <div class="rain" aria-hidden="true" data-icons="{escape(RAIN_ICONS)}"></div>
"""


def stats_band():
    stats = [
        ("$", 48, "", "Currencies, rates updated daily", "种货币，汇率每日更新"),
        ("#", 210, "", "Built-in service icons", "个内置服务图标"),
        ("*", 8, "", "Languages", "种语言"),
        ("%", 100, "%", "Free — no ads, no account", "免费 · 无广告 · 无需注册"),
    ]
    cells = "\n".join(f"""      <div class="stat">
        <span class="stat-icon" aria-hidden="true">{icon}</span>
        <span class="stat-value" data-target="{target}" data-suffix="{suffix}" data-decimals="0">0{suffix}</span>
        <span class="stat-label">{bi(en, zh)}</span>
      </div>""" for icon, target, suffix, en, zh in stats)
    return f"""
    <section class="stats reveal" aria-label="EON">
{cells}
    </section>"""


# ----- Feature sections -----

def feature(id_, eyebrow, title, lede, shots, flip=False, extra=""):
    """One feature: copy on one side, one or two phones on the other."""
    cls = "feature reveal" + (" flip" if flip else "")
    kind = "duo" if len(shots) == 2 else "solo"
    return f'''
    <section class="{cls}"{f' id="{id_}"' if id_ else ""}>
      <div class="feature-copy">
        <p class="eyebrow">{bi(*eyebrow)}</p>
        <h2>{bi(*title)}</h2>
        <p class="lede">{bi(*lede)}</p>{extra}
      </div>
      <div class="feature-shots {kind}">
        {"".join(shot(n, a_en, a_zh, "phone " + pos) for (n, a_en, a_zh), pos in zip(shots, ("back", "front") if kind == "duo" else ("solo",)))}
      </div>
    </section>'''


def moon_row():
    # Demo data, the same subscriptions as the App Store screenshots. main.js counts the
    # days down so each moon waxes toward full; "Today" is a full moon.
    items = [("netflix", "Netflix", 0, "#e50914"), ("spotify", "Spotify", 2, "#1db954"),
             ("chatgpt", "ChatGPT", 4, "#74aa9c"), ("claude", "Claude", 6, "#d97757"),
             ("notion", "Notion", 9, "#9a9a9a"), ("youtube", "YouTube", 12, "#ff3d3d")]
    li = "\n".join(f'''          <li class="moon-item" data-days="{d}" style="--tint: {c}">
            <svg class="moon-svg" viewBox="0 0 40 40" aria-hidden="true"><circle class="moon-dark" cx="20" cy="20" r="17" /><path class="moon-lit" d="" /></svg>
            <span class="moon-days"></span>
            <span class="moon-name"><img src="assets/icons/{key}.webp" alt="" width="16" height="16" />{name}</span>
          </li>''' for key, name, d, c in items)
    return f'''
        <ul class="moon-row" aria-hidden="true" data-today-en="Today" data-today-zh="今天" data-days-en="{{n}}d" data-days-zh="{{n}} 天">
{li}
        </ul>'''


def points(items):
    return "\n        <ul class=\"points\">" + "".join(
        f'\n          <li><i class="fa-solid {icon}" aria-hidden="true"></i>{bi(en, zh)}</li>' for icon, en, zh in items
    ) + "\n        </ul>"


def features():
    out = []
    out.append(feature(
        "features",
        ("Moon-phase countdown", "月相倒计时"),
        ("Fuller means sooner.<br />Full moon, billing day.", "越圆，越近。<br />满月那天扣费。"),
        ("Every subscription gets its own moon. It waxes as the next charge gets closer and is full on the day you’re billed, so you can tell what’s coming without reading a single date.",
         "每一笔订阅都有一轮自己的月亮。离扣费越近，月亮越圆，满月就是扣费那天。不用看日期，扫一眼就知道哪笔快到了。"),
        [("list", "Subscription list with a small moon on each row", "订阅列表，每一行都有一轮小月亮"),
         ("detail", "Subscription detail with a ring of moons around the Claude icon", "订阅详情：Claude 图标外一圈月相")],
        extra=moon_row()))
    out.append(feature(
        "upcoming",
        ("Upcoming &amp; reminders", "即将扣费 · 提醒"),
        ("A heads-up<br />before every charge.", "每一笔扣费，<br />都提前告诉你。"),
        ("Everything due in the next 7, 30 or 90 days, lined up by date, plus a calendar for the month or the whole year. Pick how many days ahead each subscription reminds you, and free trials remind you before they end.",
         "未来 7 天、30 天、90 天要扣的每一笔，按日子排好；也能按月或全年在日历里看。每笔订阅可以单独设提前几天提醒，免费试用结束前也会提醒你。"),
        [("upcoming", "Upcoming charges on a timeline", "即将扣费时间轴"),
         ("calendar", "Subscription calendar for December", "订阅日历：12 月")],
        flip=True,
        extra=points([("fa-bell", "Reminders are local notifications on your device", "提醒是本机通知，不经过任何服务器"),
                      ("fa-list-check", "Optionally add a renewal to Apple Reminders", "也可以把续费加进「提醒事项」")])))
    out.append(feature(
        "spending",
        ("Where the money goes", "钱花在哪"),
        ("See the whole picture,<br />in your currency.", "花了多少，<br />一目了然。"),
        ("Categories show your spending by month, quarter, year or all time. Lifetime totals add up what each subscription has cost you so far, with 48 currencies converted at daily rates.",
         "支出分类按月、季、年或全部看占比；累计支付算出每笔订阅至今一共花了多少。48 种货币按每日汇率换算成你的默认币种。"),
        [("categories", "Spending by category as a chart", "支出分类图表"),
         ("dashboard", "EON overview with this month’s total, how much has been charged and what’s next", "EON 总览：本月总额、已扣进度和接下来的扣费")]))
    out.append(feature(
        "buyouts",
        ("One-time purchases", "买断"),
        ("Apps you bought once<br />count too.", "买断的 App，<br />也算一笔账。"),
        ("Keep your one-time purchases next to your subscriptions. EON shows how long you’ve owned each one and what it works out to per day, month and year. Use it long enough and it becomes ∞ Indefinite.",
         "买断的 App 和订阅放在一起记。EON 会算出每个买断已经用了多久，折算到每天、每月、每年是多少钱；用得够久，日均几乎为零，就成了「∞ 无限期」。"),
        [("buyouts", "One-time purchases in a grid", "买断网格"),
         ("buyout-procreate", "Procreate owned for almost seven years, now Indefinite", "Procreate：已拥有 6 年 11 个月，∞ 无限期")],
        flip=True,
        extra=f'''
        <a class="text-link" href="purchase-cost-calculator.html">{bi("Try the purchase cost calculator", "试试买断成本计算器")} <i class="fa-solid fa-arrow-right" aria-hidden="true"></i></a>'''))
    out.append(feature(
        None,
        ("New ways to look", "换个角度看"),
        ("Orbits, and<br />a printed receipt.", "订阅星图，<br />和一张小票。"),
        ("Subscription Orbits draws your next charges as orbits, one per subscription. A full lap means billing day. Your lifetime spending also prints as a receipt. Both save as images you can share.",
         "订阅星图把接下来的扣费画成轨道，每笔订阅一条，走满一圈就是扣费日；累计支付还能打成一张小票。两样都能存成图片分享。"),
        [("orbit", "Subscription Orbits", "订阅星图"),
         ("receipt", "Lifetime spending printed as a receipt", "累计支付打成的小票")]))
    out.append(feature(
        "widgets",
        ("Widgets", "小组件"),
        ("On your Home Screen<br />and Lock Screen.", "桌面和锁屏，<br />随时看一眼。"),
        ("Moon phases, your next charge and this month’s total, without opening the app.",
         "订阅月相、下次扣费、本月总额，不用打开 App 就能看到。"),
        [("widgets", "EON widgets on the Home Screen", "桌面上的 EON 小组件")],
        flip=True))
    return "\n".join(out)


def devices_section():
    return f'''
    <section class="platforms reveal" id="ipad">
      <div class="section-head">
        <p class="eyebrow">{bi("iPhone · iPad · Mac", "iPhone · iPad · Mac")}</p>
        <h2>{bi("Made for every screen you use.", "每一块屏幕，都认真适配。")}</h2>
        <p class="lede center">{bi("A sidebar layout on iPad and Mac, and the inner and outer displays of iPhone Duo. Turn on iCloud sync and the same records show up everywhere, through your own iCloud.",
                                   "iPad 和 Mac 上是侧边栏布局，iPhone Duo 的内外屏也都适配好了。打开 iCloud 同步，同一份数据通过你自己的 iCloud 出现在每台设备上。")}</p>
      </div>
      <figure class="tablet">
        <img class="en" src="assets/shots/en/ipad-dashboard.webp" alt="EON overview on iPad" loading="lazy" decoding="async" width="1000" height="1333" />
        <img class="zh" src="assets/shots/zh/ipad-dashboard.webp" alt="iPad 上的 EON 总览" loading="lazy" decoding="async" width="1000" height="1333" />
      </figure>
    </section>'''


def more_grid():
    tiles = [
        ("fa-wand-magic-sparkles", "Match icons", "一键匹配图标",
         "Finds the real App Store icon by name. Nothing changes until you confirm.", "按名称从 App Store 找到真图标，确认后才替换。"),
        ("fa-file-import", "Import &amp; back up", "导入与备份",
         "Bring subscriptions in from a file, and keep JSON backups that can include icons.", "从文件导入订阅，JSON 备份可以连图标一起保存。"),
        ("fa-coins", "48 currencies", "48 种货币",
         "Rates update daily and everything adds up in your default currency.", "汇率每日更新，统一换算成你的默认币种。"),
        ("fa-chart-line", "Price history", "调价记录",
         "Price changes and extra charges live on each subscription’s timeline.", "涨价、追加支出都记在每笔订阅的时间轴上。"),
        ("fa-user-group", "Shared plans", "分摊",
         "Split a family plan and see the share you actually pay.", "家庭套餐分摊，看到你实际要付的那一份。"),
        ("fa-hourglass-half", "Free trials", "免费试用",
         "Track trials and get reminded before they turn into a charge.", "记下试用期，转成扣费之前提醒你。"),
        ("fa-clone", "Duplicate check", "重复检查",
         "Finds subscriptions you’ve entered twice and helps clean them up.", "找出录了两遍的订阅，帮你清理掉。"),
        ("fa-language", "8 languages", "8 种语言",
         "English, 简体中文, 繁體中文, 日本語, 한국어, Deutsch, Français, Español.", "English、简体中文、繁體中文、日本語、한국어、Deutsch、Français、Español。"),
    ]
    cells = "\n".join(f'''        <div class="tile">
          <i class="fa-solid {icon}" aria-hidden="true"></i>
          <h3>{bi(t_en, t_zh)}</h3>
          <p>{bi(d_en, d_zh)}</p>
        </div>''' for icon, t_en, t_zh, d_en, d_zh in tiles)
    return f'''
    <section class="more reveal" id="more">
      <div class="section-head">
        <p class="eyebrow">{bi("And more", "还有这些")}</p>
        <h2>{bi("The details add up.", "细节都替你想到了。")}</h2>
      </div>
      <div class="tile-grid">
{cells}
      </div>
    </section>'''


def privacy_band():
    items = [
        ("fa-user-slash", "No account", "无需注册", "Open it and start. There’s nothing to sign up for.", "打开就能用，没有账号可注册。"),
        ("fa-eye-slash", "No ads, no tracking", "无广告 · 无追踪", "No analytics, advertising or third-party tracking SDKs.", "没有统计分析、广告和第三方追踪 SDK。"),
        ("fa-mobile-screen", "On your device", "存在你的设备上", "Your records stay on your device and are never sent to our servers.", "你的记录保存在设备上，不会发到我们的服务器。"),
        ("fa-cloud", "Your own iCloud", "你自己的 iCloud", "Optional sync runs through your own iCloud, handled entirely by Apple.", "可选的同步走你自己的 iCloud，全程由 Apple 处理。"),
    ]
    cells = "\n".join(f'''        <div class="privacy-item">
          <i class="fa-solid {icon}" aria-hidden="true"></i>
          <h3>{bi(t_en, t_zh)}</h3>
          <p>{bi(d_en, d_zh)}</p>
        </div>''' for icon, t_en, t_zh, d_en, d_zh in items)
    return f'''
    <section class="privacy-band reveal" id="privacy">
      <div class="section-head">
        <p class="eyebrow">{bi("Private by design", "隐私优先")}</p>
        <h2>{bi("Your subscriptions are your business.", "你订了什么，只有你知道。")}</h2>
      </div>
      <div class="privacy-grid">
{cells}
      </div>
      <p class="section-note"><a href="privacy.html">{bi("Read the privacy policy", "阅读隐私政策")} <i class="fa-solid fa-arrow-right" aria-hidden="true"></i></a></p>
    </section>'''


# ----- Reviews -----

# Real App Store reviews, quoted as written ("…" marks a cut). Each one keeps its
# storefront and the language it was written in; the other page language shows our
# translation, tagged as one, with the original a tap away. So far every written
# review is from the China storefront (12 as of 2026-12-08; the feature requests and
# bug reports are left out). Add new ones from any storefront in the same shape —
# `title`/`text` need the original language plus "en" and "zh".
LANGS = {"zh": ("Chinese", "中文", "zh-Hans"), "en": ("English", "英文", "en"), "ja": ("Japanese", "日文", "ja"),
         "ko": ("Korean", "韩文", "ko"), "de": ("German", "德文", "de"), "fr": ("French", "法文", "fr"),
         "es": ("Spanish", "西班牙文", "es"), "fi": ("Finnish", "芬兰文", "fi")}

REVIEWS = [
    dict(cc="cn", lang="zh", name="向电子羊投降的失眠患者", date="2026-11-29",
         title={"zh": "十分推荐", "en": "Highly recommended"},
         text={"zh": "界面观感很好，针对国内外订阅可以直接选图标好评，订阅费用计算方式灵活的同时又很方便添加。完美的 app！",
               "en": "It looks great, and you can pick icons directly for both Chinese and international services. Costs are flexible to set up yet quick to add. A perfect app!"}),
    dict(cc="cn", lang="zh", name="xiLumia", date="2026-12-05",
         title={"zh": "优点与建议", "en": "What’s good, and a few suggestions"},
         text={"zh": "这款软件真的帮助了我很多，省去了我整理每月花在订阅上的钱的时间。整体的设计和适配也很优秀。…",
               "en": "This app has really helped me. It saves me the time I used to spend tallying what I pay for subscriptions each month. The design and device support are excellent too. …"}),
    dict(cc="cn", lang="zh", name="贾森基德觉得难看", date="2026-12-03",
         title={"zh": "好用好用", "en": "So easy to use"},
         text={"zh": "界面非常简洁 到期扣费的app和充值剩余天数也一目了然 刚才反馈了一个我以为没有但是早就有的功能哈哈 希望老师能一直做下去！",
               "en": "A really clean interface. Which apps are about to charge and how many days are left are clear at a glance. I just sent feedback asking for a feature I thought was missing, and it turns out it was there all along, haha. I hope you keep making this!"}),
    dict(cc="cn", lang="zh", name="zhou周", date="2026-09-26",
         title={"zh": "好用！", "en": "Great to use!"},
         text={"zh": "免费又有设计感，考虑到了各种订阅的途径，没有理由不强推！",
               "en": "Free and well designed, and it covers every way you might be subscribed. No reason not to recommend it!"}),
    dict(cc="cn", lang="zh", name="阿卡林お.", date="2026-10-24",
         title={"zh": "个人感觉非常实用的一个软件", "en": "Genuinely useful"},
         text={"zh": "开发者不收费布局和ui很舒服，请你一定要一直更新下去啊😭😭😭😭",
               "en": "The developer doesn’t charge for it, and the layout and UI feel so comfortable. Please keep updating it 😭😭😭😭"}),
    dict(cc="cn", lang="zh", name="TIan天涯过客", date="2026-11-26",
         title={"zh": "使用体验很好", "en": "A great experience"},
         text={"zh": "很好看的设计与排版", "en": "Beautiful design and layout."}),
    dict(cc="cn", lang="zh", name="night_sky123", date="2026-07-15",
         title={"zh": "超好用", "en": "So good"},
         text={"zh": "老公儿子嫂子爷爷奶奶爸爸妈妈全家都爱玩的app！",
               "en": "My husband, my son, my sister-in-law, my grandparents, my mom and dad: the whole family loves this app!"}),
    dict(cc="cn", lang="zh", name="十一点准时睡觉", date="2026-11-26",
         title={"zh": "五星好评", "en": "Five stars"},
         text={"zh": "赞助作者一杯咖啡☕️", "en": "Bought the developer a coffee ☕️"}),
    dict(cc="cn", lang="zh", name="咕噜咕噜咕噜咚咚", date="2026-11-10",
         title={"zh": "好", "en": "Good"},
         text={"zh": "非常好", "en": "Really good."}),
]


def review_card(r):
    orig = r["lang"]
    o_en, o_zh, o_tag = LANGS[orig]
    out = []
    for page_lang in ("en", "zh"):
        cls = page_lang
        if page_lang == orig:
            out.append(f'''<div class="{cls}">
            <p class="review-title" lang="{o_tag}">{escape(r["title"][orig])}</p>
            <blockquote lang="{o_tag}">{escape(r["text"][orig])}</blockquote>
          </div>''')
        else:
            tag = f"Translated from {o_en}" if page_lang == "en" else f"译自{o_zh}"
            show = "Show original" if page_lang == "en" else "查看原文"
            out.append(f'''<div class="{cls}">
            <p class="review-title">{escape(r["title"][page_lang])}</p>
            <blockquote>{escape(r["text"][page_lang])}</blockquote>
            <details class="review-orig"><summary><i class="fa-solid fa-language" aria-hidden="true"></i> {tag} · {show}</summary>
              <p lang="{o_tag}"><b>{escape(r["title"][orig])}</b> {escape(r["text"][orig])}</p></details>
          </div>''')
    reg_en, reg_zh = region(r["cc"])
    return f'''        <figure class="review">
          <div class="review-top">{stars_html()}<span class="review-store">{bi("App Store · " + reg_en, "App Store · " + reg_zh)}</span></div>
          {"".join(out)}
          <figcaption><span class="review-name">{escape(r["name"])}</span><time datetime="{r["date"]}">{r["date"]}</time></figcaption>
        </figure>'''


def reviews():
    asof_en, asof_zh = as_of()
    fronts = RATINGS["storefronts"]
    cards = "\n".join(review_card(r) for r in REVIEWS)
    n = len(fronts)
    return f'''
    <section class="reviews reveal" id="reviews">
      <div class="section-head">
        <p class="eyebrow">{bi("Reviews", "用户评价")}</p>
        <h2>{bi("Loved around the world.", "来自世界各地的好评。")}</h2>
        <div class="rating">
          <span class="rating-num">{rating_text()}</span>
          <span class="rating-meta">{stars_html()}<span>{bi(f"{RATINGS['count']} ratings on the App Store in {n} countries and regions", f"{RATINGS['count']} 个评分，来自 {n} 个国家和地区的 App Store")}</span></span>
        </div>
      </div>
      <div class="review-grid">
{cards}
      </div>
      <p class="section-note">{bi(f"Ratings combined across App Store storefronts as of {asof_en}. Reviews are quoted as written; translations are marked.",
                                 f"评分为各地区 App Store 合计，截至 {asof_zh}。评价按原文摘录，翻译的会标注。")}
        <a href="{APP_REVIEWS_ZH}" data-href-en="https://apps.apple.com/app/id6771706897?see-all=reviews" data-href-zh="{APP_REVIEWS_ZH}" target="_blank" rel="noopener">{bi("Read reviews on the App Store", "在 App Store 查看")} <i class="fa-solid fa-arrow-up-right-from-square" aria-hidden="true"></i></a></p>
    </section>'''


def closing():
    return f'''
    <section class="closing reveal">
      <svg class="closing-moon" viewBox="0 0 120 120" aria-hidden="true"><defs><radialGradient id="cm" cx="42%" cy="38%" r="70%"><stop offset="0" stop-color="#fffaf0" /><stop offset="0.7" stop-color="#f0e4cc" /><stop offset="1" stop-color="#d8c7a6" /></radialGradient></defs><circle cx="60" cy="60" r="54" fill="url(#cm)" /></svg>
      <h2>{bi("Start with the next charge.", "从下一笔扣费开始。")}</h2>
      <p class="lede center">{bi("Free on the App Store. No ads, no account.", "App Store 免费下载，无广告，无需注册。")}</p>
      {app_link("cta", APPLE_ICON + " " + bi("Download on the App Store", "在 App Store 下载"))}
    </section>'''


def home():
    body = (hero()
            + '\n    <div class="home-sections">'
            + stats_band() + features() + devices_section() + more_grid() + privacy_band() + reviews() + closing()
            + "\n    </div>\n" + doc_footer())
    page = (head("EON — Every Subscription, In Its Phase", "EON：订阅管理 —— 每一笔订阅，都有它的月相",
                 "home", "hero")
            + header("home") + body
            + '\n  <script src="vendor/matter-0.20.0.min.js"></script>\n  <script src="rain.js"></script>'
            + FOOT_SCRIPT)
    return page


# ---------- Doc pages (content copied from eon-site) ----------

def main_inner(name):
    s = (SRC / name).read_text(encoding="utf-8")
    m = re.search(r'<article class="doc[^"]*"[^>]*>(.*?)</article>', s, re.S) \
        or re.search(r'<main class="doc">(.*?)</main>', s, re.S)
    return m.group(1)


def doc_page(name, active, title_en, title_zh, kicker_en, kicker_zh):
    inner = main_inner(name)
    body = f"""
    <main class="doc-main">
      <p class="kicker anim" style="--d: 0.05s">{bi(kicker_en, kicker_zh)}</p>
      <article class="doc anim" style="--d: 0.15s">{inner}</article>
    </main>
{doc_footer()}"""
    return head(title_en, title_zh, "doc-page", "corner") + header(active) + body + FOOT_SCRIPT


def contact_page():
    rows = [
        ("x", '<i class="fa-brands fa-x-twitter" aria-hidden="true"></i>', "X", "@thisleon12",
         f'<a class="contact-action" href="https://x.com/thisleon12" target="_blank" rel="noopener">{bi("Follow", "关注")} <i class="fa-solid fa-arrow-up-right-from-square" aria-hidden="true"></i></a>'),
        ("xhs", '<span class="xhs-mark" aria-hidden="true">小红书</span>', bi("Xiaohongshu (RED)", "小红书"),
         f'@ThisLeon <span class="contact-sub">{bi("RED ID", "小红书号")} 95993219565</span>',
         f'<button class="contact-action" type="button" data-copy="95993219565">{bi("Copy ID", "复制号码")} <i class="fa-regular fa-copy" aria-hidden="true"></i></button>'),
        ("mail", '<i class="fa-regular fa-envelope" aria-hidden="true"></i>', bi("Email", "邮箱"), "hi@thisleon.com",
         f'<a class="contact-action" href="mailto:hi@thisleon.com">{bi("Write", "写信")} <i class="fa-solid fa-arrow-right" aria-hidden="true"></i></a>'),
    ]
    items = "\n".join(f"""        <li class="contact-row">
          <span class="contact-icon contact-{key}">{icon}</span>
          <span class="contact-text">
            <span class="contact-label">{label}</span>
            <span class="contact-handle">{handle}</span>
          </span>
          {action}
        </li>""" for key, icon, label, handle, action in rows)
    body = f"""
    <main class="doc-main">
      <p class="kicker anim" style="--d: 0.05s">{bi("Say hi", "打个招呼")}</p>
      <article class="doc anim" style="--d: 0.15s">
        <h1>{bi("Contact", "联系我")}</h1>
        <p class="muted">{bi("Feedback, bug reports, feature ideas — all welcome. EON is made by one person, and every message gets read.",
                           "反馈、Bug、功能想法都欢迎。EON 由一个人独立开发，每条消息都会看。")}</p>
        <ul class="contact-list">
{items}
        </ul>
      </article>
    </main>
{doc_footer()}"""
    return head("EON — Contact", "EON —— 联系我", "doc-page", "corner") + header("contact") + body + FOOT_SCRIPT


def calculator_page():
    title_en = "One-Time Purchase Cost Calculator | EON"
    title_zh = "买断成本计算器 | EON"
    description = "Calculate the daily, monthly, and yearly cost of a one-time purchase from its price and purchase date. Free in your browser."
    url = SITE_URL + "purchase-cost-calculator.html"
    page_metadata = f'''
  <link rel="canonical" href="{url}" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="{title_en}" />
  <meta property="og:description" content="{description}" />
  <meta property="og:url" content="{url}" />
  <script src="calculator.js" defer></script>'''
    currencies = ("USD", "CNY", "EUR", "JPY", "KRW", "GBP", "HKD", "TWD", "CAD", "AUD", "SGD", "CHF")
    options = "\n".join(f'                  <option value="{code}">{code}</option>' for code in currencies)
    apple = '<i class="fa-brands fa-apple" aria-hidden="true"></i>'
    body = f"""
    <main class="calculator-main">
      <div class="calculator-intro">
        <h1>{bi("One-time purchase cost calculator", "买断成本计算器")}</h1>
        <p>{bi("See what a purchase has cost per day, month, and year since you bought it.",
               "输入买断价格和购买日期，看看用到今天，平均每天、每月、每年花了多少。")}</p>
      </div>

      <div class="calculator-panel">
        <form id="purchase-calculator" class="calculator-form" autocomplete="off" novalidate>
          <div class="calculator-price-row">
            <div class="calculator-field">
              <label for="purchase-price">{bi("Purchase price", "买断价格")}</label>
              <input id="purchase-price" type="number" inputmode="decimal" min="0" step="any" placeholder="120" aria-errormessage="calculator-message" />
            </div>
            <div class="calculator-field">
              <label for="purchase-currency">{bi("Currency", "币种")}</label>
              <select id="purchase-currency">
{options}
              </select>
            </div>
          </div>
          <div class="calculator-field">
            <label for="purchase-date">{bi("Purchase date", "购买日期")}</label>
            <input id="purchase-date" type="date" aria-errormessage="calculator-message" />
          </div>
          <p id="calculator-message" class="calculator-message" role="status" hidden></p>
          <button class="calculator-example" id="calculator-example" type="button">{bi("Try an example", "试一个例子")}</button>
        </form>

        <section class="calculator-results" aria-labelledby="calculator-results-title">
          <div class="calculator-results-header">
            <h2 id="calculator-results-title">{bi("Average cost", "折算成本")}</h2>
            <p id="calculator-days" hidden></p>
          </div>
          <dl class="calculator-costs" aria-live="polite" aria-atomic="true">
            <div class="calculator-daily">
              <dt>{bi("Per day", "日均")}</dt>
              <dd id="cost-per-day">—</dd>
            </div>
            <div>
              <dt>{bi("Per month", "月均")}</dt>
              <dd id="cost-per-month">—</dd>
            </div>
            <div>
              <dt>{bi("Per year", "年均")}</dt>
              <dd id="cost-per-year">—</dd>
            </div>
          </dl>
          {app_link("cta calculator-download", apple + " " + bi("Download EON on the App Store", "在 App Store 下载 EON"))}
        </section>
      </div>
      <noscript><p class="calculator-note">{bi("Enable JavaScript to use the calculator.", "请启用 JavaScript 以使用计算器。")}</p></noscript>

      <section class="calculator-note" aria-labelledby="calculator-note-title">
        <h2 id="calculator-note-title">{bi("How it’s calculated", "计算方法")}</h2>
        <p>{bi("The purchase day counts as day one. The price is divided by the days you’ve owned it, using 30.4375 days per month and 365.25 days per year. A purchase held for less than a month or year uses one month or year for that average.",
               "购买当天算第 1 天。价格按持有天数折算，每月按 30.4375 天、每年按 365.25 天。不满一个月或一年时，月均和年均分别按一个月和一年计算。")}</p>
        <p>{bi("The calculation runs in your browser and uses your selected currency.", "计算在浏览器本地完成，结果以你选择的币种显示。")}</p>
      </section>
    </main>
{doc_footer()}"""
    return (head(title_en, title_zh, "doc-page calculator-page", "corner", description, page_metadata)
            + header("calculator") + body + FOOT_SCRIPT)


(OUT / "contact.html").write_text(contact_page(), encoding="utf-8")
(OUT / "index.html").write_text(home(), encoding="utf-8")
(OUT / "purchase-cost-calculator.html").write_text(calculator_page(), encoding="utf-8")
(OUT / "changelog.html").write_text(
    doc_page("changelog.html", "changelog", "EON — Changelog", "EON —— 更新日志", "Release history", "版本记录"),
    encoding="utf-8")
(OUT / "privacy.html").write_text(
    doc_page("privacy.html", "privacy", "EON — Privacy Policy", "EON —— 隐私政策", "Private by design", "隐私优先"),
    encoding="utf-8")
(OUT / "terms.html").write_text(
    doc_page("terms.html", None, "EON — Terms of Use", "EON —— 使用条款", "The small print", "使用条款"),
    encoding="utf-8")
print("ok")
