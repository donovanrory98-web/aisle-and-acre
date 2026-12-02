"""Put a venue's OWN photograph on the site (replaces its place card or archive photo everywhere).

Usage: python3 tools/set_venue_photo.py <slug> <image file> "<credit>"
  credit: who took it, exactly as the venue gave it, e.g. "Jane Smith Photography"
          (use "the venue" if they didn't name a photographer).
Only use a photo the venue has said, in writing, that Aisle & Acre may use.
Saves site/assets/img/<slug>-photo.jpg (1600px wide max) and -photo-800.jpg, then swaps
every card and the venue page. Safe to re-run with a newer photo."""
import glob, html, os, re, sys
from urllib.parse import quote
from PIL import Image, ImageOps

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site")
slug, src, credit = sys.argv[1], sys.argv[2], sys.argv[3].strip()
page = os.path.join(ROOT, "venues", slug + ".html")
if not os.path.exists(page): sys.exit(f"no venue page for {slug}")
vh = open(page, encoding="utf-8").read()
name = html.unescape(re.search(r"<h1[^>]*>(.*?)</h1>", vh, re.S).group(1)).strip()

im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
for w, suffix in ((1600, ""), (800, "-800")):
    c = im.copy(); c.thumbnail((w, w * 2))
    c.save(os.path.join(ROOT, "assets", "img", f"{slug}-photo{suffix}.jpg"), quality=80, optimize=True, progressive=True)
W, H = im.size; ratio = H / W

def tag(up, alt, extra):
    a = f"{up}assets/img/{slug}-photo"
    return (f'<img src="{a}.jpg" srcset="{a}-800.jpg 800w, {a}.jpg 1600w" sizes="(max-width: 700px) 100vw, 600px" '
            f'alt="{html.escape(alt)}" width="1600" height="{int(1600 * ratio)}"{extra}>')

alt = f"{name}, photographed for the venue"
esc_name = re.escape(html.escape(name))
changed = 0
for p in glob.glob(ROOT + "/**/*.html", recursive=True):
    h = open(p, encoding="utf-8").read(); o = h
    up = "../" * (os.path.relpath(p, ROOT).count("/"))
    # cards: the image block of any card linking to this venue
    def card(m):
        block = m.group(0)
        if not re.search(r'href="(?:[^"]*/)?' + re.escape(slug) + r'\.html"', block): return block
        block = re.sub(r'(<div class="vcard-img">)(?:<span class="placecard".*?</i></span>|<img [^>]*>)(</div>)',
                       lambda n: n.group(1) + tag(up, "", ' loading="lazy" decoding="async"') + n.group(2), block, count=1, flags=re.S)
        return block
    h = re.sub(r'<article class="vcard".*?</article>', card, h, flags=re.S)
    # the venue's own page
    if os.path.abspath(p) == os.path.abspath(page):
        cap = f"{html.escape(name)}. Photo: {html.escape(credit)}, courtesy of {html.escape(name)}."
        h = re.sub(r'<figure class="v-art[^"]*">.*?</figure>',
                   f'<figure class="v-art">{tag(up, alt, " fetchpriority=\"high\"")}<figcaption>{cap}</figcaption></figure>', h, count=1, flags=re.S)
    if h != o:
        open(p, "w", encoding="utf-8").write(h); changed += 1
# credits list on about.html
ab = os.path.join(ROOT, "about.html"); a = open(ab, encoding="utf-8").read()
line = f'<li data-venue-photo="{slug}">{html.escape(name)}: photograph by {html.escape(credit)}, courtesy of {html.escape(name)}.</li>'
a = re.sub(r'<li data-venue-photo="' + re.escape(slug) + r'">.*?</li>', "", a)
a = a.replace('<ul class="dots">', '<ul class="dots">' + line, 1) if 'id="photographs"' in a else a
open(ab, "w", encoding="utf-8").write(a)
print(f"{slug}: photo set on {changed} pages")
