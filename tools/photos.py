"""Real photographs of the venues, in place of stock wedding pictures. Runs on every deploy (netlify.toml).

data/photos.json lists each photo: its file on Wikimedia Commons (mostly Geograph), the author and licence
as Commons shows them, a short factual caption and alt text. Each build downloads the 1280px copy (1920px for
the wide banners) into site/assets/photos/ with an identifying User-Agent, as Wikimedia asks, and Netlify's
image CDN serves the sizes. If a download fails, that photo is skipped and the page keeps what it had.

Where they go:
  v-<slug>     the venue's page and every venue card, but only where the venue has no photograph yet
  hero, winter, promise, unexpected, guide-questions, guide-stay
               replace the Unsplash pictures (mapped by Unsplash photo id below), with the credit beside them
The About page credits list is rebuilt to match. Nothing here is committed: the repo keeps the plain pages."""
import glob, html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commons import urls, fetch, credit_html, cdn  # noqa: E402

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SITE = os.path.join(ROOT, "site")
UA = "AisleAndAcre/1.0 (https://aisleandacre.co.uk; rory@aisleandacre.co.uk) credited photos from Wikimedia Commons"
E = lambda s: html.escape(str(s), quote=True)
UNSPLASH = {"1723373457096": "hero", "1695641738244": "winter", "1430806746135": "promise",
            "1523437254500": "unexpected", "1628701293258": "guide-questions", "1762765685348": "guide-stay"}

P = {k: v for k, v in json.load(open(os.path.join(ROOT, "data", "photos.json"), encoding="utf-8")).items() if not k.startswith("_")}
have = {}
for slot, p in P.items():
    want = 1920 if p.get("wide") else 1280
    if fetch(urls(p["file"], p["w"], want), os.path.join(SITE, "assets", "photos", slot + ".jpg"), UA):
        W = min(p["w"], want)
        have[slot] = dict(p, path=f"/assets/photos/{slot}.jpg", W=W, H=round(W * p["h"] / p["w"]))


def img(slot, sizes, extra="", alt=None, cls=None):
    s = have[slot]
    ws = [w for w in (480, 800, 1280, 1920) if w <= s["W"]] or [s["W"]]
    srcset = ", ".join(f'{cdn(s["path"], w)} {w}w' for w in ws)
    src = cdn(s["path"], max(w for w in ws if w <= 1280))
    a = s["alt"] if alt is None else alt
    c = f' class="{cls}"' if cls else ""
    return (f'<img{c} src="{src}" srcset="{srcset}" sizes="{sizes}" alt="{E(a)}" width="{s["W"]}" height="{s["H"]}" '
            f'data-photo="{slot}"{extra}>')


def credit(slot):
    s = have[slot]
    return f'{E(s["caption"])}. {credit_html(s, E)}.'


def venue_cards(h, up):
    def card(m):
        block = m.group(0)
        if "placecard" not in block:
            return block
        for slot in have:
            if slot.startswith("v-") and re.search(r'href="(?:[^"]*/)?' + re.escape(slot[2:]) + r'\.html"', block):
                return re.sub(r'(<div class="vcard-img">)<span class="placecard".*?</span>(</div>)',
                              lambda n: n.group(1) + img(slot, "(max-width: 700px) 100vw, 400px", ' loading="lazy" decoding="async"') + n.group(2),
                              block, count=1, flags=re.S)
        return block
    return re.sub(r'<article class="vcard".*?</article>', card, h, flags=re.S)


def swap_unsplash(h):
    def rep(m):
        tag, slot = m.group(0), UNSPLASH.get(m.group(1))
        if slot not in have:
            return tag
        cls = re.search(r'\sclass="([^"]*)"', tag)
        sizes = re.search(r'\ssizes="([^"]*)"', tag)
        alt0 = re.search(r'\salt="([^"]*)"', tag)
        extra = "".join(" " + a for a in re.findall(r'\s((?:loading|decoding|fetchpriority)="[^"]*")', tag))
        return img(slot, sizes.group(1) if sizes else "100vw", extra, None if (alt0 and alt0.group(1)) else "", cls.group(1) if cls else None)
    h = re.sub(r'<img\b[^>]*images\.unsplash\.com/photo-(\d+)-[^>]*>', rep, h)
    # visible credits that named the Unsplash photographer
    out, pos = [], 0
    for m in re.finditer(r'Photograph by [^<]{1,80} on Unsplash', h):
        prev = re.findall(r'data-photo="([a-z0-9-]+)"', h[:m.start()])
        if prev and prev[-1] in have:
            out.append(h[pos:m.start()] + credit(prev[-1])); pos = m.end()
    h = "".join(out) + h[pos:]
    # a photo outside a card with no credit near it gets one underneath
    def add(m):
        tag, slot = m.group(0), m.group(1)
        before = h2[:m.start()]
        inside_link = before.rfind("<a ") > before.rfind("</a>")
        if inside_link or "Photo: " in h2[m.end():m.end() + 700]:
            return tag
        return tag + f'<p class="photo-credit">{credit(slot)}</p>'
    h2 = h
    return re.sub(r'<img\b[^>]*data-photo="((?!v-)[a-z0-9-]+)"[^>]*>', add, h2)


def about(h):
    i = h.find('id="photographs"')
    if i < 0:
        return h
    j = h.find("</ul>", i)
    seg = h[i:j]
    def drop(m):  # an Unsplash credit goes once its picture has been replaced (or if no page uses it)
        slot = UNSPLASH.get(m.group(1))
        return "" if slot is None or slot in have else m.group(0)
    seg = re.sub(r'<li>[^<]*?photograph by [^<]*?on <a href="https://unsplash\.com/photos/(\d+)-[^"]+"[^>]*>Unsplash</a>[^<]*</li>', drop, seg)
    seg = re.sub(r"Other photographs on the site set the mood and were not taken at any venue we list\.",
                 "The other photographs are of venues we list too, or the Downs around them, from Wikimedia Commons, credited below under their licences.", seg)
    items = "".join(f'<li>{credit(s)}</li>' for s in sorted(have))
    if "data-commons" not in seg:
        seg = seg.replace('<ul class="dots">', f'<ul class="dots" data-commons>{items}', 1)
    return h[:i] + seg + h[j:]


CSS = "\n/* photos:start */\n.photo-credit{font-size:.75rem;color:var(--ink2);margin:6px 0 0;text-align:right}\n/* photos:end */\n"

changed = 0
for p in glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True):
    h0 = h = open(p, encoding="utf-8").read()
    rel = os.path.relpath(p, SITE).replace(os.sep, "/")
    up = "../" * rel.count("/")
    if rel.startswith("venues/"):
        slot = "v-" + rel[7:-5]
        m = re.search(r'<figure class="v-art[^"]*">(.*?)</figure>', h, re.S)
        if slot in have and m and "<img" not in m.group(1):
            fig = (f'<figure class="v-art">{img(slot, "(max-width: 960px) 100vw, 600px", " fetchpriority=\"high\"")}'
                   f'<figcaption>{credit(slot)}</figcaption></figure>')
            h = h[:m.start()] + fig + h[m.end():]
    h = venue_cards(h, up)
    h = swap_unsplash(h)
    if rel == "about.html":
        h = about(h)
    if h != h0:
        open(p, "w", encoding="utf-8").write(h); changed += 1
css = os.path.join(SITE, "assets", "site.css")
c = open(css, encoding="utf-8").read()
if "/* photos:start */" not in c:
    open(css, "a", encoding="utf-8").write(CSS)
print(f"photos: {len(have)} of {len(P)} downloaded, {changed} pages updated")
