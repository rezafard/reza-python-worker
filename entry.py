import asyncio, json, time
import xml.etree.ElementTree as ET
from html import escape
from workers import Response, WorkerEntrypoint, fetch

COINS = {"bitcoin": "بیت‌کوین", "ethereum": "اتریوم", "tether": "تتر", "binancecoin": "بی‌ان‌بی",
         "solana": "سولانا", "ripple": "ریپل", "dogecoin": "دوج‌کوین", "toncoin": "تون‌کوین"}
CG = ("https://api.coingecko.com/api/v3/simple/price?vs_currencies=usd&include_24hr_change=true&ids="
      + ",".join([*COINS, "pax-gold"]))
NEWS = "https://cointelegraph.com/rss"
CACHE = {}

async def get(url, ttl):
    """دریافت با کش؛ اگر منبع قطع شد آخرین دادهٔ سالم برمی‌گردد."""
    old = CACHE.get(url)
    if old and time.time() - old[0] < ttl:
        return old[1]
    try:
        r = await fetch(url, headers={"User-Agent": "Mozilla/5.0 price-site"})
        if r.status != 200:
            raise ValueError(r.status)
        text = await r.text()
        CACHE[url] = (time.time(), text)
        return text
    except Exception as e:
        print("fetch failed:", url, e)
        return old[1] if old else None

def parse(text, default):
    try:
        return json.loads(text)
    except Exception:
        return default

def money(v):
    if v is None:
        return "—"
    return f"${v:,.2f}" if v >= 1 else f"${v:,.4f}"

def badge(c):
    if c is None:
        return ""
    return f'<span class="chg {"up" if c >= 0 else "down"}">{c:+.2f}%</span>'

def mood(name, c):
    if c is None:
        return f"دادهٔ کافی برای تحلیل {name} در دسترس نیست."
    if c >= 3: s = "رشد پرقدرتی داشته؛ نوسان بالاست و خرید هیجانی ریسک دارد."
    elif c >= 0.5: s = "روند ملایم صعودی دارد."
    elif c > -0.5: s = "تقریباً بدون تغییر و در محدودهٔ خنثی است."
    elif c > -3: s = "کمی تحت فشار فروش است."
    else: s = "ریزش محسوسی داشته؛ احتیاط لازم است."
    return f"{name} در ۲۴ ساعت گذشته {s}"

def news_items(xml):
    try:
        out = []
        for i in ET.fromstring(xml).findall("./channel/item")[:8]:
            link = i.findtext("link", "")
            if link.startswith("https://"):
                out.append(f'<li><a href="{escape(link)}" target="_blank" rel="noopener" dir="ltr">'
                           f'{escape(i.findtext("title", ""))}</a></li>')
        return "".join(out)
    except Exception:
        return ""

CSS = """
:root{--bg:#eef1f6;--card:#fff;--ink:#14213d;--mute:#667391;--line:#dde2ec;--up:#08875d;--down:#c73552}
@media(prefers-color-scheme:dark){:root{--bg:#0d1530;--card:#162142;--ink:#eef1fa;--mute:#9aa6c6;--line:#27345c;--up:#45d6a0;--down:#ff7d93;color-scheme:dark}}
*{box-sizing:border-box;margin:0}
body{font-family:Vazirmatn,Tahoma,sans-serif;background:var(--bg);color:var(--ink);line-height:1.8}
main{max-width:960px;margin:auto;padding:28px 16px}
h1{font-size:clamp(1.5rem,5vw,2.3rem);font-weight:900}
h2{font-size:1.15rem;margin:32px 0 12px}
p,small{color:var(--mute)}
.metals{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin-top:20px}
.bar{padding:22px;border-radius:8px 28px;color:#1b1a17;box-shadow:inset 0 1px 0 #fff9,0 10px 24px #0003}
.gold{background:linear-gradient(115deg,#b98a2e,#f7e2a0 45%,#c99a3b)}
.silver{background:linear-gradient(115deg,#99a2b1,#f4f6fa 45%,#adb6c4)}
.bar b{display:block;font-size:2.2rem;direction:ltr;text-align:right}
ul{list-style:none;padding:4px 18px;background:var(--card);border-radius:16px}
li{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 0;border-bottom:1px solid var(--line)}
li:last-child{border:0}
.val{direction:ltr;display:flex;gap:12px;font-variant-numeric:tabular-nums}
.chg{min-width:68px;text-align:right}.up{color:var(--up)}.down{color:var(--down)}
a{color:inherit;text-decoration:none;width:100%;text-align:left}a:hover{text-decoration:underline}
footer{margin-top:28px;font-size:.85rem;color:var(--mute)}
"""

async def page():
    cg, gold, silver, rss = await asyncio.gather(
        get(CG, 90), get("https://api.gold-api.com/price/XAU", 90),
        get("https://api.gold-api.com/price/XAG", 90), get(NEWS, 600))
    coins = parse(cg, {})
    g = parse(gold, {}).get("price")
    s = parse(silver, {}).get("price")
    rows = "".join(
        f'<li><span>{n}</span><span class="val">{money(coins.get(k, {}).get("usd"))}'
        f'{badge(coins.get(k, {}).get("usd_24h_change"))}</span></li>' for k, n in COINS.items())
    change = lambda k: coins.get(k, {}).get("usd_24h_change")
    analysis = "".join(f"<li>{mood(n, change(k))}</li>" for n, k in
                       (("بیت‌کوین", "bitcoin"), ("اتریوم", "ethereum"), ("طلا (بر پایهٔ توکن PAXG)", "pax-gold")))
    news = news_items(rss) or "<li>خبرها فعلاً در دسترس نیستند.</li>"
    return f"""<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="refresh" content="120">
<title>نبض بازار | طلا، نقره و ارز دیجیتال</title>
<link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;700;900&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body><main>
<h1>نبض بازار</h1><p>طلا، نقره و ارز دیجیتال؛ قیمت‌ها به دلار و با تازه‌سازی خودکار</p>
<section class="metals">
<div class="bar gold">طلا، هر اونس<b>{money(g)}</b></div>
<div class="bar silver">نقره، هر اونس<b>{money(s)}</b></div></section>
<h2>ارزهای دیجیتال</h2><ul>{rows}</ul>
<h2>تحلیل خودکار</h2><ul>{analysis}</ul>
<h2>تازه‌ترین اخبار</h2><ul>{news}</ul>
<footer>تحلیل‌ها فقط از تغییر ۲۴ ساعته ساخته می‌شوند و توصیهٔ سرمایه‌گذاری نیستند.
منابع: CoinGecko، gold-api.com، Cointelegraph</footer>
</main></body></html>"""

class Default(WorkerEntrypoint):
    async def fetch(self, request):
        return Response(await page(), headers={"content-type": "text/html; charset=utf-8",
                                               "cache-control": "public, max-age=60"})
