"""Draws the map pictures for Aisle & Acre and writes data/pictures.json, which tools/pictures.py reads on every deploy.

    pip install --break-system-packages pillow numpy opencv-python-headless cairocffi pyproj
    python3 tools/maps.py                    redraw every page whose list of venues has changed
    python3 tools/maps.py venues/gote-barn   redraw only these pages
    python3 tools/maps.py --all              redraw everything

The Sussex venues come from data/venue_places.json (add a new venue there: name, type, area, where, National Grid e and nn).
The county pages come from the government's list in data/official/approved_venues.json. Hills, towns and rivers are Ordnance Survey open data."""
import hashlib, html, json, math, os, re, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); SITE = os.path.join(ROOT, "site")
sys.path.insert(0, os.path.join(HERE, "carto"))
from carto import *

ST = {"sea": "#DFE8E8", "shore": [(13, "#E5EDEC"), (8, "#ECF2F0"), (3.6, "#F4F7F5")],
      "ramp": [(0, "#FCF5F0"), (35, "#F9EEE7"), (90, "#F3E1D7"), (170, "#EAD0C5"), (300, "#DDBDB1"), (600, "#CBA89D"), (1000, "#C9ABA2")],
      "relief": .8, "shadow": "#7a4650", "glow": 40, "coast": "#B79A98", "river": "#B7CBD0", "edge": "#7A2C3A", "wash": "#FBF7F4",
      "paper": "#FFFFFF", "halo": "#FDF6F2", "town": "#5B4A4F", "town2": "#8D7A7E", "ink": "#3A2229", "sub": "#6A565B", "title": "#7A2C3A",
      "pin": "#A33B55", "pinline": "#FFFFFF", "rail": "#4F6470",
      "f_town": ("figtree-600", "figtree-500"), "f_pin": "corm6", "f_num": "figtree-700", "f_title": "corm6", "f_sub": "figtree-500"}
CRED = "aisleandacre.co.uk. Contains OS data © Crown copyright 2026"
DESK, PHONE, SHARE = (1440, 760, 1.27), (800, 820, 2.1), (1200, 675, 1.62)
TYPE = {"barn": "#963F50", "castle": "#3E5B78", "hotel": "#A8701F", "house": "#46624F", "vineyard": "#6B4E8A", "different": "#7C7068"}
COL = {"Barns, farms and mills": "#963F50", "Castles, abbeys and historic sites": "#3E5B78", "Hotels, inns and resorts": "#A8701F", "Country houses, halls and estates": "#46624F", "Vineyards, breweries and distilleries": "#6B4E8A"}
SUSSEX = ["West Sussex", "East Sussex"]
slug = lambda t: re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


# guides whose map shows the venues in one particular list on the page
SECTION = {"/guides/exclusive-use-wedding-venues-sussex": ("What each venue means by it", "{} venues that offer it"),
           "/guides/sussex-wedding-venues-with-accommodation": ("All \\d+ venues with somewhere to stay", "{} Sussex venues"),
           "/guides/licensed-wedding-venues-sussex": ("The \\d+ venues that hold civil ceremonies", "{} Sussex venues we compare"),
           "/guides/winter-wedding-venues-sussex": ("Every venue with an indoor ceremony space", "{} with an indoor ceremony space"),
           "/guides/questions-to-ask-a-wedding-venue": ("What Sussex venues already tell you", None)}


def page_file(u):
    p = re.sub(r"\.html$", "", u.strip("/"))
    for q in ([p + ".html", p + "/index.html"] if p else ["index.html"]):
        if os.path.isfile(os.path.join(SITE, q)): return os.path.join(SITE, q)


def register():
    """The official list, with the same names and types the county pages use."""
    src = open(os.path.join(ROOT, "tools", "build_licensed.py"), encoding="utf-8").read(); ns = {}
    exec("import re\n" + src[src.index("SMALL = "):src.index("COL = ")], ns)
    A = json.load(open(os.path.join(ROOT, "data/official/approved_venues.json"), encoding="utf-8")); C = {}
    for r in A["rows"]:
        if not r[5]: continue
        e, n = en(r[5], r[6]); C.setdefault(r[3], []).append({"n": ns["name"](r[0]), "k": ns["kind"](r[0].upper()), "t": ns["town"](r[1]), "e": e, "nn": n})
    return C


def frame(kind, box, room=None, W=None, H=None):
    w, h, u = {"desk": DESK, "phone": PHONE, "share": SHARE, "card": (800, 600, 1.9)}[kind]
    return Map(box, W or w, H or h, ST, u, room or (.05, .06, .05, .07)).base()


def out_name(kind, key):
    return {"desk": f"assets/maps/{key}-map.webp", "phone": f"assets/maps/{key}-map-phone.webp", "share": f"assets/share/{key}.jpg", "card": f"assets/maps/{key}-map-card.webp"}[kind]


def finish(M, kind, key, plate=None, sc="br"):
    M.draw_pins()
    if plate: M.title(*plate[:2], plate[2], sb=37, ss=15)
    M.scalebar(sc); M.credit(CRED); f = out_name(kind, key)
    M.save(os.path.join(SITE, f), {"desk": 74, "phone": 71, "share": 76, "card": 74}[kind]); return f


def plate_for(M, T, sub, prefer=("bl", "tl", "tr", "br")):
    w, h = M.plate_size(T, sub, sb=37, ss=15); cn = M.best_corner(w, h, prefer); M.title(T, sub, cn, sb=37, ss=15, reserve_only=True); return T, sub, cn


def county_page(job):
    """Every approved venue in a county, one coloured dot each, with the towns and a few of the best-known names."""
    u, key, c, V, T, sub = job; out = {"kind": "county", "county": c, "n": len(V)}; rings = county(c); nat = None
    for kind in ("desk", "phone", "share"):
        M = frame(kind, poly_bbox(rings)).rivers(.9).focus(rings, .55, 1.6)
        r = 5.0 if len(V) < 130 else 4.2 if len(V) < 260 else 3.7
        if c in ("London", "Bristol", "Tyne and Wear", "Merseyside", "Greater Manchester", "West Midlands"): r += .5
        order = sorted(V, key=lambda v: v["k"] in COL); R0 = r * (.92 if kind == "phone" else 1)
        M.place_pins([dict(v, c=COL.get(v["k"], "#8A7F78")) for v in order], r=R0, numbered=False); M.under(); M.busy = []
        pl = plate_for(M, T, sub) if kind == "share" else None
        sc = "bl" if pl and pl[2] == "br" else "br"; M.scalebar(sc, reserve_only=True)
        M.towns(want=9 if kind == "desk" else 7, area=rings, kinds="CT", minbig=30000 if c != "London" else 0)
        items, pos = M._pins[:2]
        for x, y in pos: M.take((x - R0 * M.u, y - R0 * M.u, x + R0 * M.u, y + R0 * M.u))
        if kind != "share":
            ok = lambda n: 6 < len(n) < 25 and not re.search(r"church|chapel|hall$|hotel|inn$|\(|&", n, re.I)
            for want, pat in ((9, r"castle|abbey|palace|priory"), (5, r"vineyard|winery|wine estate"), (9, r"barn|mill$|farm$|oast")):
                g = [i for i, v in enumerate(items) if re.search(pat, v["n"], re.I) and ok(v["n"])]
                M.name_pins(size=15.5 if kind == "desk" else 14, only=set(g[:want if kind == "desk" else 3]), tries=20)
        M.towns(want=8 if kind == "desk" else 3, area=rings); M.towns(want=7 if kind == "desk" else 3, faint=True, minbig=26000)
        out[kind] = finish(M, kind, key, pl, sc)
    return u, out


def nation(job):
    u, key, V, T, sub = job; out = {"kind": "nation", "n": len(V)}
    for kind in ("desk", "phone", "share"):
        W, H = (1440, 900) if kind == "desk" else (800, 1000) if kind == "phone" else (None, None)
        M = frame(kind, poly_bbox(county(*Data.get("county"))), (.04, .02, .04, .03) if kind != "share" else (.36, .02, .02, .03), W, H).edges(list(Data.get("county").values()), .6, .3)
        order = sorted(V, key=lambda v: v["k"] in COL)
        M.place_pins([dict(v, c=COL.get(v["k"], "#8A7F78")) for v in order], r=2.15 if kind != "phone" else 1.7, numbered=False); M.busy = []
        M.scalebar("br", reserve_only=True)
        items, pos, R, d, f, nb = M._pins
        M.dots(items, pos, R)
        pl = None
        if kind == "share": pl = (T, sub, "tl"); M.title(T, sub, "tl", sb=37, ss=15, reserve_only=True)
        M._pins = ([], [], 0, {}, None, False)
        M.towns(want=17 if kind == "desk" else 11, kinds="C", sizes=(13, 11, 10))
        out[kind] = finish(M, kind, key, pl)
    return u, out


def group(job):
    """A page that compares several of our Sussex venues."""
    u, key, P, T, sub, area = job[:6]; out = {"kind": "group", "before": job[6] if len(job) > 6 else None, "links": [["/venues/" + p["s"], p["n"]] for p in P], "numbered": True}; rings = county(*area)
    for kind in ("desk", "phone", "share"):
        wide = area == SUSSEX
        M = frame(kind, poly_bbox(rings), (.03, .05, .03, .06) if kind == "desk" else (.02, .05, .02, .1) if kind == "phone" else None, *((1440, 700) if kind == "desk" and wide else (800, 620) if kind == "phone" and wide else (None, None))).rivers(1).focus(rings, .5, 1.5)
        out[kind + "_pins"] = M.place_pins([dict(p, num=i + 1, c=TYPE[p["type"]]) for i, p in enumerate(P)], r=10.5 if len(P) < 18 else 9.4)
        pl = plate_for(M, T, sub) if kind == "share" else None
        sc = "bl" if pl and pl[2] == "br" else "br"; M.scalebar(sc, reserve_only=True)
        M.towns(want=6 if kind == "desk" else 4, area=rings)
        if kind == "desk" or len(P) <= 8: M.name_pins(size=17.5 if kind == "desk" else 15.5)
        M.towns(want=9 if kind == "desk" else 4, area=rings); M.towns(want=6 if kind == "desk" else 2, faint=True)
        out[kind] = finish(M, kind, key, pl, sc)
    return u, out


def single(job):
    u, key, me, others = job; out = {"kind": "single", "n": me["n"], "where": me["where"]}
    for kind, wide in (("desk", 46000), ("phone", 30000), ("share", 42000), ("card", 27000)):
        W, H = (1200, 640) if kind == "desk" else (800, 720) if kind == "phone" else (800, 600) if kind == "card" else (1200, 675)
        asp = H / W; M = frame(kind, (me["e"] - wide / 2, me["nn"] - wide * asp / 2, me["e"] + wide / 2, me["nn"] + wide * asp / 2), (0, 0, 0, 0), W, H)
        if kind == "desk": M.u = 1.5
        M.rivers(1.3).edges(list(Data.get("county").values()), .9, .4)
        k = M.u; x, y = M.xy(me["e"], me["nn"]); R = 15 * k; col = TYPE[me["type"]]
        M.take((x - R, y - R * 2.5, x + R, y + 4 * k)); pl = None
        if kind == "share":
            pl = (me["n"], me["where"], "bl"); M.title(*pl[:2], "bl", sb=37, ss=15, reserve_only=True)
        if kind != "card": M.scalebar("br", reserve_only=True)
        f = font("corm6", (25 if kind != "card" else 27) * k); w, h, b = M.size(me["n"], f); spot = None
        for tx, ty in ((x + R + 6 * k, y - R * 1.5 - h / 2), (x - R - 6 * k - w, y - R * 1.5 - h / 2), (x - w / 2, y + 9 * k), (x - w / 2, y - R * 2.6 - h - 6 * k)):
            B = (tx - 3 * k, ty - 3 * k, tx + w + 3 * k, ty + h + 3 * k)
            if M.free(B): M.take(B); spot = (tx, ty); break
        sel = []
        for o in sorted(others, key=lambda o: math.hypot(o["e"] - me["e"], o["nn"] - me["nn"])):
            px, py = M.xy(o["e"], o["nn"]); q = 8 * k
            if len(sel) < (9 if kind == "desk" else 5) and M.free((px - q, py - q, px + q, py + q)): sel.append(o)
        if kind == "card": sel = []
        out[kind + "_pins"] = M.place_pins([dict(o, c=TYPE[o["type"]]) for o in sel], r=5.4, numbered=False); out[kind + "_links"] = [["/venues/" + o["s"], o["n"]] for o in sel]
        M.towns(want=4); M.name_pins(size=16.5); M.towns(want=6 if kind == "desk" else 4); M.towns(want=10 if kind == "desk" else 5, kinds="V", faint=True, minbig=7000); M.draw_pins()
        M.pin(x, y, R, col)
        if spot: M.text(spot[0], spot[1], me["n"], f, ST["title"], ST["halo"], 3 * k, b)
        if pl: M.title(*pl[:2], "bl", sb=37, ss=15)
        if kind != "card": M.scalebar("br")
        M.credit(CRED); f2 = out_name(kind, key); M.save(os.path.join(SITE, f2), {"desk": 74, "phone": 71, "share": 76, "card": 74}[kind]); out[kind] = f2
    return u, out


def plain(job):
    """A share picture only: the county, its towns and the page's title."""
    u, key, area, T, sub, P = job; rings = county(*area) if area else county(*Data.get("county")); out = {"kind": "plain"}
    M = frame("share", poly_bbox(rings), None if area else (.36, .02, .02, .03)).rivers(.9 if area else .5)
    if area: M.focus(rings, .5, 1.6)
    else: M.edges(list(Data.get("county").values()), .6, .35)
    M.place_pins([dict(p, c=TYPE[p["type"]]) for p in P], r=5.6, numbered=False); pl = plate_for(M, T, sub, ("bl", "tl", "tr", "br") if area else ("tl",)); sc = "bl" if pl[2] == "br" else "br"
    M.scalebar(sc, reserve_only=True); M.towns(want=9, area=rings, kinds="CT" if area else "C"); M.towns(want=5, faint=True, minbig=30000); out["share"] = finish(M, "share", key, pl, sc)
    return u, out


FN = {"county": county_page, "nation": nation, "group": group, "single": single, "plain": plain}


def jobs():
    V = json.load(open(os.path.join(ROOT, "data/venue_places.json"), encoding="utf-8")); V = {s: dict(v, s=s) for s, v in V.items()}; J = []
    sm = open(os.path.join(SITE, "sitemap.xml"), encoding="utf-8").read(); REG = register()
    for u in [re.sub(r"\.html$", "", x.replace("https://www.aisleandacre.co.uk", "")) for x in re.findall("<loc>([^<]+)", sm)]:
        f = page_file(u)
        if not f: continue
        if u.endswith("/index"): u = u[:-5]
        t = open(f, encoding="utf-8").read(); H = html.unescape(re.sub("<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S).group(1))).strip(); H = re.sub(r"\s+", " ", H); m = t[t.find("<main"):t.find("</main>")]
        key = slug(u) or "sussex-wedding-venues"
        if u.startswith("/licensed-wedding-venues/") and u != "/licensed-wedding-venues/":
            c = next((c for c in REG if slug(c) == u.split("/")[-1]), None)
            if c: J.append(("county", (u, key, c, REG[c], H.replace("Licensed wedding", "Wedding"), f"{len(REG[c])} places to marry")))
        elif u == "/licensed-wedding-venues/": J.append(("nation", (u, "licensed-wedding-venues-england-and-wales", [v for g in REG.values() for v in g], "Licensed wedding venues", f"{sum(map(len, REG.values())):,} in England and Wales")))
        elif u.startswith("/venues/"):
            s = u.split("/")[-1]
            if s in V: J.append(("single", (u, key.replace("venues-", "", 1), V[s], [v for k, v in V.items() if k != s])))
        else:
            L = [s for s in dict.fromkeys(re.findall(r'href="(?:\.\./|/)?venues/([a-z0-9-]+)(?:\.html)?"', re.split(r"<h2>(?:Keep browsing|More guides)", m)[0])) if s in V]
            sec = SECTION.get(u); found = None
            if sec:
                x = re.search(r"<h2[^>]*>" + sec[0] + r"</h2>(.*?)(?=<h2|$)", m, re.S)
                if x: L = [s for s in dict.fromkeys(re.findall(r'venues/([a-z0-9-]+)(?:\.html)?"', x.group(1))) if s in V]; found = re.sub("<[^>]+>", "", re.search(r"<h2[^>]*>" + sec[0] + "</h2>", m).group(0))
                if u == "/guides/winter-wedding-venues-sussex": L = list(dict.fromkeys([s for s in re.findall(r'venues/([a-z0-9-]+)(?:\.html)?"', m[m.find("<h2"):m.find("<h2>Somewhere to stay")]) if s in V]))
                if not sec[1]: L = []
            area = ["West Sussex"] if "west-sussex" in u else ["East Sussex"] if "east-sussex" in u else SUSSEX
            if u in ("/", "/venues"): J.append(("group", (u, key, list(V.values()), "Sussex wedding venues", f"{len(V)} places, checked one by one", SUSSEX)))
            elif len(L) >= 2 and (u.startswith("/guides/") or "-wedding-venues-" in u or "wedding-venues-" in u) and u not in ("/guides/just-engaged", "/guides/"):
                T = H if len(H) < 40 else re.sub(r" (you|before|should).*$", "", H); T = {"/guides/which-sussex-wedding-venue": "Which Sussex venue?", "/guides/questions-to-ask-a-wedding-venue": "28 questions to ask", "/guides/sussex-wedding-venues-with-accommodation": "Venues with rooms on site", "/guides/licensed-wedding-venues-sussex": "Licensed for ceremonies"}.get(u, T)
                J.append(("group", (u, key, [V[s] for s in L], T, sec[1].format(len(L)) if sec else f"{len(L)} Sussex venues" if area == SUSSEX else f"{len(L)} venues", area, found)))
            elif u.startswith("/open-days"):
                q = u.split("/")[-1]; a = SUSSEX if q == "sussex" else [c for c in REG if slug(c) == q] or None
                J.append(("plain", (u, key, a, H.replace(" and open days", "") if a else "Wedding fairs and open days", "and venue open days" if a else "Dates from the venues themselves", [])))
            else:
                T = {"/about": "How we check venues", "/for-venues": "List your venue", "/privacy": "Privacy notice", "/guides/just-engaged": "Just engaged?", "/guides/": "Wedding planning guides", "/guides/questions-to-ask-a-wedding-venue": "28 questions to ask", "/terms": "Terms of use"}.get(u, H[:34])
                J.append(("plain", (u, key, SUSSEX, T, "Aisle & Acre, Sussex", list(V.values()))))
    return J


sig = lambda j: hashlib.md5(json.dumps([j[0]] + [x if j[0] != "single" or not isinstance(x, list) else 0 for x in j[1]], default=str, sort_keys=True).encode()).hexdigest()[:12]


def run(j):
    try: return FN[j[0]](j[1]) + (sig(j),)
    except Exception:
        import traceback; traceback.print_exc(); return j[1][0], None, None


if __name__ == "__main__":
    a = sys.argv[1:]; J = jobs(); mf = os.path.join(ROOT, "data/pictures.json"); man = json.load(open(mf)) if os.path.exists(mf) else {}
    if "--all" not in a:
        pick = {x.strip("/") for x in a}
        J = [j for j in J if (j[1][0].strip("/") or "home") in pick] if pick else [j for j in J if man.get(j[1][0], {}).get("sig") != sig(j)]
    print(len(J), "pages to draw")
    with Pool(2) as p:
        for u, o, g in p.imap_unordered(run, J, chunksize=3):
            if o: o["sig"] = g; man[u] = o
    json.dump(man, open(mf, "w"), ensure_ascii=False, separators=(",", ":"), sort_keys=True); print("done", len(man))
