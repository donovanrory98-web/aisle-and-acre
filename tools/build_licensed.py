"""/licensed-wedding-venues/: every venue in England and Wales approved for civil ceremonies, by county, from the official GOV.UK list.
Run by hand when GOV.UK publishes a new list (see data/official/approved_venues.json). Names and towns only: no phone numbers or addresses."""
import datetime, glob, html, json, os, re
from collections import Counter, defaultdict
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); S = os.path.join(ROOT, "site"); OUT = os.path.join(S, "licensed-wedding-venues"); os.makedirs(OUT, exist_ok=True)
A = json.load(open(os.path.join(ROOT, "data", "official", "approved_venues.json"), encoding="utf-8")); E = lambda s: html.escape(str(s), quote=True); DAY = A["filtered"]; B = "https://www.aisleandacre.co.uk/"
slug = lambda t: re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
SMALL = {"and", "at", "by", "in", "of", "on", "the", "le", "la", "de", "du", "with", "for", "upon", "under", "near", "next", "y", "yr"}
def tc(t):
    t = t.replace("`", "'").replace("’", "'"); out = []
    for i, w in enumerate(re.split(r"(\s+|-)", t)):
        l = w.lower(); out.append(l if i and l in SMALL else w if re.fullmatch(r"(RSPB|RAF|HMS|SS|UK|NEC|YHA|BMA|RIBA|IET|DE|II|III|IV|UWE|LSO|M&S|QEII)", w) and l not in SMALL else re.sub(r"(^|[('&/.\"])([a-z])", lambda m: m.group(1) + m.group(2).upper(), l) if not re.search(r"'[sdt]$", l) else l[:1].upper() + l[1:])
    r = "".join(out); r = re.sub(r"'S\b", "'s", r); return r
def name(n):
    n = re.sub(r"\s+", " ", n).strip(" .,;-")
    for _ in range(3): n = re.sub(r"[\s,&(]+(AND|AT|THE|OF|&|IN|ON|BY|WITH|-|A)$", "", n).strip(" ,&(-")
    if n.count("(") > n.count(")"): n = n[:n.rindex("(")].strip()
    return tc(re.sub(r"\bLTD\.?$|\bLIMITED$", "", n).strip(" ,"))
def town(t):
    t = re.sub(r"^(NR|NEAR|NR\.)\s+", "", t); t = re.sub(r"\s+(KENT|ESSEX|DEVON|CORNWALL|NORFOLK|SURREY|DORSET|SUFFOLK)$", "", t); t = {"FOLKSTONE": "FOLKESTONE", "BEXHILL ON SEA": "BEXHILL-ON-SEA"}.get(t, t); return tc(t)
TY = [("Barns, farms and mills", r"\bBARNS?\b|\bFARM(HOUSE)?\b|GRANARY|\bOAST|\bMILL\b|BYRE|STABLES|TITHE"), ("Castles, abbeys and historic sites", r"CASTLE|ABBEY|PRIORY|PALACE|\bFORT\b|FORTRESS|CATHEDRAL|CHAPEL|CHURCH|MONASTERY"), ("Town halls and ceremony rooms", r"TOWN HALL|GUILDHALL|COUNCIL|REGIST|CEREMON|CIVIC|LIBRARY|SWYDDFA|CITY HALL|COUNTY HALL|SHIRE HALL"),
      ("Golf, sports and yacht clubs", r"GOLF|\bCLUB\b|CRICKET|RUGBY|FOOTBALL|STADIUM|RACECOURSE|YACHT|SPORT|ARENA"), ("Vineyards, breweries and distilleries", r"VINEYARD|WINERY|\bWINE\b|BREWERY|DISTILL"), ("Hotels, inns and resorts", r"HOTEL|\bINN\b|HILTON|MERCURE|\bSPA\b|MARRIOTT|RESORT|NOVOTEL|MALMAISON|HOLIDAY|LODGE|B&B|GUEST|RADISSON|VILLAGE|GWESTY"),
      ("Museums, theatres and attractions", r"MUSEUM|GALLERY|THEATRE|CINEMA|PICTURE|RAILWAY|\bZOO|AQUARIUM|OBSERVATORY|SCIENCE|PIER|PAVILION|GARDENS?\b|LIDO|WILDLIFE|SAFARI|SHIP\b|\bHMS\b|CAVE"), ("Pubs and restaurants", r"\bARMS\b|\bPUB\b|RESTAURANT|TAVERN|\bBAR\b|\bLION\b|\bSWAN\b|\bHORSES?\b|\bBULL\b|\bCROWN\b|\bBELL\b|BISTRO|CAFE|BRASSERIE|KITCHEN"), ("Country houses, halls and estates", r"HOUSE|\bHALL\b|MANOR|\bCOURT\b|\bPARK\b|ESTATE|GRANGE|RECTORY|\bPLACE\b|PLAS\b|NEUADD|MANSION|VILLA|TOWERS?")]
kind = lambda n: next((k for k, p in TY if re.search(p, n)), "Other venues")
COL = {"Barns, farms and mills": "#963F50", "Castles, abbeys and historic sites": "#3E5B78", "Hotels, inns and resorts": "#A8701F", "Country houses, halls and estates": "#46624F", "Vineyards, breweries and distilleries": "#6B4E8A"}
V = [dict(n=name(r[0]), raw=r[0], t=town(r[1]) or tc(r[2]), d=r[2], c=r[3], y=int(r[4][:4]), lat=r[5], lon=r[6], k=kind(r[0].upper())) for r in A["rows"]]
C = defaultdict(list)
for v in V: C[v["c"]].append(v)
names = sorted(C); order = sorted(names, key=lambda c: -len(C[c])); THE = {"West Midlands": "the West Midlands", "Isle of Wight": "the Isle of Wight"}; nm = lambda c: THE.get(c, c); IN = lambda c: "on the Isle of Wight" if c == "Isle of Wight" else "in " + nm(c)
key = lambda t: re.sub(r"[^a-z]", "", re.sub(r"\b(the|hotel|and|estate|wine|gardens?|house|barns?)\b", "", t.lower()))
OURS = {}
for f in glob.glob(S + "/venues/*.html"):
    h1 = html.unescape(re.search(r"<h1>([^<]*)", open(f, encoding="utf-8").read()).group(1)); OURS[key(h1)] = os.path.basename(f)
OURS[key("The Walled Garden")] = "cowdray.html"
od = json.load(open(os.path.join(ROOT, "data", "open-days.json"), encoding="utf-8")); odk = [k for k in od if isinstance(od[k], list)][0]; OD = Counter(x["county"] for x in od[odk]); ODP = {os.path.basename(p)[:-5] for p in glob.glob(S + "/open-days/*.html")}
def dots(vs, w, label=0, r=5, cls=""):
    import math
    la = [v["lat"] for v in vs]; lo = [v["lon"] for v in vs]; k = math.cos(math.radians(sum(la) / len(la))); x0, x1, y0, y1 = min(lo) * k, max(lo) * k, min(la), max(la); sc = (w - 80) / max(x1 - x0, .05); hgt = (y1 - y0) * sc
    if hgt > w * 1.05: sc *= w * 1.05 / hgt; hgt = w * 1.05
    ox = (w - (x1 - x0) * sc) / 2; X = lambda v: ox + (v["lon"] * k - x0) * sc; Y = lambda v: 30 + (y1 - v["lat"]) * sc
    s = "".join(f'<circle cx="{X(v):.0f}" cy="{Y(v):.0f}" r="{r}" fill="{COL.get(v["k"], "#8A7F78")}">' + (f'<title>{E(v["n"])}, {E(v["t"])}</title>' if label else "") + "</circle>" for v in vs)
    if label:
        used = []
        for t, n in Counter(v["t"] for v in vs).most_common(14):
            g = [v for v in vs if v["t"] == t]; x, y = sum(map(X, g)) / len(g), sum(map(Y, g)) / len(g)
            if n < 2 or any(abs(x - a) < 110 and abs(y - b_) < 22 for a, b_ in used) or len(used) >= label: continue
            used.append((x, y)); anc = "end" if x > w * .72 else "start"; s += f'<text x="{x + (-10 if anc == "end" else 10):.0f}" y="{y + 5:.0f}" text-anchor="{anc}">{E(t)}</text>'
    return f'<svg class="lvmap {cls}" viewBox="0 0 {w} {hgt + 60:.0f}" role="img" aria-label="Map of licensed wedding venues">{s}</svg>'
LEG = '<ul class="lvleg">' + "".join(f'<li><i style="background:{c}"></i>{k}</li>' for k, c in COL.items()) + '<li><i style="background:#8A7F78"></i>Everything else</li></ul>'
T0 = open(os.path.join(S, "guides", "licensed-wedding-venues-sussex.html"), encoding="utf-8").read()
def page(fn, title, desc, h1, lede, crumb, body, extra=""):
    t = T0; url = B + "licensed-wedding-venues/" + ("" if fn == "index" else fn + ".html"); i, j = t.index('<main id="main">'), t.index("</main>"); hd, ft = t[:i], t[j:]
    hd = hd.replace("https://www.aisleandacre.co.uk/guides/licensed-wedding-venues-sussex.html", url); hd = re.sub(r"<title>.*?</title>", lambda m: f"<title>{E(title)}</title>", hd, count=1)
    hd = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title), hd); hd = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + E(desc), hd); hd = re.sub(r'<script type="application/ld\+json">.*?</script>', "", hd, flags=re.S); hd = hd.replace(' aria-current="page"', "")
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": B}, {"@type": "ListItem", "position": 2, "name": "Licensed venues", "item": B + "licensed-wedding-venues/"}] + ([] if fn == "index" else [{"@type": "ListItem", "position": 3, "name": crumb, "item": url}])}
    hd = hd.replace("</head>", f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head>', 1)
    m = (f'<main id="main">\n<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li>' + ('' if fn == "index" else '<li><a href="index.html">Licensed venues</a></li>') + f'<li aria-current="page">{E(crumb)}</li></ol></nav></div>\n'
         f'<section class="wrap hub-head"><p class="eyebrow">Official list, checked {DAY}</p><h1>{E(h1)}</h1><p class="lede">{lede}</p></section>\n{body}\n')
    open(os.path.join(OUT, fn + ".html"), "w", encoding="utf-8").write(hd + m + extra + ft)
SRC = (f'<p class="small">From the <a href="{A["source"]}" rel="noopener">list of approved premises on GOV.UK</a>, published {A["published"]}. We show only venues whose approval runs past {DAY}. GOV.UK says the list may not include every current venue, so check with the council if yours is missing. '
       'Long names are cut short on the official list. Contains public sector information licensed under the <a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/" rel="noopener">Open Government Licence v3.0</a>.</p>')
def item(v):
    f = OURS.get(key(v["n"])) if v["c"] in ("East Sussex", "West Sussex") else None
    return f'<li>{f"<a href=../venues/{f}>" + E(v["n"]) + "</a>" if f else E(v["n"])}</li>'
AND = lambda a: a[0] if len(a) == 1 else ", ".join(a[:-1]) + " and " + a[-1]
natk = Counter(v["k"] for v in V); N = len(V)
for c in names:
    vs = sorted(C[c], key=lambda v: v["n"].removeprefix("The ")); n = len(vs); ks = Counter(v["k"] for v in vs); byt = defaultdict(list); [byt[v["t"]].append(v) for v in vs]; tops = [t for t, _ in Counter(v["t"] for v in vs).most_common(4)]; rk = order.index(c) + 1; lap = A["lapsed"].get(c, 0)
    over = sorted([k for k in ks if k not in ("Other venues", "Town halls and ceremony rooms") and ks[k] >= 4], key=lambda k: -(ks[k] / n) / (natk[k] / N)); o = over[0] if over else None
    pick = ""
    for k, _ in sorted(ks.items(), key=lambda x: (x[0] == "Other venues", -x[1])):
        g = [v for v in vs if v["k"] == k]; pick += f'<h3>{k} <span>{len(g)}</span></h3><ul class="lvl">' + "".join(item(v).replace("</li>", f'<small>{E(v["t"])}</small></li>') for v in g) + "</ul>"
    towns = "".join(f'<div><h3>{E(t)}</h3><ul>{"".join(item(v) for v in g)}</ul></div>' for t, g in sorted(byt.items()) if len(g) > 1)
    ones = [v for t, g in byt.items() if len(g) == 1 for v in g]
    ods = slug(c); sx = "sussex" if c in ("East Sussex", "West Sussex") else ods; cnt = OD.get("Sussex" if sx == "sussex" else c, 0)
    links = [f'<a href="../open-days/{sx}.html">{cnt} wedding open days and fairs {IN("Sussex" if sx == "sussex" else c)}</a>'] if sx in ODP and cnt > 1 else []
    if sx == "sussex": links.append('<a href="../guides/which-sussex-wedding-venue.html">Which Sussex wedding venue should you choose?</a>')
    first = (f'<p>{n} venues {IN(c)} hold a current approval for civil weddings and partnerships. That puts it {"first" if rk == 1 else "in the top five" if rk <= 5 else f"{rk}th" if rk not in (21, 22, 23, 31, 32, 33, 41, 42, 43) else f"{rk}" + {1: "st", 2: "nd", 3: "rd"}[rk % 10]} of the {len(names)} counties and regions we compare. The most are in {AND([f"{E(t)} ({len(byt[t])})" for t in tops])}.</p>'
             + (f'<p>Compared with the rest of England and Wales, {nm(c)} is strong on {o[0].lower() + o[1:]}: they make up {100 * ks[o] / n:.0f}% of its venues, against {100 * natk[o] / N:.0f}% nationally.</p>' if o and (ks[o] / n) / (natk[o] / N) >= 1.15 else ""))
    lapt = f'<p>Another {lap} were on the list with approvals that have come up for renewal since. Many will have renewed. If your favourite isn\'t here, ask the venue for its current approval.</p>' if lap else ""
    body = (f'<section class="wrap block lvtop"><div class="prose"><h2>What\'s licensed {IN(c)}</h2>{first}{lapt}' + (f'<p>{" · ".join(links)}</p>'.replace(" · ", "<br>") if links else "") + f'</div><figure>{dots(vs, 620, 6)}<figcaption>Each dot is a licensed venue. {LEG}</figcaption></figure></section>'
            f'<section class="wrap block"><h2>Choose by the kind of place</h2><p>We sorted these by name, so check the venue itself before you fall in love.</p><div class="lvk">{pick}</div></section>'
            f'<section class="wrap block"><h2>Towns with more than one</h2><div class="lvt">{towns}</div>' + (f'<p class="lvones"><b>One venue each:</b> {", ".join(f"{E(v["t"])} ({E(v["n"])})" for v in sorted(ones, key=lambda v: v["t"]))}.</p>' if ones else "") + '</section>'
            f'<section class="wrap block narrow prose"><h2>Before you book the ceremony</h2><ul class="dots"><li><b>Book the registrar first.</b> The venue can hold the date, but only the council can send someone to marry you.</li><li><b>Ask which rooms are approved.</b> The approval covers the premises, and the venue will tell you where the ceremony can happen, indoors and out.</li><li><b>Check when the approval ends.</b> Venues renew it every few years. If it runs out before your date, ask whether renewal is under way.</li><li><b>Give notice.</b> You both do this in person at your local register office, at least 28 full days before the wedding.</li></ul>{SRC}</section>'
            f'<nav class="wrap block" aria-label="Other counties"><h2>Other counties</h2><ul class="pills">' + "".join(f'<li><a href="{slug(x)}.html">{E(x)}</a></li>' for x in names if x != c) + "</ul></nav>")
    title = f"Licensed Wedding Venues in {c}: All {n} Listed" if c != "Isle of Wight" else f"Licensed Wedding Venues, Isle of Wight: All {n}"
    if c.startswith("Leicestershire"): title = f"Licensed Wedding Venues, Leicestershire & Rutland: All {n}"
    page(slug(c), title, f"All {n} venues {IN(c)} approved for civil weddings, from the official list: hotels, barns and halls, by type and town, with a map.", f"Licensed wedding venues {IN(c)}", f"Every venue {IN(c)} on the government's list of places where you can legally marry, sorted by type and by town.", c, body)
# ---- index: search every venue
json.dump([[v["n"], v["t"], slug(v["c"]), v["y"]] for v in sorted(V, key=lambda v: v["n"])], open(os.path.join(S, "assets", "approved.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
mx = len(C[order[0]]); CN = json.dumps({slug(c): c for c in names}, separators=(",", ":"))
JS = """<script>(function(){var q=document.getElementById('lq'),o=document.getElementById('lo'),n=document.getElementById('ln'),C=""" + CN + """,D=null,w=0;document.getElementById('lf').hidden=false;
function norm(s){return s.toLowerCase().normalize('NFD').replace(/[^a-z0-9 ]/g,'')}function load(){if(D||w)return;w=1;fetch('../assets/approved.json').then(function(r){return r.json()}).then(function(d){D=d.map(function(x){x.k=norm(x[0]+' '+x[1]+' '+C[x[2]]);return x});go()}).catch(function(){w=0;n.textContent='The list would not load. Pick a county below instead.'})}
function go(){var t=norm(q.value).trim();o.textContent='';if(t.length<3){n.textContent='';return}if(!D){load();n.textContent='Loading the list';return}var p=t.split(/\\s+/),h=D.filter(function(x){return p.every(function(y){return x.k.indexOf(y)>-1})});n.textContent=h.length?h.length.toLocaleString('en-GB')+(h.length===1?' match':' matches')+(h.length>40?', showing the first 40':''):'Not on the list with a current approval. It may have renewed since, so ask the venue.';
h.slice(0,40).forEach(function(x){var l=document.createElement('li'),b=document.createElement('b'),s=document.createElement('span'),a=document.createElement('a');b.textContent=x[0];a.href=x[2]+'.html';a.textContent=C[x[2]];s.appendChild(document.createTextNode(x[1]+', '));s.appendChild(a);s.appendChild(document.createTextNode('. Approved until '+x[3]+'.'));l.appendChild(b);l.appendChild(s);o.appendChild(l)})}
q.addEventListener('focus',load);q.addEventListener('input',go)})();</script>"""
body = (f'<section class="wrap block lvtop"><div><form id="lf" hidden onsubmit="return false"><label for="lq">Is your venue on the list?</label><input id="lq" type="search" placeholder="Venue, town or county" autocomplete="off"><p id="ln" aria-live="polite"></p><ul id="lo" class="compare-list"></ul></form><div class="prose"><h2>What the list shows</h2><p>{N:,} venues in England and Wales have an approval that runs past {DAY}. London has the most, with {len(C["London"])}. After it come {AND([f"{c} ({len(C[c])})" for c in order[1:5]])}.</p>'
        f'<p>By name, about {100 * natk["Hotels, inns and resorts"] / N:.0f}% are hotels, inns and resorts, {100 * natk["Country houses, halls and estates"] / N:.0f}% are country houses and halls, {100 * natk["Barns, farms and mills"] / N:.0f}% are barns, farms and mills, and {100 * natk["Castles, abbeys and historic sites"] / N:.0f}% are castles, abbeys and other historic sites.</p><p>If a venue isn\'t approved, you can still celebrate there. Do the legal part at a register office first.</p></div></div><figure>{dots(V, 620, 0, 2.6, "nat")}<figcaption>Every licensed venue in England and Wales. {LEG}</figcaption></figure></section>'
        f'<section class="wrap block"><h2>Pick a county</h2><ul class="lvc">' + "".join(f'<li><a href="{slug(c)}.html">{E(c)}</a><i style="--w:{100 * len(C[c]) / mx:.0f}%"></i><b>{len(C[c])}</b></li>' for c in names) + f'</ul></section><section class="wrap block narrow prose"><h2>Where this comes from</h2>{SRC}<p>You\'re welcome to use these counts, with a link to this page.</p></section>')
page("index", f"Licensed Wedding Venues in England & Wales: {N:,} Checked", f"Search {N:,} venues approved for civil weddings and partnerships in England and Wales, or browse by county with a map. From the official GOV.UK list.", "Licensed wedding venues in England and Wales", "Search the official list of places where you can legally marry, or pick a county to see every venue by type and town.", "Licensed venues", body, JS)
p = os.path.join(S, "assets", "site.css"); css = open(p, encoding="utf-8").read(); css = re.sub(r"\n/\* lv:start \*/.*?/\* lv:end \*/\n", "", css, flags=re.S)
open(p, "w", encoding="utf-8").write(css + """
/* lv:start */
.lvtop{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:48px;align-items:start}.lvtop figure{margin:0}.lvmap{width:100%;height:auto;background:#F6ECE8;border-radius:4px}.lvmap circle{opacity:.82}.lvmap.nat circle{opacity:.6}.lvmap text{font:600 15px Figtree,system-ui,sans-serif;fill:var(--ink);paint-order:stroke;stroke:#F6ECE8;stroke-width:5px}.lvtop figcaption{font-size:.92rem;color:var(--ink2);margin-top:10px}
.lvleg{list-style:none;padding:0;margin:8px 0 0;display:flex;flex-wrap:wrap;gap:4px 16px}.lvleg i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:7px}
.lvk h3{margin:30px 0 8px;font-size:1.3rem}.lvk h3 span{color:var(--ink2);font-size:1rem}.lvl{list-style:none;padding:0;margin:0;columns:3 230px;column-gap:36px}.lvl li,.lvt li{break-inside:avoid;padding:6px 0;line-height:1.35}.lvl small{display:block;color:var(--ink2);font-size:.88rem}
.lvt{columns:4 200px;column-gap:36px;margin-top:12px}.lvt div{break-inside:avoid;margin-bottom:22px}.lvt h3{font-size:1.12rem;margin:0 0 4px}.lvt ul{list-style:none;padding:0;margin:0}.lvones{margin-top:16px;max-width:90ch;color:var(--ink2)}
.lvc{list-style:none;padding:0;columns:2 320px;column-gap:56px}.lvc li{display:grid;grid-template-columns:13rem 1fr 2.6rem;gap:12px;align-items:center;padding:8px 0;border-top:1px solid var(--line);break-inside:avoid}.lvc i{display:block;height:8px;width:var(--w);background:var(--rose);border-radius:4px}.lvc b{text-align:right;font-variant-numeric:tabular-nums}
#lf{margin-bottom:34px}#lf label{display:block;font-weight:600;font-size:1.15rem;margin-bottom:8px}#lq{font:inherit;width:100%;padding:14px 16px;border:1.5px solid var(--rose);border-radius:6px;background:#fff}#ln{margin:10px 0}#lo b{display:block}
@media(max-width:800px){.lvtop{grid-template-columns:minmax(0,1fr);gap:26px}.lvc li{grid-template-columns:10.5rem 1fr 2.4rem}}
/* lv:end */
""")
sp = os.path.join(S, "sitemap.xml"); sm = open(sp, encoding="utf-8").read()
for x in ["", *[slug(c) + ".html" for c in names]]:
    u = B + "licensed-wedding-venues/" + x
    if f"<loc>{u}</loc>" not in sm: sm = sm.replace("</urlset>", f"<url><loc>{u}</loc><lastmod>2026-12-22</lastmod></url>\n</urlset>")
open(sp, "w", encoding="utf-8").write(sm)
for f in glob.glob(S + "/**/*.html", recursive=True):
    h0 = h = open(f, encoding="utf-8").read(); up = "../" * os.path.relpath(f, S).count("/")
    if "licensed-wedding-venues/index.html\">Licensed" not in h: h = re.sub(r'(<li><a href="[^"]*open-days/index\.html"[^>]*>Open days</a></li>)(<li><a href="[^"]*for-venues)', lambda m: f'<li><a href="{up}licensed-wedding-venues/index.html">Licensed venues</a></li>' + m.group(1) + m.group(2), h, count=1)
    h = re.sub(r'<li><a href="[^"]*venues\.html#map"[^>]*>Map</a></li>', '', h, count=1)
    h = re.sub(r'(<h2>Areas and guides</h2><ul>)(?!<li><a href="[^"]*licensed-wedding-venues/)', lambda m: m.group(1) + f'<li><a href="{up}licensed-wedding-venues/index.html">Licensed venues in every county</a></li>', h, count=1)
    if h != h0: open(f, "w", encoding="utf-8").write(h)
print("licensed:", N, "venues", len(names), "counties", natk.most_common())
