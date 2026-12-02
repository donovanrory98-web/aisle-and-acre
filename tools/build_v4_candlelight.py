"""v4 'Sussex by candlelight' (2 Dec 2026). Safe to re-run.
- New display face (Gloock) and palette on every page (CSS block appended to site.css).
- Homepage hero: the Sussex Downs at dusk in 3D, each venue a lit window (assets/hero3d.js),
  with a drawn fallback for phones and anything without WebGL; search sits in the hero.
- Seasonal band Dec to Feb (engagement season): links to the two new guides.
- New guides: winter & Christmas weddings in Sussex; just engaged: your first month.
  Every venue fact comes from the venue's own page on this site (already sourced and dated).
- Scroll-in reveals removed: content is always visible (one orchestrated moment: the hero).
"""
import glob, html, json, os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site")
def rd(p): return open(os.path.join(ROOT, p), encoding="utf-8").read()
def wr(p, s): open(os.path.join(ROOT, p), "w", encoding="utf-8").write(s)
TODAY = "2 December 2026"

# ---------- venue facts from the venue pages ----------
V = {}
for f in sorted(glob.glob(os.path.join(ROOT, "venues", "*.html"))):
    t = open(f, encoding="utf-8").read(); slug = os.path.basename(f)[:-5]
    dl = re.search(r"<dl>(.*?)</dl>", t, re.S).group(1)
    facts = {html.unescape(re.sub("<[^>]+>", "", k)).strip(): html.unescape(re.sub("<[^>]+>", "", v)).strip()
             for k, v in re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", dl, re.S)}
    V[slug] = {"name": html.unescape(re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S).group(1)).strip(), **facts}

# vcards (root-relative versions live on venues.html)
VC = {}
for m in re.finditer(r'(<article class="vcard".*?</article>)', rd("venues.html"), re.S):
    s = re.search(r'href="venues/([a-z0-9-]+)\.html"', m.group(1))
    if s: VC[s.group(1)] = m.group(1)
def card(slug, up="../"):
    c = VC.get(slug)
    if not c: return ""
    return re.sub(r'(href|src)="(?!https?:|#|\.\./)([^"]+)"', lambda m: f'{m.group(1)}="{up}{m.group(2)}"', c)

def indoor(slug):
    c = V[slug].get("Ceremony", "").lower()
    return any(w in c for w in ("indoors", "inside", "tithe barn", "panelled", "drawing room", "ceremony room", "great barn", "coach store", "sussex barn", "national suite"))
def rooms(slug):
    r = V[slug].get("Rooms", "").lower()
    return bool(r) and not r.startswith(("not stated", "none", "no rooms"))
IN = [s for s in V if indoor(s)]; RM = [s for s in V if rooms(s)]; BOTH = [s for s in IN if s in RM]

# ---------- page shell from an existing guide ----------
TPL = rd("guides/questions-to-ask-a-wedding-venue.html")
def page(path, title, desc, crumb, main, faq=None):
    h = TPL
    url = "https://www.aisleandacre.co.uk/" + path
    h = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)}</title>", h, flags=re.S)
    for prop in ('name="description"', 'property="og:description"'):
        h = re.sub(r'(<meta ' + re.escape(prop) + r' content=")[^"]*', lambda m: m.group(1) + html.escape(desc), h)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(title), h)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, h)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, h)
    graph = [{"@type": "Article", "headline": crumb, "dateModified": "2026-12-02", "inLanguage": "en-GB",
              "author": {"@type": "Organization", "name": "Aisle & Acre"}, "mainEntityOfPage": url},
             {"@type": "BreadcrumbList", "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://www.aisleandacre.co.uk/"},
                 {"@type": "ListItem", "position": 2, "name": "Guides", "item": "https://www.aisleandacre.co.uk/guides/index.html"},
                 {"@type": "ListItem", "position": 3, "name": crumb, "item": url}]}]
    if faq: graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("<", "\\u003c")
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">' + ld + "</script>", h, count=1, flags=re.S)
    a, b = h.find("<main"), h.find("</main>") + len("</main>")
    h = h[:a] + '<main id="main">\n' + main + "\n</main>" + h[b:]
    wr(path, h)

def grid(slugs): return '<div class="grid">' + "".join(card(s) for s in slugs) + "</div>"
def names(slugs): return ", ".join(V[s]["name"] for s in slugs)

# ---------- guide 1: winter & Christmas weddings ----------
w_faq = [
 ("Which Sussex wedding venues have an indoor ceremony room?",
  f"{len(IN)} of the venues we list say they have an indoor space for the ceremony, including {names(IN[:6])}. Each venue's page quotes what it says and when we checked."),
 ("Which have rooms on site for a winter wedding?",
  f"{len(RM)} have somewhere to stay on site, so nobody drives dark lanes after the party. {len(BOTH)} have both an indoor ceremony space and rooms: {names(BOTH)}."),
 ("Can you get married on Christmas Eve or Boxing Day?",
  "Registrars run the legal part of a civil ceremony, and their availability over Christmas and the bank holidays varies. Check with the West Sussex or East Sussex register office before you fall for a date."),
 ("What time does it get dark in Sussex in December?",
  "Around the shortest day the sun sets before 4pm, so most couples hold the ceremony around midday or early afternoon and plan photos for the hour before sunset."),
]
qs = ["Is every space we'd use heated, and is the heating included?", "Where do guests go between the ceremony and the meal if it's cold or wet?",
      "What time is sunset on our date, and when would you suggest the ceremony?", "Are the paths, car park and entrances lit after dark?",
      "Do you decorate for Christmas, and can we use or change what's there?", "Is a winter or off-peak date priced differently?",
      "Are there rooms nearby for guests, and do taxis run late out here?", "Will the registrar or our celebrant be available over the holidays?",
      "Can we have candles or an open fire, and are there any rules about them?", "What happens if snow or ice closes the roads?"]
main1 = f'''<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li><li><a href="index.html">Guides</a></li><li aria-current="page">Winter and Christmas weddings in Sussex</li></ol></nav></div>
<article class="wrap guide">
<header class="guide-head"><p class="eyebrow">Guide · updated {TODAY}</p><h1>Winter and Christmas weddings in Sussex</h1>
<p class="lede">Candlelight by four o'clock, frost on the Downs and a fire to come in to. A winter wedding asks different questions of a venue, so here are the Sussex venues that say they have an indoor ceremony space or rooms on site, and what to ask every one of them.</p></header>
<figure class="winter-art" aria-hidden="true"><svg viewBox="0 0 1200 520" preserveAspectRatio="xMidYMid slice"><defs><linearGradient id="wsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0E1A1E"/><stop offset=".7" stop-color="#213236"/><stop offset="1" stop-color="#3A4A47"/></linearGradient><radialGradient id="wglow"><stop offset="0" stop-color="#FFE2A8"/><stop offset=".35" stop-color="#E9B25F" stop-opacity=".55"/><stop offset="1" stop-color="#E9B25F" stop-opacity="0"/></radialGradient></defs><rect width="1200" height="520" fill="url(#wsky)"/><circle cx="930" cy="110" r="34" fill="#E8ECE6" opacity=".9"/><path d="M0 330 C180 270 330 300 470 262 C640 214 790 286 960 250 C1080 224 1150 244 1200 236 V520 H0Z" fill="#2E403C"/><path d="M0 330 C180 270 330 300 470 262 C560 238 640 244 700 252" fill="none" stroke="#D9DFDA" stroke-width="3" opacity=".55"/><path d="M0 400 C220 360 420 392 620 360 C820 330 1000 380 1200 350 V520 H0Z" fill="#1B2A28"/><g><rect x="520" y="300" width="170" height="92" fill="#141F1E"/><path d="M505 304 L605 236 L705 304Z" fill="#101918"/><rect x="548" y="326" width="22" height="30" fill="#FFD48A"/><rect x="590" y="326" width="22" height="30" fill="#FFD48A"/><rect x="632" y="326" width="22" height="30" fill="#FFD48A"/><circle cx="600" cy="342" r="120" fill="url(#wglow)" opacity=".7"/></g><g fill="#F2F4F0" opacity=".85"><circle cx="90" cy="60" r="2"/><circle cx="220" cy="140" r="1.6"/><circle cx="340" cy="80" r="2.2"/><circle cx="470" cy="170" r="1.5"/><circle cx="760" cy="60" r="1.8"/><circle cx="820" cy="180" r="2"/><circle cx="1060" cy="140" r="1.6"/><circle cx="1130" cy="60" r="2"/><circle cx="160" cy="230" r="1.4"/><circle cx="700" cy="120" r="1.4"/><circle cx="400" cy="230" r="1.8"/><circle cx="1000" cy="210" r="1.5"/></g></svg></figure>
<div class="prose">
<h2>Indoor ceremony and rooms on site: the winter shortlist</h2>
<p>These {len(BOTH)} venues say they have both an indoor space for the ceremony and somewhere to stay on site, which is the combination that makes a December or January wedding easy on everyone.</p>
</div>
{grid(BOTH)}
<div class="prose">
<h2>Every venue with an indoor ceremony space</h2>
<p>{len(IN)} of the {len(V)} Sussex venues we list describe an indoor space for the ceremony on their own website. Licences and room names are quoted on each venue's page with the date we checked.</p>
</div>
{grid([s for s in IN if s not in BOTH])}
<div class="prose">
<h2>Somewhere to stay on site</h2>
<p>Long nights and dark lanes make rooms on site worth more in winter. These venues also say they have accommodation for the couple or guests: {names([s for s in RM if s not in BOTH])}. See the full list in <a href="sussex-wedding-venues-with-accommodation.html">Sussex wedding venues with rooms on site</a>.</p>
<h2>Ten questions to ask about a winter wedding</h2>
<ol>{"".join(f"<li>{html.escape(q)}</li>" for q in qs)}</ol>
<p>Add them to the <a href="questions-to-ask-a-wedding-venue.html">28 questions to ask any wedding venue</a>.</p>
<h2>Christmas, New Year and the bank holidays</h2>
<p>A civil ceremony needs a registrar, and their cover over Christmas Eve, Boxing Day and New Year varies. Check with the <a href="https://www.westsussex.gov.uk/births-ceremonies-and-deaths/" rel="noopener">West Sussex</a> or <a href="https://www.eastsussex.gov.uk/registration/ceremonies" rel="noopener">East Sussex</a> register office before you set your heart on a date, then ask the venue whether it is open that day.</p>
<h2>Common questions</h2>
<div class="faq">{"".join(f'<div class="qa"><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></div>' for q, a in w_faq)}</div>
<p class="fine">Venue facts come from each venue's own website and are dated on its page. Venues can confirm or correct their details at any time on <a href="../for-venues.html">our page for venues</a>.</p>
</div>
</article>'''
page("guides/winter-wedding-venues-sussex.html", "Winter & Christmas Wedding Venues in Sussex | Aisle & Acre",
     f"{len(IN)} Sussex wedding venues with an indoor ceremony space, {len(RM)} with rooms on site, and the ten questions to ask about a winter or Christmas wedding.",
     "Winter and Christmas weddings in Sussex", main1, w_faq)

# ---------- guide 2: just engaged ----------
steps = [
 ("Enjoy it for a week", "Tell the people you want to tell, then leave the spreadsheet alone for a few days. Nothing in this list needs doing before New Year."),
 ("Choose a season, not a date", "Spring, summer, autumn or winter changes the venues that suit you, what the day costs and who can come. Pick the season first and keep two or three dates open."),
 ("Rough out the guest count", "Write the list once, generously, then cut it. The number decides more than anything else: it rules venues in and out before you've seen a single one."),
 ("Agree a budget you both believe", "Decide what you can spend before you fall for a venue. The venue and catering are usually the biggest share, so knowing your ceiling keeps viewings honest."),
 ("Decide where you'll marry", "A civil ceremony at the same venue as the party needs a venue licensed for ceremonies. A church or a celebrant-led ceremony opens up others."),
 ("Shortlist five venues", "Filter by style, area and guest numbers, then save the ones that fit to your shortlist. Read what each venue has said, and note what it hasn't."),
 ("Book viewings for January", "January is when couples start viewing, so book early and take the questions to ask with you."),
 ("Hold your date, then book the registrar", "Once you've chosen, ask the venue to hold your date, then book the registrar or celebrant for that day before anything else."),
]
j_faq = [
 ("How long after getting engaged should we book a venue?", "There's no rule. Many couples spend the first month choosing a season, guest count and budget, then view venues in January and book once they've seen a few."),
 ("How many wedding venues should we visit?", "Three to five viewings is plenty for most couples. A short, well-matched shortlist saves weekends."),
 ("Do we need to book the registrar separately?", "Yes. For a civil ceremony at a licensed venue, the registrar comes from the county register office and is booked separately, so book them as soon as the venue holds your date."),
]
main2 = f'''<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li><li><a href="index.html">Guides</a></li><li aria-current="page">Just engaged: your first month</li></ol></nav></div>
<article class="wrap guide">
<header class="guide-head"><p class="eyebrow">Guide · updated {TODAY}</p><h1>Just engaged? Your first month, in eight steps</h1>
<p class="lede">More couples get engaged over Christmas and New Year than at any other time, and January is when the venue hunt begins. Here's the order that saves you time, money and a few arguments.</p></header>
<div class="prose"><ol class="steps">{"".join(f"<li><h3>{html.escape(a)}</h3><p>{html.escape(b)}</p></li>" for a, b in steps)}</ol>
<h2>Start your shortlist</h2>
<p>Every Sussex venue on Aisle &amp; Acre shows its capacity, ceremony licence, catering and rooms as the venue states them, with the date we checked. Save any venue with the heart and compare them side by side on <a href="../shortlist.html">your shortlist</a>; it stays in your browser and needs no account.</p>
<ul class="pills"><li><a href="../venues.html">All {len(V)} venues</a></li><li><a href="../barn-wedding-venues-sussex.html">Barns</a></li><li><a href="../country-house-wedding-venues-sussex.html">Country houses</a></li><li><a href="../vineyard-wedding-venues-sussex.html">Vineyards</a></li><li><a href="../castle-wedding-venues-sussex.html">Castles</a></li><li><a href="winter-wedding-venues-sussex.html">Winter weddings</a></li><li><a href="questions-to-ask-a-wedding-venue.html">Questions to ask</a></li></ul>
<h2>Common questions</h2>
<div class="faq">{"".join(f'<div class="qa"><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></div>' for q, a in j_faq)}</div>
</div>
</article>'''
page("guides/just-engaged.html", "Just Engaged? Your First Month of Planning | Aisle & Acre",
     "Engaged over Christmas? Eight steps for your first month: season, guests, budget, ceremony, shortlist and January viewings, with Sussex venues to start from.",
     "Just engaged: your first month", main2, j_faq)

# ---------- homepage hero ----------
h = rd("index.html")
a = h.find('<section class="hero">'); b = h.find("</section>", a) + len("</section>")
old = h[a:b] if a >= 0 else ""
if a >= 0:
    form = re.search(r'<form class="search wrap".*?</form>', old, re.S).group(0).replace('class="search wrap"', 'class="search"')
    stats = re.search(r'<ul class="wrap stats".*?</ul>', old, re.S).group(0)
    reg = '<p class="wrap reg-note" data-register-summary hidden></p>'
    night_svg = '''<svg class="hn-fallback" viewBox="0 0 1600 720" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false"><defs><linearGradient id="hnsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0C1619"/><stop offset=".62" stop-color="#1A2B2E"/><stop offset="1" stop-color="#34433F"/></linearGradient><radialGradient id="hnglow"><stop offset="0" stop-color="#FFE7B3"/><stop offset=".3" stop-color="#F0BE6C" stop-opacity=".6"/><stop offset="1" stop-color="#F0BE6C" stop-opacity="0"/></radialGradient></defs><rect width="1600" height="720" fill="url(#hnsky)"/><circle cx="1260" cy="150" r="40" fill="#E9EDE7" opacity=".85"/><path d="M0 470 C200 400 380 440 560 392 C760 338 930 420 1140 372 C1300 336 1460 360 1600 344 V720 H0Z" fill="#26383A"/><path d="M0 560 C260 500 520 548 780 504 C1040 462 1300 530 1600 488 V720 H0Z" fill="#17262A"/><path d="M0 640 C300 600 640 636 960 604 C1240 578 1440 612 1600 596 V720 H0Z" fill="#0F1C1F"/><g class="hn-lights"><circle cx="300" cy="452" r="46" fill="url(#hnglow)"/><circle cx="300" cy="452" r="3.5" fill="#FFE7B3"/><circle cx="610" cy="408" r="46" fill="url(#hnglow)"/><circle cx="610" cy="408" r="3.5" fill="#FFE7B3"/><circle cx="820" cy="520" r="52" fill="url(#hnglow)"/><circle cx="820" cy="520" r="4" fill="#FFE7B3"/><circle cx="1060" cy="404" r="44" fill="url(#hnglow)"/><circle cx="1060" cy="404" r="3.5" fill="#FFE7B3"/><circle cx="1330" cy="500" r="50" fill="url(#hnglow)"/><circle cx="1330" cy="500" r="4" fill="#FFE7B3"/><circle cx="470" cy="560" r="40" fill="url(#hnglow)"/><circle cx="470" cy="560" r="3" fill="#FFE7B3"/><circle cx="1180" cy="590" r="40" fill="url(#hnglow)"/><circle cx="1180" cy="590" r="3" fill="#FFE7B3"/></g></svg>'''
    new_hero = f'''<section class="hero-night" aria-labelledby="hn-title">
    <div class="hn-stage" data-hero3d data-src="assets/hero3d.js" data-terrain="assets/terrain.json">{night_svg}</div>
    <div class="wrap hn-copy">
    <p class="hn-kicker">{len(V)} Sussex wedding venues, every fact sourced and dated</p>
    <h1 id="hn-title">Find your Sussex wedding venue, checked at the source.</h1>
    <p class="hn-lede">Barns, country houses, vineyards and castles from Chichester to Hastings. We show what each venue has said, when we checked, and what it hasn't told you yet.</p>
    {form}
    <p class="hn-hint" data-hero3d-hint hidden>Each light is a venue. Drag to turn the Downs; click a light to open it.</p>
    </div>
    </section>
    {stats}
    {reg}'''
if a >= 0 and '<section class="hero-night"' not in h:
    h = h[:a] + new_hero + h[b:]
# the 3D map now lives in the hero: the explore section keeps the flat, filterable map
h = re.sub(r'<div class="view-toggle".*?</div>', "", h, count=1, flags=re.S)
h = re.sub(r'<div class="map3d"[^>]*data-map3d[^>]*>.*?</div>\s*', "", h, count=1, flags=re.S)
h = re.sub(r"<div[^>]*data-map3d[^>]*>.*?</div>\s*", "", h, count=1, flags=re.S)
wr("index.html", h)

# ---------- every page: fonts, theme colour, season band, footer links ----------
BAND = ('<aside class="season" data-season hidden><div class="wrap season-in"><p><b>Engaged over Christmas?</b> '
        'Here\'s your first month, and the Sussex venues made for a winter wedding.</p>'
        '<p class="season-links"><a href="{up}guides/just-engaged.html">Just engaged: start here</a>'
        '<a href="{up}guides/winter-wedding-venues-sussex.html">Winter &amp; Christmas weddings</a></p></div></aside>')
NEWLINKS = ('<li><a href="{up}guides/winter-wedding-venues-sussex.html">Winter and Christmas weddings in Sussex</a></li>'
            '<li><a href="{up}guides/just-engaged.html">Just engaged: your first month</a></li>')
for f in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True):
    rel = os.path.relpath(f, ROOT); up = "../" * rel.count(os.sep)
    t = open(f, encoding="utf-8").read(); o = t
    t = t.replace(f'href="{up}assets/fonts/bodoni-moda.woff2"', f'href="{up}assets/fonts/gloock.woff2"')
    t = t.replace('<meta name="theme-color" content="#F7F8F5">', '<meta name="theme-color" content="#0F1A1D">')
    if "data-season" not in t and "</header>" in t:
        t = t.replace("</header>", "</header>\n" + BAND.format(up=up), 1)
    if "just-engaged.html" not in t.split('class="site-foot"')[-1] and "<h2>Areas and guides</h2><ul>" in t:
        t = t.replace("<h2>Areas and guides</h2><ul>", "<h2>Areas and guides</h2><ul>" + NEWLINKS.format(up=up), 1)
    if t != o: open(f, "w", encoding="utf-8").write(t)

# guides hub: add the two new guides as cards
g = rd("guides/index.html")
if "just-engaged.html" not in g.split('class="site-foot"')[0]:
    i = g.find('<a class="guide-card"')
    new = ('<a class="guide-card" href="just-engaged.html"><b>Just engaged? Your first month</b><span class="g-desc">The eight steps that come before any viewing: season, guests, budget, ceremony and shortlist.</span></a>'
           '<a class="guide-card" href="winter-wedding-venues-sussex.html"><b>Winter and Christmas weddings in Sussex</b><span class="g-desc">Venues with an indoor ceremony space and rooms on site, and ten questions to ask.</span></a>')
    g = g[:i] + new + g[i:]; wr("guides/index.html", g)

# sitemap
sm = rd("sitemap.xml")
for p in ("guides/winter-wedding-venues-sussex.html", "guides/just-engaged.html"):
    loc = "https://www.aisleandacre.co.uk/" + p
    if loc not in sm:
        sm = sm.replace("</urlset>", f"<url><loc>{loc}</loc><lastmod>2026-12-02</lastmod></url>\n</urlset>")
sm = re.sub(r"(<loc>https://www\.aisleandacre\.co\.uk/</loc><lastmod>)[^<]*", r"\g<1>2026-12-02", sm)
wr("sitemap.xml", sm)
print("indoor", len(IN), "rooms", len(RM), "both", len(BOTH), BOTH)
