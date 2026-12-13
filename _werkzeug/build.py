#!/usr/bin/env python3
"""Baut die statische Website "Marketing Facts Kompakt" aus data.json (aus dem RSS-Feed)."""
import json, re, html, os
from email.utils import parsedate_to_datetime

BASE = "https://marketing-facts.de"
SPOTIFY = "https://open.spotify.com/show/033JO00A6BiFuyAd5QFUDY"
RSS = "https://anchor.fm/s/1148b8840/podcast/rss"
import sys, urllib.request, xml.etree.ElementTree as ET
# Aufruf: python3 build.py [ausgabeordner]   – liest den RSS-Feed selbst
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")

MONATE = ["Jan.", "Feb.", "März", "Apr.", "Mai", "Juni", "Juli", "Aug.", "Sep.", "Okt.", "Nov.", "Dez."]
TAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]

def lade_feed():
    req = urllib.request.Request("https://anchor.fm/s/1148b8840/podcast/rss", headers={"User-Agent": "mfk-site-builder"})
    root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
    ns = {"itunes": "http://www.itunes.com/dtds/podcast-1.0.dtd"}
    ch = root.find("channel")
    out = []
    for it in ch.findall("item"):
        num = it.find("itunes:episode", ns)
        if num is None:
            continue
        out.append(dict(n=int(num.text), title=it.find("title").text, date=it.find("pubDate").text,
                        dur=it.find("itunes:duration", ns).text, mp3=it.find("enclosure").get("url"),
                        img=it.find("itunes:image", ns).get("href"), desc=it.find("description").text))
    return dict(show_img=ch.find("itunes:image", ns).get("href"), eps=out)

d = lade_feed()
eps = sorted(d["eps"], key=lambda e: e["n"], reverse=True)

esc = lambda s: html.escape(s, quote=True)


def datum(s):
    dt = parsedate_to_datetime(s)
    return f"{TAGE[dt.weekday()]}, {dt.day}. {MONATE[dt.month-1]} {dt.year}", dt.date().isoformat()


def minuten(dur):
    h, m, s = [int(x) for x in dur.split(":")]
    return round(h * 60 + m + s / 60)


def titel(t):
    t = re.sub(r"^Folge \d+:\s*", "", t)
    if " – " in t:
        a, b = t.split(" – ", 1)
        return a.strip(), b.strip()
    return t.strip(), ""


def absaetze(desc):
    """Zerlegt die Beschreibung in Fließtext-Absätze und Quellenliste; Boilerplate fällt weg."""
    paras = re.findall(r"<p>(.*?)</p>", desc, flags=re.S)
    text, quellen = [], []
    for p in paras:
        plain = re.sub(r"<[^>]+>", "", p)
        if p.startswith("<b>Quellen</b>"):
            body = p.split("<br />", 1)[1] if "<br />" in p else ""
            quellen = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in body.split("<br />") if x.strip()]
            continue
        if plain.startswith("Marketing Facts Kompakt –") or "Weitere Podcasts" in plain \
                or plain.startswith("Biohacking Kompakt") or plain.startswith("Topf "):
            continue
        text.append(html.unescape(plain).strip())
    return text, quellen


for e in eps:
    e["kopf"], e["unter"] = titel(e["title"])
    e["datum"], e["iso"] = datum(e["date"])
    e["min"] = minuten(e["dur"])
    e["text"], e["quellen"] = absaetze(e["desc"])
    e["slug"] = f"{e['n']:02d}"

CSS = """
:root{color-scheme:dark;--bg:#071012;--bg2:#0c1a1c;--card:#0f2124;--card2:#13292c;--line:#1d3538;--ink:#eef5f2;--mute:#9fb6b0;--lime:#b8f040;--teal:#2fd3b2;--grad:linear-gradient(90deg,#b8f040,#2fd3b2);--glow1:rgba(184,240,64,.13);--glow2:rgba(47,211,178,.12);--shadow:0 18px 50px rgba(0,0,0,.35)}
:root[data-theme="light"]{color-scheme:light;--bg:#f6faf8;--bg2:#eaf3ef;--card:#fff;--card2:#f1f7f4;--line:#d5e4de;--ink:#0b1a1c;--mute:#4d6661;--lime:#4e8f00;--teal:#0f8f78;--grad:linear-gradient(90deg,#4e8f00,#0f8f78);--glow1:rgba(78,143,0,.10);--glow2:rgba(15,143,120,.10);--shadow:0 14px 40px rgba(11,26,28,.10)}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}img{height:auto;max-width:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
body::before{content:"";position:fixed;inset:0 0 auto 0;height:620px;z-index:-1;pointer-events:none;background:radial-gradient(600px 320px at 12% -40px,var(--glow1),transparent 70%),radial-gradient(640px 360px at 88% 0,var(--glow2),transparent 70%)}
a{color:var(--teal)}a:hover{color:var(--lime)}
:focus-visible{outline:2px solid var(--teal);outline-offset:3px;border-radius:6px}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px}
header.top{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 82%,transparent);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
header.top .wrap{display:flex;align-items:center;gap:16px;height:62px}
.brand{white-space:nowrap;display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--ink);font-weight:700;letter-spacing:.01em}
.brand img{width:34px;height:34px;border-radius:8px}
.brand b{background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}
nav.links{margin-left:auto;display:flex;gap:4px;font-size:15px}
nav.links a{color:var(--mute);text-decoration:none;padding:6px 12px;border-radius:999px}
nav.links a:hover{color:var(--ink);background:var(--card)}
nav.links a[aria-current]{color:var(--ink);background:var(--card);box-shadow:inset 0 0 0 1px var(--line)}
.theme{display:inline-flex;align-items:center;justify-content:center;flex:none;background:none;border:1px solid var(--line);color:var(--mute);border-radius:999px;width:36px;height:36px;cursor:pointer}
.theme:hover{color:var(--ink);border-color:var(--teal)}
.kicker{font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:var(--lime);font-weight:700;margin:0 0 8px}
.kicker a{color:inherit;text-decoration:none}
h1{font-size:46px;line-height:1.06;margin:0 0 14px;letter-spacing:-.02em}
h1 .g,.g{background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}
.lead{color:var(--mute);font-size:18.5px;margin:0 0 22px;max-width:58ch}
h2{font-size:30px;margin:56px 0 18px;letter-spacing:-.015em;line-height:1.15}
.sec-head{display:flex;align-items:flex-end;justify-content:space-between;gap:16px;margin:64px 0 20px}
.sec-head h2{margin:0}.sec-head .kicker{margin-bottom:6px}.sec-head a{font-size:15px;font-weight:600;text-decoration:none;white-space:nowrap}
.btns{display:flex;flex-wrap:wrap;gap:10px}
.btn{display:inline-flex;align-items:center;gap:8px;padding:10px 18px;border:1px solid var(--line);border-radius:999px;text-decoration:none;color:var(--ink);font-size:15px;font-weight:650;background:var(--card);cursor:pointer;font-family:inherit;transition:border-color .15s,transform .15s}
.btn:hover{border-color:var(--teal);color:var(--ink);transform:translateY(-1px)}
.btn.primary{background:var(--grad);color:#071012;border:0;box-shadow:0 8px 26px var(--glow1)}
.btn.primary:hover{color:#071012}
/* Startseite */
.hero{display:grid;grid-template-columns:300px 1fr;gap:48px;align-items:center;padding:60px 0 24px}
.hero .cover{position:relative}
.hero .cover img{width:100%;display:block;border-radius:20px;box-shadow:var(--shadow);position:relative}
.hero .cover::before{content:"";position:absolute;inset:-24px;border-radius:40px;background:radial-gradient(closest-side,var(--glow1),transparent);filter:blur(10px)}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:34px 0 0;padding:0;list-style:none}
.stats li{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px}
.stats a{text-decoration:none;color:inherit;display:block}
.stats b{display:block;font-size:30px;line-height:1.1;font-weight:800;background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent;letter-spacing:-.02em}
.stats span{font-size:14px;color:var(--mute)}
.stats li:hover{border-color:var(--teal)}
.feature{display:grid;grid-template-columns:220px 1fr;gap:28px;align-items:center;background:linear-gradient(135deg,var(--card),var(--card2));border:1px solid var(--line);border-radius:22px;padding:24px;box-shadow:var(--shadow)}
.feature img{width:100%;display:block;border-radius:14px}
.feature h3{font-size:26px;line-height:1.2;margin:0 0 6px;letter-spacing:-.01em}
.feature h3 a{color:var(--ink);text-decoration:none}.feature h3 a:hover{color:var(--teal)}
.feature h3 small{display:block;font-size:17px;font-weight:500;color:var(--mute);margin-top:4px}
.feature p.t{color:var(--ink);opacity:.9;margin:8px 0 16px;font-size:16px}
.badge{display:inline-block;color:#071012;background:var(--lime);border-radius:6px;padding:1px 8px;font-weight:800;font-size:12px;letter-spacing:.04em;margin-right:8px;vertical-align:1px}
.meta{font-size:14px;color:var(--mute);margin:0 0 4px}
.meta .new{color:#071012;background:var(--lime);border-radius:4px;padding:1px 6px;font-weight:700;margin-left:6px;font-size:12px}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.card{position:relative;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:22px;transition:border-color .15s,transform .15s}
.card:hover{border-color:var(--teal);transform:translateY(-2px)}
.card .ic{width:40px;height:40px;border-radius:12px;display:flex;align-items:center;justify-content:center;background:var(--bg2);color:var(--lime);margin-bottom:12px}
.card h3{margin:0 0 6px;font-size:19px}.card h3 a{color:var(--ink);text-decoration:none}
.card h3 a::after{content:"";position:absolute;inset:0;border-radius:18px}
.card p{margin:0;color:var(--mute);font-size:15px}
.card .go{display:inline-block;margin-top:12px;font-size:14px;font-weight:650;color:var(--teal)}
.eps{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}
.ep{display:grid;grid-template-columns:92px 1fr;gap:16px;align-items:start;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:16px;transition:border-color .15s}
.ep:hover{border-color:var(--teal)}
.tile{width:92px;height:92px;border-radius:14px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-decoration:none;background:radial-gradient(circle at 25% 30%,#2a5a1c 0,transparent 55%),radial-gradient(circle at 80% 20%,#0f4a46 0,transparent 50%),#081214;box-shadow:inset 0 0 0 1px rgba(255,255,255,.06)}
.tile span{font-size:9px;letter-spacing:.2em;color:#b8f040;font-weight:700}
.tile b{font-size:36px;line-height:1;background:linear-gradient(90deg,#b8f040,#2fd3b2);-webkit-background-clip:text;background-clip:text;color:transparent;font-weight:800}
.ep h3{margin:2px 0 4px;font-size:18px;line-height:1.28}
.ep h3 a{color:var(--ink);text-decoration:none}.ep h3 a:hover{color:var(--teal)}
.ep h3 small{display:block;font-weight:500;color:var(--mute);font-size:15px;margin-top:2px}
.ep p.t{margin:0 0 10px;color:var(--mute);font-size:14.5px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.ep .row{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.play{display:inline-flex;align-items:center;gap:8px;border:1px solid var(--line);background:var(--bg2);color:var(--ink);border-radius:999px;padding:6px 14px 6px 8px;font:inherit;font-size:14px;font-weight:650;cursor:pointer}
.play:hover{border-color:var(--teal)}
.play i{width:24px;height:24px;border-radius:50%;background:var(--grad);display:inline-flex;align-items:center;justify-content:center;font-style:normal;color:#071012;font-size:10px}
.play.on i::before{content:"❚❚";font-size:8px;letter-spacing:-1px}.play:not(.on) i::before{content:"▶";margin-left:2px}
.more{font-size:14px;font-weight:650;text-decoration:none}
.ep-more{margin-top:14px;text-align:center}
.family{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.family .pill a{margin-right:14px;font-size:15px;font-weight:650}
.pill{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px}
.pill h3{margin:0 0 6px;font-size:18px}.pill p{margin:0;color:var(--mute);font-size:15px}
.pillars{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.pillars .pill b{display:block;font-size:13px;letter-spacing:.14em;color:var(--lime);margin-bottom:6px}
.ai{display:grid;grid-template-columns:1.1fr 1fr;gap:28px;align-items:center;background:linear-gradient(135deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:22px;padding:28px}
.ai h2{margin:0 0 10px;font-size:26px}.ai p{color:var(--mute);margin:0 0 12px}
.ai ul{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.ai li{background:var(--bg2);border:1px solid var(--line);border-radius:14px;padding:12px 14px;font-size:15px}
.ai li b{display:block;color:var(--ink)}.ai li span{color:var(--mute);font-size:14px}
.ai code{font-size:13.5px;background:var(--bg2);border:1px solid var(--line);border-radius:8px;padding:2px 8px;overflow-wrap:anywhere}
/* Mini-Player */
#mp{position:fixed;left:50%;bottom:14px;transform:translate(-50%,140%);width:min(720px,calc(100% - 24px));z-index:30;background:color-mix(in srgb,var(--card) 92%,transparent);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border:1px solid var(--line);border-radius:18px;box-shadow:var(--shadow);padding:10px 14px;display:grid;grid-template-columns:1fr auto;gap:4px 12px;align-items:center;transition:transform .25s,visibility .25s;visibility:hidden}
#mp.on{transform:translate(-50%,0);visibility:visible}
body.mp-on{padding-bottom:110px}
#mp .tt{font-size:14px;font-weight:650;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#mp .tt a{color:var(--ink);text-decoration:none}
#mp audio{grid-column:1/-1;width:100%;height:36px;margin:0}
#mp button{background:none;border:0;color:var(--mute);cursor:pointer;font-size:18px;line-height:1;padding:2px 4px}
/* Folgenseite */
.article{max-width:760px}
.ep-head{display:grid;grid-template-columns:220px 1fr;gap:32px;align-items:center;padding:44px 0 20px}
.ep-head img{width:100%;display:block;border-radius:16px;box-shadow:var(--shadow)}
.ep-head h1{font-size:38px}
.ep-head h1 small{display:block;font-size:20px;font-weight:500;color:var(--mute);margin-top:8px;line-height:1.35;letter-spacing:0}
.player{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:14px 16px;margin:6px 0 30px;display:flex;flex-wrap:wrap;align-items:center;gap:12px}
.player audio{flex:1 1 320px;height:40px;margin:0}
.article p{margin:0 0 16px}
.article .intro p:first-child{font-size:19px;line-height:1.55}
.article h2{font-size:22px;margin:34px 0 10px}
.quellen{padding-left:20px;color:var(--mute);font-size:15px}.quellen li{margin-bottom:6px}
.pager{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:36px 0 0}
.pager a,.pager span{display:block;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 16px;text-decoration:none;color:var(--ink);font-size:15px;font-weight:600}
.pager a small{display:block;color:var(--mute);font-weight:500;font-size:13px;margin-bottom:2px}
.pager a:hover{border-color:var(--teal)}.pager span{visibility:hidden}.pager a.nx{text-align:right}
.prose{max-width:760px;padding:44px 0}.prose h1{font-size:38px}.prose h2{font-size:22px;margin:30px 0 8px}
audio{width:100%;max-width:520px;height:40px}
/* Fuß */
footer{margin-top:80px;border-top:1px solid var(--line);padding:36px 0 44px;color:var(--mute);font-size:14px;background:linear-gradient(var(--bg),var(--bg2))}
footer .cols{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:28px}
footer h4{margin:0 0 10px;color:var(--ink);font-size:14px;letter-spacing:.06em;text-transform:uppercase}
footer a{color:var(--mute);text-decoration:none}footer a:hover{color:var(--teal)}
footer ul{list-style:none;margin:0;padding:0;display:grid;gap:6px}
footer .copy{margin-top:26px;padding-top:18px;border-top:1px solid var(--line);font-size:13px}
@media (max-width:900px){.cards,.family,.pillars{grid-template-columns:1fr 1fr}.eps{grid-template-columns:1fr}.ai{grid-template-columns:1fr}}
@media (max-width:720px){h1{font-size:34px}h2{font-size:25px}.hero{grid-template-columns:120px 1fr;gap:18px;padding:28px 0 8px;align-items:start}
.hero .txt{display:contents}.hero .kicker{grid-column:2;align-self:center;margin:0}.hero h1,.hero .lead,.hero .btns{grid-column:1/-1}.hero h1{margin-top:6px}
.stats{grid-template-columns:1fr 1fr}.stats b{font-size:26px}
.feature{grid-template-columns:1fr;padding:16px}.feature img{max-width:180px}.feature h3{font-size:22px}
.cards,.family,.pillars{grid-template-columns:1fr}.sec-head{margin-top:48px}
.ep{grid-template-columns:64px 1fr;gap:12px;padding:14px}.tile{width:64px;height:64px;border-radius:12px}.tile b{font-size:26px}.tile span{font-size:7px}
.ep-head{grid-template-columns:110px 1fr;gap:16px;padding:26px 0 14px}.ep-head h1{font-size:26px}.ep-head h1 small{font-size:16px}
.pager{grid-template-columns:1fr}.pager span{display:none}.pager a.nx{text-align:left}
footer .cols{grid-template-columns:1fr 1fr}footer .cols>div:first-child{grid-column:1/-1}
nav.links{gap:0}nav.links a{padding:6px 9px}.brand img{width:30px;height:30px}nav.links .hide-s{display:none}}
@media (max-width:460px){.brand span{display:none}}
@media (prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
"""

THEME_JS = """<script>try{var t=localStorage.getItem('mfk-theme');if(t)document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>"""

# nur ein Player gleichzeitig
PLAYER_JS = '<script src="{pre}site.js" defer></script>'

MAIL_JS = """<span class="mail"><noscript>phoeser [at] web.de</noscript></span><script>document.querySelectorAll('.mail').forEach(function(s){var a='phoeser',b='web.de',l=document.createElement('a');l.href='mailto:'+a+'@'+b;l.textContent=a+'@'+b;s.appendChild(l)})</script>"""


def page(title, desc, body, path="", og_img=None, cur="", depth=0):
    og_img = og_img or d["show_img"]
    pre = "../" * depth
    canon = BASE + "/" + path
    nav = lambda href, label, key, cls="": f'<a href="{pre}{href}"{" aria-current=page" if cur==key else ""}{f" class={cls}" if cls else ""}>{label}</a>'
    return f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon}"><meta name="theme-color" content="#071012">
<meta property="og:type" content="website"><meta property="og:site_name" content="Marketing Facts Kompakt">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{og_img}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 32 32%22%3E%3Crect width=%2232%22 height=%2232%22 rx=%227%22 fill=%22%23081214%22/%3E%3Cpath d=%22M7 23l6-6 5 3 7-9%22 fill=%22none%22 stroke=%22%23b8f040%22 stroke-width=%222.6%22 stroke-linecap=%22round%22 stroke-linejoin=%22round%22/%3E%3Ccircle cx=%2225%22 cy=%2211%22 r=%222.6%22 fill=%22%232fd3b2%22/%3E%3C/svg%3E"><link rel="alternate" type="application/rss+xml" title="Marketing Facts Kompakt" href="{RSS}">
<link rel="stylesheet" href="{pre}style.css">{THEME_JS}</head><body>
<header class="top"><div class="wrap"><a class="brand" href="{pre}./"><img src="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 32 32%22%3E%3Crect width=%2232%22 height=%2232%22 rx=%227%22 fill=%22%23081214%22/%3E%3Cpath d=%22M7 23l6-6 5 3 7-9%22 fill=%22none%22 stroke=%22%23b8f040%22 stroke-width=%222.6%22 stroke-linecap=%22round%22 stroke-linejoin=%22round%22/%3E%3Ccircle cx=%2225%22 cy=%2211%22 r=%222.6%22 fill=%22%232fd3b2%22/%3E%3C/svg%3E" alt=""><span>Marketing Facts <b>Kompakt</b></span></a>
<nav class="links">{nav("./", "Folgen", "home")}{nav("studien/", "Studien", "studien")}{nav("glossar/", "Glossar", "glossar")}{nav("ueber/", "Über", "ueber", "hide-s")}{nav("./#weitere-podcasts", "Weitere Podcasts", "x", "hide-s")}</nav>
<button class="theme" onclick="mfkTheme()" aria-label="Hell/Dunkel umschalten" title="Hell/Dunkel"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 1.5a6.5 6.5 0 0 1 0 13z" fill="currentColor"/></svg></button></div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap"><div class="cols">
<div><a class="brand" href="{pre}./" style="margin-bottom:10px"><span>Marketing Facts <b>Kompakt</b></span></a><p style="margin:8px 0 0;max-width:38ch">Der Podcast, der Marketing-Weisheiten gegen die Studienlage prüft. Mit Studiendatenbank, Glossar und Belegen zu jeder Folge.</p></div>
<div><h4>Entdecken</h4><ul><li><a href="{pre}./#folgen">Alle Folgen</a></li><li><a href="{pre}studien/">Studiendatenbank</a></li><li><a href="{pre}studien/methodik/">MFK-Score</a></li><li><a href="{pre}glossar/">Glossar</a></li><li><a href="{pre}ueber/">Über den Podcast</a></li></ul></div>
<div><h4>Hören &amp; Rechtliches</h4><ul><li><a href="{SPOTIFY}" rel="noopener">Spotify</a></li><li><a href="{RSS}">RSS-Feed</a></li><li><a href="{pre}impressum/">Impressum</a></li><li><a href="{pre}datenschutz/">Datenschutz</a></li><li><a href="{pre}nutzungsbedingungen/">Nutzungsbedingungen</a></li></ul></div>
</div><div class="copy">© 2026 Paul Höser · Marketing Facts Kompakt · Studiendatenbank und Glossar unter CC BY 4.0</div></div></footer>
<div id="mp" aria-live="polite"><div class="tt"></div><button type="button" aria-label="Player schließen" onclick="mfkStop()">×</button><audio controls preload="none"></audio></div>
{PLAYER_JS.format(pre=pre)}</body></html>"""


def plattformen():
    return f"""<div class="btns"><a class="btn primary" href="{SPOTIFY}" rel="noopener">▶ Auf Spotify hören</a><a class="btn" href="{RSS}">RSS-Feed</a></div>"""


FAMILIE = """<section id="weitere-podcasts"><div class="sec-head"><div><p class="kicker">Auch von Paul Höser</p><h2>Weitere Podcasts</h2></div></div>
<div class="family">
<div class="pill"><h3>KI News Kompakt</h3><p>Was in der KI-Welt wirklich passiert, montags bis freitags eingeordnet.</p><p style="margin-top:10px"><a href="https://open.spotify.com/show/2aoSg3uVbgoZe22oOwdLqp" rel="noopener">Spotify</a><a href="https://ki-news-kompakt.de" rel="noopener">Website</a></p></div>
<div class="pill"><h3>Biohacking Kompakt</h3><p>Longevity und Biohacking, evidenzbasiert in zehn Minuten.</p><p style="margin-top:10px"><a href="https://open.spotify.com/show/033JO82L47Sg4YSmPYas0z" rel="noopener">Spotify</a><a href="https://biohackingkompakt.de" rel="noopener">Website</a></p></div>
<div class="pill"><h3>Topf &amp; Tempo</h3><p>Schnelle Alltagsküche mit Mira und Jonas.</p><p style="margin-top:10px"><a href="https://open.spotify.com/show/4b9mKGp43hKHWoVJnmaYRd" rel="noopener">Spotify</a><a href="https://phoeser.github.io/topf-und-tempo" rel="noopener">Website</a></p></div>
</div></section>"""


def write(rel, content):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(content)


# ---------- Startseite
_hier0 = os.path.dirname(os.path.abspath(__file__))
def _zaehle(name, fn):
    try:
        return fn(json.load(open(os.path.join(_hier0, name), encoding="utf-8")))
    except Exception:
        return None
_veroeff_n = {e["n"] for e in eps}
N_STUDIEN = _zaehle("studien.json", len)
N_BEGRIFFE = _zaehle("glossar.json", len)
N_BELEGE = _zaehle("belege.json", lambda b: sum(len(v.get("belege") or []) for k, v in b.items() if int(k) in _veroeff_n))

ICON = {
    "studien": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19V5"/><path d="M4 19h16"/><path d="M8 15l3-4 3 2 5-6"/></svg>',
    "glossar": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 21V5"/><path d="M9 8h6"/></svg>',
    "belege": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 12l2 2 4-4"/><path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/></svg>',
}

def _ep_karte(e):
    unter = f"<small>{esc(e['unter'])}</small>" if e["unter"] else ""
    teaser = e["text"][0] if e["text"] else ""
    return f"""<article class="ep"><a class="tile" href="folge/{e['slug']}/" aria-label="Folge {e['n']}"><span>FOLGE</span><b>{e['n']}</b></a><div>
<p class="meta">{e['datum']} · {e['min']} Min.</p>
<h3><a href="folge/{e['slug']}/">{esc(e['kopf'])}{unter}</a></h3>
<p class="t">{esc(teaser)}</p>
<div class="row"><button class="play" type="button" data-src="{esc(e['mp3'])}" data-title="Folge {e['n']}: {esc(e['kopf'])}" data-href="folge/{e['slug']}/"><i></i>Anhören</button><a class="more" href="folge/{e['slug']}/">Shownotes &amp; Belege →</a></div></div></article>"""

neu = eps[0]
neu_unter = f"<small>{esc(neu['unter'])}</small>" if neu["unter"] else ""
neu_text = esc(neu["text"][0]) if neu["text"] else ""
stats = [(len(eps), "Folgen", "#folgen")]
if N_STUDIEN: stats.append((N_STUDIEN, "geprüfte Studien", "studien/"))
if N_BELEGE: stats.append((N_BELEGE, "Belege zu den Folgen", f"folge/{neu['slug']}/#belege"))
if N_BEGRIFFE: stats.append((N_BEGRIFFE, "Begriffe im Glossar", "glossar/"))
stats_html = '<ul class="stats">' + "".join(f'<li><a href="{h}"><b>{n}</b><span>{t}</span></a></li>' for n, t, h in stats) + "</ul>"

home = f"""<section class="hero"><div class="cover"><img src="{d['show_img']}" alt="Marketing Facts Kompakt – Podcast-Cover" width="300" height="300"></div>
<div class="txt"><p class="kicker">Podcast · montags und donnerstags</p><h1>Marketing-Weisheiten im <span class="g">Faktencheck</span></h1>
<p class="lead">Paul und Paula nehmen pro Folge eine verbreitete Marketing-Weisheit vor und schauen nach, was die Evidenz hergibt: welche Studie dahintersteckt, wie stark sie ist und wem die Zahl nützt. Ein Thema, ein Kernfakt, eine ehrliche Bilanz – in rund zehn Minuten.</p>
{plattformen()}</div></section>
{stats_html}

<div class="sec-head"><div><p class="kicker">Neueste Folge</p><h2>Gerade erschienen</h2></div></div>
<article class="feature"><a href="folge/{neu['slug']}/"><img src="{neu['img']}" alt="Cover Folge {neu['n']}" width="220" height="220" loading="lazy"></a><div>
<p class="meta"><span class="badge">NEU</span>Folge {neu['n']} · {neu['datum']} · {neu['min']} Min.</p>
<h3><a href="folge/{neu['slug']}/">{esc(neu['kopf'])}{neu_unter}</a></h3>
<p class="t">{neu_text}</p>
<div class="btns"><button class="btn primary play-big" type="button" data-src="{esc(neu['mp3'])}" data-title="Folge {neu['n']}: {esc(neu['kopf'])}" data-href="folge/{neu['slug']}/">▶ Jetzt anhören</button><a class="btn" href="folge/{neu['slug']}/">Shownotes &amp; Belege</a></div></div></article>

<div class="sec-head"><div><p class="kicker">Mehr als ein Podcast</p><h2>Alles zum Nachprüfen</h2></div></div>
<div class="cards">
<div class="card"><div class="ic">{ICON['studien']}</div><h3><a href="studien/">Studiendatenbank</a></h3><p>{N_STUDIEN or 'Hunderte'} Marketing-Studien mit Kernaussage, geprüften Zahlen, Einschränkungen und MFK-Score für die Belastbarkeit.</p><span class="go">Studien durchsuchen →</span></div>
<div class="card"><div class="ic">{ICON['belege']}</div><h3><a href="folge/{neu['slug']}/#belege">Belege zu jeder Aussage</a></h3><p>Jede Zahl aus einer Folge mit Quelle, Link und Evidenzstufe – vom Feldexperiment bis zur Anbieterzahl.</p><span class="go">Beispiel ansehen →</span></div>
<div class="card"><div class="ic">{ICON['glossar']}</div><h3><a href="glossar/">Marketing-Glossar</a></h3><p>{N_BEGRIFFE or 'Viele'} Fachbegriffe von Attribution bis Share of Search, kurz erklärt und mit Studien verknüpft.</p><span class="go">Zum Glossar →</span></div>
</div>

<div class="sec-head" id="folgen"><div><p class="kicker">Archiv</p><h2>Alle Folgen</h2></div><a href="{RSS}">RSS-Feed →</a></div>
<div class="eps">{''.join(_ep_karte(e) for e in eps[1:])}</div>

<div class="sec-head"><div><p class="kicker">So arbeiten wir</p><h2>Worum es geht</h2></div></div>
<div class="pillars">
<div class="pill"><b>01 · DIE ZAHL</b><h3>Eine Weisheit</h3><p>Jede Folge startet mit einer Marketing-Weisheit, die auf Konferenzfolien steht – 95:5, 60/40, Double Jeopardy, Share of Search.</p></div>
<div class="pill"><b>02 · DIE QUELLE</b><h3>Die Studie dahinter</h3><p>Woher stammt sie, wer hat sie bezahlt, wie belastbar ist das Studiendesign? Herstellerzahlen nennen wir als solche.</p></div>
<div class="pill"><b>03 · DIE BILANZ</b><h3>Was übrig bleibt</h3><p>Was bleibt übrig, was kannst du am Montag damit tun – und wo hören die Daten auf. Jede Aussage hat einen Beleg.</p></div>
</div>

<section class="ai" style="margin-top:64px"><div><p class="kicker">Für KI-Assistenten</p><h2>Auch in ChatGPT, Claude und Gemini</h2>
<p>Studiendatenbank, Belege und Glossar lassen sich direkt aus dem KI-Assistenten abfragen – rein lesend, ohne Anmeldung, mit Score und Quelle in jeder Antwort.</p>
<p>Endpunkt: <code>https://mcp.marketing-facts.de/mcp</code></p></div>
<ul><li><b>ChatGPT</b><span>App „Marketing Facts Kompakt“ im App-Verzeichnis</span></li>
<li><b>Claude</b><span>Als eigener Konnektor mit der Adresse oben oder als <a href="https://github.com/phoeser/marketing-facts-kompakt-plugin" rel="noopener">Plugin</a></span></li>
<li><b>Gemini CLI</b><span>Als <a href="https://github.com/phoeser/marketing-facts-kompakt-plugin" rel="noopener">Erweiterung</a></span></li></ul></section>
{FAMILIE}"""
write("index.html", page("Marketing Facts Kompakt – der Podcast mit Paul & Paula",
                         "Relevante Marketing-Themen in zehn Minuten kompakt erklärt: Paul und Paula prüfen Marketing-Weisheiten gegen die Evidenz.",
                         home, cur="home"))

# ---------- Folgenseiten
by_n = {e["n"]: e for e in eps}
nums = sorted(by_n)
for e in eps:
    idx = nums.index(e["n"])
    prev_e = by_n[nums[idx - 1]] if idx > 0 else None
    next_e = by_n[nums[idx + 1]] if idx < len(nums) - 1 else None
    unter = f"<small>{esc(e['unter'])}</small>" if e["unter"] else ""
    paras = "".join(f"<p>{esc(t)}</p>" for t in e["text"])
    quellen = ("<h2>Quellen</h2><ul class=quellen>" + "".join(f"<li>{esc(q)}</li>" for q in e["quellen"]) + "</ul>") if e["quellen"] else ""
    pager = '<div class="pager">' + \
        (f'<a href="../{prev_e["slug"]}/"><small>← Vorherige Folge</small>Folge {prev_e["n"]}: {esc(prev_e["kopf"])}</a>' if prev_e else "<span></span>") + \
        (f'<a class="nx" href="../{next_e["slug"]}/"><small>Nächste Folge →</small>Folge {next_e["n"]}: {esc(next_e["kopf"])}</a>' if next_e else "<span></span>") + "</div>"
    ld = json.dumps({"@context": "https://schema.org", "@type": "PodcastEpisode", "episodeNumber": e["n"],
                     "name": e["title"], "datePublished": e["iso"], "url": f"{BASE}/folge/{e['slug']}/",
                     "description": e["text"][0] if e["text"] else "", "timeRequired": f"PT{e['min']}M",
                     "associatedMedia": {"@type": "MediaObject", "contentUrl": e["mp3"]},
                     "partOfSeries": {"@type": "PodcastSeries", "name": "Marketing Facts Kompakt", "url": BASE + "/"}},
                    ensure_ascii=False)
    body = f"""<div class="article"><div class="ep-head"><img src="{e['img']}" alt="Cover Folge {e['n']}" width="220" height="220">
<div><p class="kicker"><a href="../../#folgen">Folge {e['n']}</a></p><h1>{esc(e['kopf'])}{unter}</h1><p class="meta">{e['datum']} · {e['min']} Min. · mit Paul und Paula</p></div></div>
<div class="player"><audio controls preload="none" src="{esc(e['mp3'])}"></audio><a class="btn" href="{SPOTIFY}" rel="noopener">Auf Spotify</a></div>
<div class="intro">{paras}</div>{quellen}{pager}
<p style="margin-top:28px"><a href="../../#folgen">← Alle Folgen</a></p></div>
<script type="application/ld+json">{ld}</script>"""
    write(f"folge/{e['slug']}/index.html",
          page(f"Folge {e['n']}: {e['kopf']} – Marketing Facts Kompakt", e["text"][0] if e["text"] else e["title"], body,
               path=f"folge/{e['slug']}/", og_img=e['img'], depth=2))

# ---------- Über
ueber = f"""<div class="prose"><p class="kicker">Über den Podcast</p><h1>Marketing Facts Kompakt</h1>
<p>Marketing lebt von Zahlen, die jeder zitiert und kaum jemand nachgerechnet hat. In Marketing Facts Kompakt nehmen sich Paul und Paula pro Folge genau eine davon vor: Woher kommt sie, wie wurde sie gemessen, wer hat die Studie bezahlt – und was bleibt am Ende übrig?</p>
<p>Der Podcast richtet sich an Marketing-Profis und Entscheider, die Budgets verantworten. Die Themen sind branchenneutral: mal Grundlagen und Evergreens, mal Mythen gegen Evidenz, mal ganz aktuelle Entwicklungen – mit einem Schwerpunkt auf KI-Suche und Werbung in KI-Antworten.</p>
<h2>Wie die Folgen entstehen</h2>
<p>Recherche, Themenauswahl und redaktionelle Verantwortung liegen bei Paul Höser. Die Folgen werden mit KI-gestützter Sprachsynthese vertont; die Stimme „Paul“ basiert auf einer Stimmklonung des Betreibers, „Paula“ ist eine synthetische Stimme. Jede Folge nennt ihre Quellen in den Shownotes.</p>
<h2>Hören</h2>{plattformen()}
<h2>Kontakt</h2><p>Paul Höser · {MAIL_JS}</p></div>"""
write("ueber/index.html", page("Über – Marketing Facts Kompakt", "Worum es im Podcast Marketing Facts Kompakt geht und wie die Folgen entstehen.", ueber, path="ueber/", cur="ueber", depth=1))

# ---------- Impressum
impressum = f"""<div class="prose"><h1>Impressum</h1>
<h2>Angaben gemäß § 5 DDG</h2><p>Paul Höser<br>Lohengrinstraße 8<br>81925 München</p>
<h2>Kontakt</h2><p>E-Mail: {MAIL_JS}</p>
<h2>Umsatzsteuer-ID</h2><p>Umsatzsteuer-Identifikationsnummer gemäß § 27a UStG: DE343546867</p>
<h2>Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV</h2><p>Paul Höser, Anschrift wie oben. Das gilt auch für den Podcast „Marketing Facts Kompakt“.</p>
<h2>Hinweis zu den Inhalten</h2><p>Die Inhalte dienen der allgemeinen Information und ersetzen keine Rechts-, Steuer- oder Unternehmensberatung. Genannte Unternehmen, Studien und Produkte werden redaktionell ausgewählt; bezahlte Partnerschaften bestehen nicht.</p>
<h2>KI-Stimmen</h2><p>Die Audioinhalte entstehen mit KI-gestützter Sprachsynthese. Die Stimme „Paul“ basiert auf einer Stimmklonung des Betreibers. Recherche, Themenauswahl und redaktionelle Verantwortung liegen beim Betreiber.</p>
<h2>Haftung für Inhalte und Links</h2><p>Als Diensteanbieter bin ich für eigene Inhalte auf diesen Seiten nach den allgemeinen Gesetzen verantwortlich. Für Inhalte externer Websites, auf die verlinkt wird, ist der jeweilige Anbieter verantwortlich. Werden mir Rechtsverletzungen bekannt, entferne ich die betreffenden Inhalte oder Links umgehend.</p>
<h2>Urheberrecht</h2><p>Die Inhalte dieser Website und des Podcasts unterliegen dem deutschen Urheberrecht.</p>
<h2>Verbraucherstreitbeilegung</h2><p>Ich bin nicht bereit oder verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.</p>
<p class="meta">Stand: November 2026 · <a href="../datenschutz/">Datenschutzerklärung</a></p></div>"""
write("impressum/index.html", page("Impressum – Marketing Facts Kompakt", "Impressum des Podcasts Marketing Facts Kompakt.", impressum, path="impressum/", depth=1))

# ---------- Datenschutz
ds = f"""<div class="prose"><h1>Datenschutzerklärung</h1>
<h2>1. Verantwortlicher</h2><p>Paul Höser, Lohengrinstraße 8, 81925 München, E-Mail: {MAIL_JS}. Ein Datenschutzbeauftragter ist gesetzlich nicht vorgeschrieben und daher nicht benannt.</p>
<h2>2. Hosting über GitHub Pages</h2><p>Diese Website wird über GitHub Pages bereitgestellt (GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, USA, ein Unternehmen von Microsoft). Beim Aufruf verarbeitet GitHub technisch notwendige Zugriffsdaten, insbesondere IP-Adresse, Datum und Uhrzeit, abgerufene Datei, Referrer sowie Browser und Betriebssystem, um die Seite auszuliefern und vor Missbrauch zu schützen. Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO. GitHub ist nach dem EU-U.S. Data Privacy Framework zertifiziert. Ich werte diese Daten nicht personenbezogen aus.</p>
<h2>3. Audio und Cover-Bilder</h2><p>Audiodateien und Cover-Bilder werden nicht von dieser Website, sondern über Spotify for Creators (Spotify AB, Regeringsgatan 19, 111 53 Stockholm, Schweden) und deren Auslieferungsnetz (Amazon CloudFront) bereitgestellt. Die Cover werden beim Seitenaufruf geladen, die Audiodateien erst, wenn du auf Abspielen drückst. Dabei überträgt dein Browser die oben genannten Zugriffsdaten, insbesondere deine IP-Adresse, an diese Anbieter. Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO bzw. deine Handlung (Klick auf Abspielen). Es gelten zusätzlich die <a href="https://www.spotify.com/de/legal/privacy-policy/" rel="noopener">Datenschutzhinweise von Spotify</a>.</p>
<h2>4. Cookies, Schriften und Tracking</h2><p>Diese Website setzt keine Cookies, nutzt keine Reichweitenmessung und lädt keine Schriften von Drittanbietern. Gespeichert wird lediglich deine Wahl zwischen heller und dunkler Darstellung im lokalen Speicher deines Browsers, wenn du den Umschalter benutzt; diese Information verlässt dein Gerät nicht und ist für die von dir gewünschte Funktion erforderlich (§ 25 Abs. 2 Nr. 2 TDDDG).</p>
<h2>5. Externe Links</h2><p>Links zu Spotify, anderen Podcasts oder Quellen werden erst wirksam, wenn du sie anklickst. Dann gelten die Datenschutzbestimmungen des jeweiligen Anbieters.</p>
<h2 id="mcp">6. KI-Schnittstelle (MCP-Server)</h2><p>Unter https://mcp.marketing-facts.de/mcp stelle ich die Studiendatenbank und die Podcastfolgen für KI-Assistenten bereit (z. B. als App in ChatGPT, als Konnektor oder Plugin in Claude, als Erweiterung in Gemini). Der Server ist rein lesend und ohne Anmeldung nutzbar. Verarbeitet werden nur die einzelne Werkzeuganfrage deines Assistenten (etwa ein Suchbegriff, eine Studien-ID oder eine Folgennummer) sowie technische Verbindungsdaten (IP-Adresse, Zeitpunkt, Pfad, Antwortcode). Deine Unterhaltung, dein Name oder dein Konto beim KI-Anbieter erreichen den Server nicht. Anfrageinhalte werden nicht gespeichert; die IP-Adresse dient der Begrenzung von Anfragen je Absender und dem sicheren Betrieb (Art. 6 Abs. 1 lit. f DSGVO). Der Server läuft auf Cloudflare Workers (Cloudflare, Inc., 101 Townsend St., San Francisco, CA 94107, USA), das als Auftragsverarbeiter tätig ist, Betriebsprotokolle nur wenige Tage aufbewahrt und nach dem EU-U.S. Data Privacy Framework zertifiziert ist. Es gibt keine Cookies, Nutzerkennungen oder Profilbildung. Welche Daten der jeweilige KI-Anbieter selbst verarbeitet, regeln dessen Datenschutzbestimmungen.</p>
<h2>7. Kontakt per E-Mail</h2><p>Wenn du mir schreibst, verarbeite ich deine E-Mail-Adresse und den Inhalt deiner Nachricht, um sie zu beantworten (Art. 6 Abs. 1 lit. b bzw. f DSGVO). Die Nachricht wird gelöscht, sobald sie erledigt ist und keine Aufbewahrungspflichten bestehen.</p>
<h2>8. Deine Rechte</h2><p>Du hast das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch (Art. 15 bis 21 DSGVO). Wende dich dazu per E-Mail an mich. Außerdem kannst du dich beim Bayerischen Landesamt für Datenschutzaufsicht (BayLDA), Promenade 18, 91522 Ansbach, beschweren.</p>
<p class="meta">Stand: November 2026</p></div>"""
write("datenschutz/index.html", page("Datenschutz – Marketing Facts Kompakt", "Datenschutzerklärung des Podcasts Marketing Facts Kompakt.", ds, path="datenschutz/", depth=1))

# ---------- Nutzungsbedingungen
nb = f"""<div class="prose"><h1>Nutzungsbedingungen</h1>
<h2>1. Geltungsbereich</h2><p>Diese Bedingungen gelten für die Nutzung der Website marketing-facts.de mit der Studiendatenbank, des Podcasts „Marketing Facts Kompakt“ und der Erweiterungen für KI-Assistenten, über die die Inhalte in ChatGPT, Claude, Gemini oder anderen Programmen abgerufen werden können (MCP-Server unter mcp.marketing-facts.de samt Plugin und Skill). Anbieter ist Paul Höser, Anschrift im <a href="../impressum/">Impressum</a>.</p>
<h2>2. Was das Angebot ist</h2><p>Marketing Facts Kompakt prüft verbreitete Marketing-Aussagen gegen die Studienlage. Der MFK-Score ist eine redaktionelle Einschätzung nach offengelegten Regeln (<a href="../studien/methodik/">Methodik</a>). Er bewertet die Belastbarkeit der Befundlage, nicht ob ein Ergebnis gut oder erwünscht ist, und ist weder ein wissenschaftliches Gutachten noch eine Empfehlung.</p>
<p>Die Nutzung ist kostenlos und ohne Anmeldung möglich. Die Erweiterungen für KI-Assistenten lesen ausschließlich veröffentlichte Inhalte dieser Seite; sie verkaufen nichts, speichern keine Unterhaltungen und legen keine Nutzerkonten an.</p>
<h2>3. Keine Beratung</h2><p>Alle Inhalte dienen der allgemeinen Information. Sie ersetzen keine Rechts-, Steuer- oder Unternehmensberatung. Für Entscheidungen bitte die verlinkte Primärquelle selbst prüfen.</p>
<h2>4. Antworten von KI-Assistenten</h2><p>Wenn du die Inhalte über einen KI-Assistenten abrufst, formuliert der Assistent die Antwort selbst. Für diese Formulierung ist der jeweilige Anbieter verantwortlich (zum Beispiel OpenAI, Anthropic oder Google), es gelten zusätzlich dessen Nutzungsbedingungen. Maßgeblich ist immer der Eintrag auf marketing-facts.de, auf den die Antwort verlinkt.</p>
<h2>5. Faire Nutzung und Lizenz</h2><p>Die Studiendatenbank (Einträge, Kernaussagen, Bewertungen und die Datei studien/daten.json) steht unter der Lizenz <a href="https://creativecommons.org/licenses/by/4.0/deed.de" rel="noopener">CC BY 4.0</a>: Du darfst sie mit Quellenangabe „Marketing Facts Kompakt, marketing-facts.de“ nutzen, teilen und bearbeiten. Podcastfolgen, Skripte und die übrigen Texte der Website sind urheberrechtlich geschützt. Nicht erlaubt sind Versuche, die Dienste zu überlasten oder Schutzmechanismen zu umgehen; der MCP-Server begrenzt die Anfragen je Absender, um den Betrieb für alle stabil zu halten. Der Code der Erweiterungen steht unter der MIT-Lizenz.</p>
<h2>6. Verfügbarkeit und Änderungen</h2><p>Das Angebot wird mit Sorgfalt gepflegt, ein Anspruch auf ständige Verfügbarkeit, Vollständigkeit oder Aktualität besteht nicht. Einträge und Bewertungen können sich ändern, wenn neue Studien erscheinen oder Fehler korrigiert werden. Diese Bedingungen können angepasst werden; es gilt die hier veröffentlichte Fassung.</p>
<h2>7. Haftung</h2><p>Für Vorsatz und grobe Fahrlässigkeit sowie für Schäden aus der Verletzung von Leben, Körper oder Gesundheit hafte ich nach den gesetzlichen Vorschriften. Im Übrigen ist die Haftung für das unentgeltliche Angebot auf Vorsatz und grobe Fahrlässigkeit beschränkt. Für Inhalte verlinkter fremder Seiten gilt der Abschnitt „Haftung für Inhalte und Links“ im <a href="../impressum/">Impressum</a>.</p>
<h2>8. Datenschutz, Recht und Kontakt</h2><p>Wie Daten verarbeitet werden, steht in der <a href="../datenschutz/">Datenschutzerklärung</a>, für die Erweiterungen im Abschnitt <a href="../datenschutz/#mcp">KI-Schnittstelle</a>. Es gilt deutsches Recht. Fragen und Hinweise auf Fehler gern per E-Mail: {MAIL_JS}.</p>
<p class="meta">Stand: November 2026</p></div>"""
write("nutzungsbedingungen/index.html", page("Nutzungsbedingungen – Marketing Facts Kompakt", "Nutzungsbedingungen für Website, Studiendatenbank, Podcast und KI-Erweiterungen von Marketing Facts Kompakt.", nb, path="nutzungsbedingungen/", depth=1))

# ---------- 404, Stil, Sitemap, robots
write("404.html", page("Seite nicht gefunden – Marketing Facts Kompakt", "Diese Seite gibt es nicht.",
                       '<div class="prose"><h1>Diese Seite gibt es nicht.</h1><p><a href="/">Zu allen Folgen →</a></p></div>'))
write("style.css", CSS.strip() + "\n")
write("site.js", r"""function mfkTheme(){var r=document.documentElement,n=(r.getAttribute('data-theme')||'dark')==='light'?'dark':'light';r.setAttribute('data-theme',n);try{localStorage.setItem('mfk-theme',n)}catch(e){}}
document.addEventListener('play',function(e){document.querySelectorAll('audio').forEach(function(a){if(a!==e.target)a.pause()})},true);
(function(){var mp=document.getElementById('mp');if(!mp)return;var au=mp.querySelector('audio'),tt=mp.querySelector('.tt'),cur=null;
function sync(){document.querySelectorAll('[data-src]').forEach(function(b){var on=b.dataset.src===cur&&!au.paused;b.classList.toggle('on',on);if(b.classList.contains('play-big'))b.textContent=on?'❚❚ Pause':'▶ Jetzt anhören'})}
document.addEventListener('click',function(ev){var b=ev.target.closest('[data-src]');if(!b)return;ev.preventDefault();
if(cur===b.dataset.src){au.paused?au.play():au.pause();return}
cur=b.dataset.src;au.src=cur;tt.innerHTML='';var a=document.createElement('a');a.href=b.dataset.href;a.textContent=b.dataset.title;tt.appendChild(a);mp.classList.add('on');document.body.classList.add('mp-on');au.play()});
['play','pause','ended'].forEach(function(t){au.addEventListener(t,sync)});
window.mfkStop=function(){au.pause();mp.classList.remove('on');document.body.classList.remove('mp-on');cur=null;sync()};})();
""")
write(".nojekyll", "")
urls = ["", "ueber/", "impressum/", "datenschutz/", "nutzungsbedingungen/"] + [f"folge/{e['slug']}/" for e in eps]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      "".join(f"<url><loc>{BASE}/{u}</loc></url>\n" for u in urls) + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
write("README.md", "# Marketing Facts Kompakt\n\nWebsite zum Podcast von Paul Höser: " + BASE + "\n\nStatisch erzeugt aus dem RSS-Feed (" + RSS + ").\n")
print("ok", len(eps), "Folgen")
# Studiendatenbank: studien.py und studien.json liegen neben build.py; fehlen sie (z. B. nur build.py heruntergeladen), aus dem Repo holen
_hier = os.path.dirname(os.path.abspath(__file__))
for _n in ("studien.py", "studien.json"):
    if not os.path.exists(os.path.join(_hier, _n)):
        _r = urllib.request.Request("https://raw.githubusercontent.com/phoeser/marketing-facts-kompakt/main/_werkzeug/" + _n, headers={"User-Agent": "mfk-site-builder"})
        open(os.path.join(_hier, _n), "wb").write(urllib.request.urlopen(_r, timeout=60).read())
for _n in ("glossar.py", "glossar.json", "belege.py"):
    if not os.path.exists(os.path.join(_hier, _n)):
        _r = urllib.request.Request("https://raw.githubusercontent.com/phoeser/marketing-facts-kompakt/main/_werkzeug/" + _n, headers={"User-Agent": "mfk-site-builder"})
        open(os.path.join(_hier, _n), "wb").write(urllib.request.urlopen(_r, timeout=60).read())
exec(open(os.path.join(_hier, "studien.py"), encoding="utf-8").read())
exec(open(os.path.join(_hier, "glossar.py"), encoding="utf-8").read())
exec(open(os.path.join(_hier, "belege.py"), encoding="utf-8").read())
