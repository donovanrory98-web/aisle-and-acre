"""v5 "Love letters from Sussex" (2 Dec 2026): replace every drawn illustration with real,
licensed photography, and rebuild the homepage around it.

Photos:
- Venue photos are real photographs of the actual buildings from Geograph Britain and
  Ireland (CC BY-SA 2.0), credited on the page they appear on and on about.html#photographs.
  Served through Netlify Image CDN (see netlify.toml [images]).
- Mood photos (couples, tables, candles) are free Unsplash photos. They are never captioned
  or placed as a specific venue: they sit only on the homepage hero, collection covers for
  "something different", guide covers and section bands.
- Venues with no licensed photo yet get a "place card" (their name, set like wedding
  stationery) until the venue sends its own photographs.
Safe to re-run: works from the svg references, which it replaces, and from marked blocks."""
import glob, html, os, re
from urllib.parse import quote

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site")
def rd(p): return open(os.path.join(SITE, p), encoding="utf-8").read()
def wr(p, s): open(os.path.join(SITE, p), "w", encoding="utf-8").write(s)

# slug: (geograph path, photographer, geograph id, when, what the photo shows)
GEO = {
 "amberley-castle": ("06/50/51/6505132_1a8d1216.jpg", "N Chadwick", 6505132, "April 2019", "Amberley Castle"),
 "herstmonceux-castle": ("08/26/63/8266335_0acf5b6a.jpg", "Richard Rogerson", 8266335, "March 2026", "Herstmonceux Castle"),
 "michelham-priory": ("08/32/66/8326655_d34cd931.jpg", "Ian Capper", 8326655, "May 2026", "Michelham Priory"),
 "cowdray": ("04/64/83/4648360_997410bc.jpg", "Rob Farrow", 4648360, "August 2015", "The gatehouse at Cowdray"),
 "firle-place": ("02/75/33/2753397_4146e426.jpg", "Simon Carey", 2753397, "January 2012", "The Old Riding School at Firle Place"),
 "bolney-wine-estate": ("04/14/82/4148206_58fc0744.jpg", "Simon Carey", 4148206, "August 2014", "The vines at Bolney Wine Estate"),
 "long-furlong-barn": ("03/56/81/3568194_575a2837.jpg", "Simon Carey", 3568194, "July 2013", "Long Furlong Barn"),
 "horsted-place": ("01/48/09/1480987_155c59d7.jpg", "Richard Dorrell", 1480987, "December 2003", "The guest lounge at Horsted Place"),
}
# key: (unsplash photo id, photographer, what it shows)
UNS = {
 "confetti": ("1723373457096-54329042b2b5", "Ben Atkins", "Confetti as a couple walk back down the aisle, at a Hampshire wedding"),
 "couple": ("1628702099227-7fa4ae674f50", "Frans Daniels", "A bride and groom at an English wedding"),
 "bouquet": ("1628701293258-c2b03a64e2f5", "Frans Daniels", "A bride holding her bouquet"),
 "wellies": ("1523437254500-98c0433fec6e", "The HK Photo Company", "Wedding wellies"),
 "candles": ("1695641738244-25e5355e9a42", "Benjamin Brunner", "Candles on a dinner table"),
 "tables": ("1762765685348-4bced247d12c", "Adrien Olichon", "Long tables laid under a vaulted ceiling"),
 "bridge": ("1430806746135-4c9775bfea07", "Scott Webb", "A couple on a wooden footbridge"),
 "hills": ("1761474909188-ee209bfcfe60", "T (tanyabarrow)", "Rolling green hills under a cloudy sky"),
}
GEO_LIC = "https://creativecommons.org/licenses/by-sa/2.0/"

def geo_url(path, w): return "/.netlify/images?url=" + quote("https://s0.geograph.org.uk/geophotos/" + path, safe="") + f"&amp;w={w}&amp;q=76"
def uns_url(pid, w, h=None): return f"https://images.unsplash.com/photo-{pid}?auto=format&amp;fit=crop&amp;w={w}" + (f"&amp;h={h}" if h else "") + "&amp;q=72"
def geo_img(slug, alt="", extra=' loading="lazy" decoding="async"', sizes="(max-width: 700px) 100vw, 400px"):
    p = GEO[slug][0]
    return (f'<img src="{geo_url(p, 800)}" srcset="{geo_url(p, 480)} 480w, {geo_url(p, 800)} 800w" sizes="{sizes}" '
            f'alt="{html.escape(alt)}" width="800" height="600"{extra}>')
def uns_img(key, alt="", extra=' loading="lazy" decoding="async"', sizes="(max-width: 700px) 100vw, 400px", ratio=None):
    pid = UNS[key][0]
    h = (lambda w: int(w * ratio)) if ratio else (lambda w: None)
    return (f'<img src="{uns_url(pid, 1000, h(1000))}" srcset="{uns_url(pid, 600, h(600))} 600w, {uns_url(pid, 1000, h(1000))} 1000w, {uns_url(pid, 1600, h(1600))} 1600w" '
            f'sizes="{sizes}" alt="{html.escape(alt)}" width="1000" height="{int(1000 * (ratio or .75))}"{extra}>')

# venue facts for place cards
VEN = {}
for p in glob.glob(SITE + "/venues/*.html"):
    h = open(p, encoding="utf-8").read(); s = os.path.basename(p)[:-5]
    name = html.unescape(re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S).group(1)).strip()
    eb = re.search(r'<p class="eyebrow">([^<]*)</p>', h)
    parts = [x.strip() for x in html.unescape(eb.group(1)).split("·")] if eb else []
    VEN[s] = {"name": name, "kind": parts[0] if parts else "", "place": parts[1] if len(parts) > 1 else "", "county": parts[2] if len(parts) > 2 else ""}

def placecard(s):
    v = VEN[s]
    return (f'<span class="placecard" role="img" aria-label="{html.escape(v["name"])}, {html.escape(v["place"])}">'
            f'<b>{html.escape(v["name"])}</b><i>{html.escape(v["place"])}</i></span>')

COVERS = {  # cover/guide svg -> photo
 "cover-barn": ("geo", "long-furlong-barn"), "cover-house": ("geo", "firle-place"), "cover-vineyard": ("geo", "bolney-wine-estate"),
 "cover-castle": ("geo", "herstmonceux-castle"), "cover-different": ("uns", "wellies"), "cover-hotel": ("geo", "horsted-place"),
 "cover-west-sussex": ("geo", "amberley-castle"), "cover-east-sussex": ("geo", "michelham-priory"),
 "guide-questions-to-ask-a-wedding-venue": ("uns", "bouquet"), "guide-sussex-wedding-venues-with-accommodation": ("uns", "tables"),
 "guide-licensed-wedding-venues-sussex": ("uns", "bridge"), "guide-exclusive-use-wedding-venues-sussex": ("geo", "cowdray"),
}

def swap_img(m):
    pre, key, attrs = m.group(1), m.group(2), m.group(3)
    r = _swap(key, attrs)
    return r.replace("<img ", "<img" + pre + " ", 1) if pre and r.startswith("<img ") else r
def _swap(key, attrs):
    lazy = ' loading="lazy" decoding="async"' if "lazy" in attrs else ""
    if "fetchpriority" in attrs: lazy = ' fetchpriority="high"'
    alt = re.search(r'alt="([^"]*)"', attrs); alt = html.unescape(alt.group(1)) if alt else ""
    if key in COVERS:
        kind, ref = COVERS[key]
        return geo_img(ref, "", lazy) if kind == "geo" else uns_img(ref, "", lazy)
    if key in GEO:
        if alt.startswith("Illustrated view of"): alt = f"{GEO[key][4]}, photographed in {GEO[key][3]}"
        return geo_img(key, alt, lazy, "(max-width: 960px) 100vw, 600px" if "fetchpriority" in attrs else "(max-width: 700px) 100vw, 400px")
    if key in VEN:
        return placecard(key)
    return None

def credit_geo(s):
    p, who, gid, when, what = GEO[s]
    return (f'{html.escape(what)}, {when}. Photo © <a href="https://www.geograph.org.uk/photo/{gid}" rel="noopener">{html.escape(who)}</a>, '
            f'<a href="{GEO_LIC}" rel="license noopener">CC BY-SA 2.0</a>')

FONT_FACES = ("@font-face{font-family:'Cormorant Garamond';src:url(fonts/cormorant-500.woff2) format('woff2');font-weight:500;font-style:normal;font-display:swap}\n"
              "@font-face{font-family:'Cormorant Garamond';src:url(fonts/cormorant-500-italic.woff2) format('woff2');font-weight:500;font-style:italic;font-display:swap}\n"
              "@font-face{font-family:'Cormorant Garamond';src:url(fonts/cormorant-600.woff2) format('woff2');font-weight:600;font-style:normal;font-display:swap}\n")

pages = [os.path.relpath(p, SITE) for p in glob.glob(SITE + "/**/*.html", recursive=True)]
for page in pages:
    h = rd(page); o = h
    up = "../" * page.count("/")
    # preloads of the old svgs and the old display font
    h = re.sub(r'<link rel="preload" href="[^"]*assets/img/[^"]*\.svg" as="image"[^>]*>\n?', "", h)
    h = re.sub(r'<link rel="preload" href="[^"]*fonts/gloock\.woff2"[^>]*>\n?',
               f'<link rel="preload" href="{up}assets/fonts/cormorant-500.woff2" as="font" type="font/woff2" crossorigin>\n', h)
    h = h.replace('<meta name="theme-color" content="#0F1A1D">', '<meta name="theme-color" content="#FBF7F4">')
    # every svg illustration -> photo or place card
    h = re.sub(r'<img((?: [a-z-]+="[^"]*")*?) src="(?:\.\./)*assets/img/([a-z0-9-]+)\.svg"([^>]*)>', lambda m: swap_img(m) or m.group(0), h)
    # venue page figure captions
    if page.startswith("venues/"):
        s = page[7:-5]
        cap = credit_geo(s) if s in GEO else f"Photographs from {html.escape(VEN[s]['name'])} to follow."
        h = re.sub(r'(<figure class="v-art[^"]*">.*?<figcaption>).*?(</figcaption>)', lambda m: m.group(1) + cap + m.group(2), h, count=1, flags=re.S)
        if s not in GEO: h = h.replace('<figure class="v-art">', '<figure class="v-art v-art-card">', 1)
    # footer: photo credits link
    if "Photograph credits" not in h:
        h = h.replace('<span>Venue details checked', f'<a href="{up}about.html#photographs">Photograph credits</a><span>Venue details checked', 1)
    if h != o: wr(page, h)

# ---------- homepage ----------
h = rd("index.html")
def section(start_pat, end_marker, s):
    i = s.find(start_pat); j = s.find(end_marker, i)
    assert i >= 0 and j > i, start_pat
    return i, j + len(end_marker)

form = re.search(r'<form class="search".*?</form>', h, re.S).group(0)
hero = (f'<section class="hero-photo" aria-labelledby="hero-title">\n'
        f'{uns_img("confetti", UNS["confetti"][2], " fetchpriority=\"high\"", "100vw")}\n'
        f'<div class="wrap hp-copy">\n<h1 id="hero-title">Somewhere in Sussex is the place you\'ll say yes all over again.</h1>\n'
        f'<p>Barns on the edge of the Downs, country houses in their own parkland, a moated castle and vineyards that roll toward the sea. Twenty-six Sussex wedding venues, every detail taken from the venue itself.</p>\n</div>\n'
        f'<p class="hp-credit">Photograph by {UNS["confetti"][1]} on Unsplash</p>\n</section>\n'
        f'<div class="wrap search-wrap">{form}</div>\n')
letter = ('<section class="wrap letter" aria-label="A note from Aisle and Acre">\n'
          '<p class="letter-hello">Congratulations, and hello.</p>\n'
          '<p>Where you marry is usually the first big decision, and the one everything else waits on. Most venue sites give you the beautiful pictures and leave out what you need to know: how many guests fit, whether you can legally marry there, when the music stops, and whether anyone can stay the night.</p>\n'
          '<p>We read each venue\'s own words, note the day we checked, and tell you plainly what they haven\'t said yet, so your first phone call is a good one.</p>\n'
          '</section>\n')
counts = dict(re.findall(r'<span class="style-name">([^<]*)</span><span class="style-count">([^<]*)', h))
COLS = [("barn-wedding-venues-sussex.html", "cover-barn", "A barn in the countryside", counts.get("Barns", "")),
        ("country-house-wedding-venues-sussex.html", "cover-house", "A country house of your own", counts.get("Country houses", "")),
        ("castle-wedding-venues-sussex.html", "cover-castle", "Within old walls", counts.get("Castles &amp; historic", "")),
        ("vineyard-wedding-venues-sussex.html", "cover-vineyard", "Among the vines", counts.get("Vineyards", "")),
        ("hotel-wedding-venues-sussex.html", "cover-hotel", "Everyone under one roof", counts.get("Hotels", "")),
        ("unusual-wedding-venues-sussex.html", "cover-different", "Somewhere unexpected", counts.get("Something different", ""))]
def cover_img(key, sizes):
    kind, ref = COVERS[key]
    return geo_img(ref, "", ' loading="lazy" decoding="async"', sizes) if kind == "geo" else uns_img(ref, "", ' loading="lazy" decoding="async"', sizes)
cards = "".join(f'<a class="col-card{" col-lead" if i == 0 else ""}" href="{href}">{cover_img(key, "(max-width: 700px) 100vw, 50vw" if i == 0 else "(max-width: 700px) 50vw, 25vw")}'
                f'<span class="col-name">{name}</span><span class="col-sub">{n}</span></a>' for i, (href, key, name, n) in enumerate(COLS))
collections = ('<section class="wrap block" aria-labelledby="col-title"><div class="sec-head"><h2 id="col-title">What kind of day are you imagining?</h2>'
               '<a class="textlink" href="venues.html">See all 26 venues</a></div>\n'
               f'<div class="collections">{cards}</div></section>\n')
i, j = section('<section class="hero-night"', '<p class="wrap reg-note" data-register-summary hidden></p>', h) if '<section class="hero-night"' in h else (None, None)
if i is not None:
    reg = '<p class="wrap reg-note" data-register-summary hidden></p>'
    h = h[:i] + hero + letter + reg + h[j:]
    # drop the old "browse by style" block, put the collections in its place
    a = h.find('<section class="wrap block"><div class="sec-head"><div><p class="eyebrow">Browse by style</p>')
    b = h.find("</section>", a) + len("</section>")
    h = h[:a] + collections + h[b:]

# six to start with: the venues we have real photographs of
VC = {}
for m in re.finditer(r'<article class="vcard".*?</article>', rd("venues.html"), re.S):
    s = re.search(r'href="venues/([a-z0-9-]+)\.html"', m.group(0))
    if s: VC[s.group(1)] = m.group(0)
SIX = ["firle-place", "herstmonceux-castle", "long-furlong-barn", "amberley-castle", "michelham-priory", "bolney-wine-estate"]
grid = "".join(VC[s] for s in SIX if s in VC)
h = re.sub(r'(<section class="wrap block"><div class="sec-head">)<div><p class="eyebrow">Start here</p><h2>Six Sussex venues worth a first look</h2></div>(.*?<div class="grid">).*?(</div></section>)',
           lambda m: m.group(1) + '<h2>Six places to begin</h2>' + m.group(2) + grid + m.group(3), h, count=1, flags=re.S)

winter = ('<!-- v5winter --><section class="band band-winter" aria-labelledby="winter-title">'
          + uns_img("candles", "", ' loading="lazy" decoding="async"', "100vw") +
          '<div class="wrap band-in"><div class="band-copy"><h2 id="winter-title">A winter wedding, by candlelight</h2>'
          '<p>Short days, long tables and the whole party gathered in from the cold. Twelve of the venues we list can hold the ceremony, dinner and dancing under one roof.</p>'
          '<a class="btn light" href="guides/winter-wedding-venues-sussex.html">Winter wedding venues in Sussex</a></div></div>'
          f'<p class="band-credit">Photograph by {UNS["candles"][1]} on Unsplash</p></section><!-- /v5winter -->\n')
h = re.sub(r"<!-- v5winter -->.*?<!-- /v5winter -->\n?", "", h, flags=re.S)
k = h.find('<section class="wrap block map-section"')
h = h[:k] + winter + h[k:]

promise_old = re.search(r'<section class="promise">.*?</section>', h, re.S)
if promise_old:
    promise = ('<section class="wrap block promise-photo" aria-labelledby="promise-title"><figure>'
               + uns_img("bridge", UNS["bridge"][2], ' loading="lazy" decoding="async"', "(max-width: 860px) 100vw, 45vw", ratio=1.2) +
               f'<figcaption>Photograph by {UNS["bridge"][1]} on Unsplash</figcaption></figure>'
               '<div class="pp-copy"><h2 id="promise-title">A guide that shows its working</h2><ul>'
               "<li><b>In the venue's own words</b><span>Capacities, licences, catering rules and rooms come from each venue's website or brochure, with the source linked and the date we read it.</span></li>"
               "<li><b>The gaps, flagged</b><span>Where a venue doesn't say, we tell you, and turn it into a question for your first call.</span></li>"
               "<li><b>A shortlist without signing up</b><span>Save the places you love and compare them side by side. No account, no spam.</span></li>"
               '</ul><a class="textlink" href="about.html">How we check venues</a></div></section>')
    h = h[:promise_old.start()] + promise + h[promise_old.end():]
# quieter section heads: no eyebrow labels on the homepage
h = re.sub(r'<div class="sec-head"><div><p class="eyebrow">[^<]*</p>(<h2>.*?</h2>)</div>', r'<div class="sec-head">\1', h)
h = h.replace("<title>Sussex Wedding Venues, Checked at the Source | Aisle &amp; Acre</title>", "<title>Sussex Wedding Venues: Barns, Country Houses, Castles &amp; Vineyards | Aisle &amp; Acre</title>")
wr("index.html", h)

# ---------- about: photograph credits ----------
a = rd("about.html")
a = re.sub(r'<!-- v5credits -->.*?<!-- /v5credits -->', "", a, flags=re.S)
lis = "".join(f"<li>{credit_geo(s)}.</li>" for s in GEO)
lis += "".join(f'<li>{html.escape(what)}: photograph by {html.escape(who)} on <a href="https://unsplash.com/photos/{pid}" rel="noopener">Unsplash</a> (Unsplash Licence). Not taken at a venue we list.</li>'
               for pid, who, what in UNS.values())
credits = ('<!-- v5credits --><section class="wrap block narrow" id="photographs"><h2>Photographs</h2>'
           "<p>Photographs of the venues are real photographs of those buildings from Geograph Britain and Ireland, shared under a Creative Commons licence, and dated so you know how recent they are. "
           "Other photographs on the site set the mood and were not taken at any venue we list. When a venue sends us its own photographs, they replace these.</p>"
           f'<ul class="dots">{lis}</ul></section><!-- /v5credits -->')
a = a.replace("</main>", credits + "\n</main>", 1)
wr("about.html", a)

# ---------- css ----------
css = rd("assets/site.css")
css = re.sub(r"/\* ===== v5.*", "", css, flags=re.S)
css += "/* ===== v5 \"Love letters from Sussex\" (2 Dec 2026): photo-led, real photography, stationery type ===== */\n" + FONT_FACES + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "v5.css"), encoding="utf-8").read()
wr("assets/site.css", css)
print("v5 built:", len(GEO), "venue photos,", len(VEN) - len(GEO), "place cards")
