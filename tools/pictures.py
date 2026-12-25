"""Puts the map pictures on the pages, gives every page its own share picture and lists them in the sitemap.
Runs on every deploy after photos.py and before clean_urls.py. The repo keeps the plain pages. Safe to run twice.
Maps are drawn by tools/maps.py into site/assets/maps and site/assets/share, with their details in data/pictures.json."""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from picturelib import *
S = Site(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "https://www.aisleandacre.co.uk", "Aisle & Acre")
LEG = '<ul class="lvleg"><li><i style="background:#963F50"></i>Barns, farms and mills</li><li><i style="background:#3E5B78"></i>Castles, abbeys and historic sites</li><li><i style="background:#A8701F"></i>Hotels, inns and resorts</li><li><i style="background:#46624F"></i>Country houses, halls and estates</li><li><i style="background:#6B4E8A"></i>Vineyards, breweries and distilleries</li><li><i style="background:#8A7F78"></i>Everything else</li></ul>'
V = {u.split("/")[-1]: m for u, m in S.man.items() if m.get("kind") == "single"}
text = lambda x: re.sub(r"\s+", " ", html.unescape(TAG.sub("", x))).strip()


def cards(t):
    """A venue with no photograph gets a map of where it is, and every venue photo gets a description."""
    def one(x):
        b = x.group(0); q = re.search(r'href="(?:[^"]*/)?([a-z0-9-]+)(?:\.html)?"', b[b.find("<h3"):]); m = V.get(q.group(1)) if q else None
        if not m: return b
        if "placecard" in b:
            b = re.sub(r'<span class="placecard".*?</span>', f'<img src="/{m["card"]}" alt="Map showing {esc(m["n"])}, {esc(m["where"])}" width="800" height="600" loading="lazy" decoding="async">', b, count=1, flags=re.S)
        return re.sub(r'(<div class="vcard-img"><img\b[^>]*?)\salt=""', lambda y: f'{y.group(1)} alt="{esc(m["n"])}, {esc(m["where"])}"', b, count=1)
    return re.sub(r'<article class="vcard".*?</article>', one, t, flags=re.S)


key = lambda tag: (re.search(r"/\.netlify/images\?url=([^&\"]+)", tag) or [None, ""])[1]


def known():
    """What each photograph shows, taken from the venue page it belongs to."""
    K = {}
    for s in V:
        f = S.file("/venues/" + s)
        x = re.search(r'<figure class="v-art[^"]*">\s*(<img\b[^>]*>)', S.undo(open(f, encoding="utf-8").read())) if f else None
        if x and key(x.group(1)): a = re.search(r'alt="([^"]+)"', x.group(1)); K[key(x.group(1))] = a.group(1) if a else ""
    for s, p in json.load(open(os.path.join(S.root, "data/photos.json"), encoding="utf-8")).items():
        if isinstance(p, dict) and p.get("alt"): K.setdefault(f"/assets/photos/{s}.jpg", esc(p["alt"]))
    return {k: v for k, v in K.items() if v}


def page(u, t):
    t = re.sub(r'<img\b[^>]*\salt=""[^>]*>', lambda x: x.group(0).replace(' alt=""', f' alt="{KNOWN[key(x.group(0))]}"', 1) if key(x.group(0)) in KNOWN else x.group(0), t)
    m = S.man.get(u); H = text(re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S).group(1)); a = t.find("<main"); pic = alt = None; t = cards(t)
    if not m: return S.head(u, t, "/assets/share/sussex-wedding-venues.jpg", "Map of Sussex wedding venues")
    k = m["kind"]; share = "/" + m["share"]
    if k == "single":
        n, w = m["n"], m["where"]; near = names(m["desk_links"][:4]); alt = f"Map showing where {n} is, {w}, with other wedding venues nearby: {near}"
        f = S.figure(u, m, alt, f"{esc(n)}, {esc(w)}, and the wedding venues near it. Pick a dot to compare.")
        t = re.sub(r'(<section><h2>Where [^<]+ is</h2><p>.*?</p>)\s*<div class="map map-small".*?(</section>)', lambda x: x.group(1) + f + x.group(2), t, count=1, flags=re.S)
        if "<!--pic-->" not in t:                     # already swapped once: put it back in the same section
            t = re.sub(r'(<section><h2>Where [^<]+ is</h2><p>.*?</p>)', lambda x: x.group(1) + f, t, count=1, flags=re.S)
        t = re.sub(r'<figure class="v-art v-art-card">\s*<span class="placecard".*?</span>\s*</figure>', f'<figure class="v-art"><img src="/{m["card"]}" alt="Map showing {esc(n)}, {esc(w)}" width="800" height="600" fetchpriority="high"><figcaption>Where {esc(n)} is. {CREDIT}</figcaption></figure>', t, count=1, flags=re.S)
    elif k in ("county", "nation"):
        c = m.get("county", "England and Wales"); alt = f"Map of {m['n']:,} licensed wedding venues in {c}, coloured by type"
        cap = "Each dot is a place where you can legally marry, from the government's own list."
        t = re.sub(r'(<section class="wrap block )lvtop(">.*?)<figure>\s*<svg class="lvmap.*?</figure>\s*(</section>)', r"\1lvone\2\3", t, count=1, flags=re.S)
        i = t.find("</section>", t.find('class="wrap hub-head"')) + len("</section>")
        t = t[:i] + S.figure(u, m, alt, cap, True, extra=LEG, links=False, wrap=('<div class="wrap">', "</div>")) + t[i:]
    elif k == "group":
        alt = f"Map of Sussex showing {names(m['links'], 5)}"; cap = "Pick a number to open that venue."
        f = S.figure(u, m, alt, cap, key="Names on this map") if u not in ("/", "/venues") else ""
        if "-wedding-venues-" in u and not u.startswith("/guides/") or u.startswith("/wedding-venues-"):
            i = t.find("</section>", t.find('<div class="grid">', a)) + len("</section>"); w = f'<!--pic--><section class="wrap block"><h2>Where they are</h2><!--/pic-->{f}<!--pic--></section><!--/pic-->'
            t = t[:i] + w + t[i:]
        elif u.startswith("/guides/"):
            i = t.find("<h2>" + (m.get("before") or ""), a); i = i if i > 0 else t.find("<h2", a); t = t[:i] + f + t[i:]
    # share picture: a real photo of the place if it is big enough, else the map
    main = t[t.find("<main"):t.find("</main>")]
    if u == "/" and (S.size("/assets/photos/hero.jpg") or (0,))[0] >= 1200:
        pic = "/assets/photos/hero.jpg"; x = re.search(r'<img\b[^>]*hero\.jpg[^>]*>', main); y = re.search(r'alt="([^"]+)"', x.group(0)) if x else None; alt = html.unescape(y.group(1)) if y else "A Sussex wedding venue"
    elif k == "single" and (S.size(f"/assets/photos/v-{u.split('/')[-1]}.jpg") or (0,))[0] >= 1200:
        pic = f"/assets/photos/v-{u.split('/')[-1]}.jpg"; x = re.search(r'<figure class="v-art[^"]*"><img\b[^>]*alt="([^"]+)"', main); alt = html.unescape(x.group(1)) if x else m["n"]
    elif k == "plain": alt = f"Map: {H}"
    return S.head(u, t, pic or share, alt or H)


def main():
    global KNOWN
    n = 0; KNOWN = known()
    for loc in re.findall(r"<loc>([^<]+)</loc>", open(os.path.join(S.site, "sitemap.xml"), encoding="utf-8").read()):
        u = re.sub(r"/index$", "/", re.sub(r"\.html$", "", loc.replace(S.base, ""))) or "/"; f = S.file(u)
        if not f: continue
        t = page(u, S.undo(open(f, encoding="utf-8").read())); open(f, "w", encoding="utf-8").write(t); n += 1
    print(f"pictures: {n} pages, {S.sitemap()} different pictures in the sitemap")


if __name__ == "__main__": main()
