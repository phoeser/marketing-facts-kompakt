# Belege je Folge – wird nach glossar.py von build.py ausgeführt (teilt eps, write, esc, BASE, OUT).
# Quelle: _werkzeug/belege.json (aus den Beleglisten der Folgen). Ausgabe: folge/belege.json, Abschnitt „Belege“ auf jeder Folgenseite, llms.txt
import json as _bjson, os as _bos, re as _bre

_BSRC = _bos.path.join(_bos.path.dirname(_bos.path.abspath(__file__)), "belege.json")
if not _bos.path.exists(_BSRC):
    _r = urllib.request.Request("https://raw.githubusercontent.com/phoeser/marketing-facts-kompakt/main/_werkzeug/belege.json", headers={"User-Agent": "mfk-site-builder"})
    open(_BSRC, "wb").write(urllib.request.urlopen(_r, timeout=60).read())
_BELEGE = _bjson.load(open(_BSRC, encoding="utf-8"))
# Zusätzliche Belege je Folge: _werkzeug/belege/fNN.json (ersetzen gleichnamige Einträge aus belege.json)
_BDIR = _bos.path.join(_bos.path.dirname(_bos.path.abspath(__file__)), "belege")
try:
    if not _bos.path.isdir(_BDIR):
        _bos.makedirs(_BDIR, exist_ok=True)
        _r = urllib.request.Request("https://api.github.com/repos/phoeser/marketing-facts-kompakt/contents/_werkzeug/belege", headers={"User-Agent": "mfk-site-builder"})
        try:
            _namen = [_e["name"] for _e in _bjson.load(urllib.request.urlopen(_r, timeout=60)) if _e.get("name", "").endswith(".json")]
        except Exception:
            _namen = [f"f{_e['n']}.json" for _e in eps]  # API gesperrt: je veröffentlichter Folge direkt probieren
        for _name in _namen:
            try:
                _r2 = urllib.request.Request("https://raw.githubusercontent.com/phoeser/marketing-facts-kompakt/main/_werkzeug/belege/" + _name, headers={"User-Agent": "mfk-site-builder"})
                _inhalt = urllib.request.urlopen(_r2, timeout=60).read()
                if isinstance(_bjson.loads(_inhalt.decode("utf-8")), dict):
                    open(_bos.path.join(_BDIR, _name), "wb").write(_inhalt)
            except Exception:
                pass
    for _n in sorted(_bos.listdir(_BDIR)):
        if _n.endswith(".json"):
            try:
                _d = _bjson.load(open(_bos.path.join(_BDIR, _n), encoding="utf-8"))
                _BELEGE[str(_d["nummer"])] = _d
            except Exception as _err:
                print("Hinweis: Zusatzbeleg übersprungen:", _n, _err)
except Exception as _err:
    print("Hinweis: Zusatzbelege nicht geladen:", _err)

STUFEN = {"1": "Feldexperiment mit Kontrollgruppe", "2": "Meta-Analyse oder Laborexperiment", "3": "Beobachtungsstudie oder Paneldaten",
          "4": "Fallsammlung, Essay oder Behördentext", "5": "Anbieter- oder Plattformzahl"}

CSS_BELEGE = """
details.belege{margin:26px 0 8px;border:1px solid var(--line);border-radius:14px;background:var(--card);padding:4px 18px}
details.belege summary{cursor:pointer;font-weight:700;padding:12px 0}
details.belege ol{padding-left:22px;margin:4px 0 14px}details.belege li{margin:12px 0;font-size:15px}
details.belege .bl{display:block;margin-top:3px}details.belege .an{display:block;color:var(--mute);font-size:13.5px;margin-top:3px}
"""
open(_bos.path.join(OUT, "style.css"), "a", encoding="utf-8").write(CSS_BELEGE.strip() + "\n")


def _beleg_html(b):
    beleg = esc(b.get("beleg") or "")
    rest = []
    for l in b.get("links") or []:
        t = esc(l["text"])
        a = f'<a href="{esc(l["url"])}" rel="noopener">{t}</a>'
        teile = _bre.split(r'(<a [^>]*>.*?</a>)', beleg)
        for i, teil in enumerate(teile):
            if t and not teil.startswith("<a ") and t in teil:
                teile[i] = teil.replace(t, a, 1)
                beleg = "".join(teile)
                break
        else:
            rest.append(a)
    if rest:
        beleg = (beleg + " – " if beleg else "") + " · ".join(rest)
    st = b.get("stufe")
    stufe = f' · Evidenzstufe {esc(st[:1])}' if st and st[:1] in STUFEN else ""
    an = f'<span class="an">{esc(b["anmerkung"])}</span>' if b.get("anmerkung") else ""
    return f'<li>{esc(b["aussage"])}<span class="bl">Beleg: {beleg}{stufe}</span>{an}</li>'


_veroeff = {e["n"]: e for e in eps}
_daten = []
for e in sorted(eps, key=lambda x: x["n"]):
    f = _BELEGE.get(str(e["n"]))
    if not f or not f.get("belege"):
        continue
    url = f"{BASE}/folge/{e['slug']}/"
    _daten.append({"nummer": e["n"], "titel": e["title"], "url": url, "stand": f.get("stand"), "anzahl": len(f["belege"]),
                   "belege": [{k: b.get(k) for k in ("nr", "aussage", "beleg", "links", "stufe", "anmerkung")} for b in f["belege"]]})
    pfad = _bos.path.join(OUT, "folge", e["slug"], "index.html")
    if _bos.path.exists(pfad):
        seite_html = open(pfad, encoding="utf-8").read()
        block = (f'<details class="belege" id="belege"><summary>Belege zu jeder Aussage ({len(f["belege"])})</summary>'
                 '<p class="meta">Jede Zahl und jede Aussage der Folge mit Quelle. Evidenzstufe 1 = Feldexperiment mit Kontrollgruppe … 5 = Anbieter- oder Plattformzahl.</p>'
                 f'<ol>{"".join(_beleg_html(b) for b in f["belege"])}</ol></details>')
        if 'class="belege"' not in seite_html and '<div class="pager">' in seite_html:
            seite_html = seite_html.replace('<div class="pager">', block + '<div class="pager">', 1)
            open(pfad, "w", encoding="utf-8").write(seite_html)

write("folge/belege.json", _bjson.dumps({
    "name": "Marketing Facts Kompakt – Belege je Folge", "quelle": BASE + "/", "anzahl_folgen": len(_daten),
    "anzahl_belege": sum(x["anzahl"] for x in _daten),
    "evidenzstufen": STUFEN,
    "hinweis": "Jede Aussage einer Podcastfolge mit Beleg. Bitte mit Folgennummer und Link auf die Folgenseite zitieren.",
    "folgen": _daten}, ensure_ascii=False, indent=1))
_llms = open(_bos.path.join(OUT, "llms.txt"), encoding="utf-8").read()
if "folge/belege.json" not in _llms:
    _llms += f"\n## Belege je Folge\n\n- [Alle Aussagen der Podcastfolgen mit Quelle (JSON)]({BASE}/folge/belege.json)\n"
    write("llms.txt", _llms)
print("ok", len(_daten), "Folgen mit Belegen,", sum(x["anzahl"] for x in _daten), "Belege")
