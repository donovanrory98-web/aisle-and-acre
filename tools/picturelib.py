"""Shared by tools/pictures.py: picture sizes, share tags, map figures with links on the pins, and the image sitemap."""
import html, json, os, re, struct
esc = lambda s: html.escape(html.unescape(str(s)), quote=True)
TAG = re.compile(r"<[^>]+>")
CREDIT = "Contains OS data © Crown copyright and database right 2026."


class Site:
    def __init__(s, root, base, brand, assets="/assets", tap="/assets/tap.js"):
        s.root, s.site, s.base, s.brand, s.assets, s.tap = root, os.path.join(root, "site"), base, brand, assets, tap
        p = os.path.join(root, "data/pictures.json"); s.man = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}; s._sz = {}; s.pics = {}

    def file(s, u):
        p = re.sub(r"\.html$", "", u.strip("/"))
        for q in ([p + ".html", p + "/index.html"] if p else ["index.html"]):
            if os.path.isfile(os.path.join(s.site, q)): return os.path.join(s.site, q)

    def size(s, rel):
        """Width and height of a jpg, png or webp in the site folder, or None."""
        p = os.path.join(s.site, rel.lstrip("/"))
        if p in s._sz: return s._sz[p]
        r = None
        if os.path.isfile(p):
            b = open(p, "rb").read(500000)
            if b[:2] == b"\xff\xd8":
                i = 2
                while i < len(b) - 9:
                    if b[i] != 0xFF: i += 1; continue
                    m = b[i + 1]
                    if m in (0xC0, 0xC1, 0xC2, 0xC3): h, w = struct.unpack(">HH", b[i + 5:i + 9]); r = (w, h); break
                    if m == 0xFF: i += 1; continue
                    if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7: i += 2; continue
                    i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
            elif b[:8] == b"\x89PNG\r\n\x1a\n": r = struct.unpack(">II", b[16:24])
            elif b[:4] == b"RIFF" and b[8:12] == b"WEBP":
                k = b[12:16]
                if k == b"VP8X": r = (1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little"))
                elif k == b"VP8 ": r = tuple(v & 0x3FFF for v in struct.unpack("<HH", b[26:30]))
                elif k == b"VP8L": n = int.from_bytes(b[21:25], "little"); r = ((n & 0x3FFF) + 1, ((n >> 14) & 0x3FFF) + 1)
        s._sz[p] = r
        return r

    @staticmethod
    def undo(t):
        t = re.sub(r"<!--pic-->.*?<!--/pic-->", "", t, flags=re.S)
        return re.sub(r"<!--pichead-->.*?<!--/pichead-->", "", t, flags=re.S)

    def head(s, u, t, pic, alt, large=True):
        """This page's own share picture, for WhatsApp, Facebook and Google's result thumbnails."""
        if not pic or not s.size(pic): return t
        w, h = s.size(pic); b, a = s.base, esc(alt)
        t = re.sub(r'\s*<meta [^>]*(?:property|name)="(?:og:image(?::\w+)?|twitter:image(?::\w+)?|twitter:card)"[^>]*/?>', "", t)
        rb = ""
        if large:
            m = re.search(r'<meta [^>]*name="robots"[^>]*>', t)
            if not m: rb = '<meta name="robots" content="index,follow,max-image-preview:large">'
            elif "noindex" not in m.group(0) and "max-image-preview" not in m.group(0): t = t.replace(m.group(0), re.sub(r'content="([^"]*)"', r'content="\1,max-image-preview:large"', m.group(0)), 1)
        ld = {"@context": "https://schema.org", "@type": "WebPage", "@id": b + u + "#webpage", "url": b + u, "primaryImageOfPage": {"@type": "ImageObject", "url": b + pic, "contentUrl": b + pic, "width": w, "height": h, "caption": html.unescape(alt)}}
        x = (f'<!--pichead--><meta property="og:image" content="{b}{pic}"><meta property="og:image:width" content="{w}"><meta property="og:image:height" content="{h}"><meta property="og:image:alt" content="{a}">'
             f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{b}{pic}"><meta name="twitter:image:alt" content="{a}">{rb}'
             f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script><!--/pichead-->')
        s.pics.setdefault(b + u, []).append(pic)
        return t.replace("</head>", x + "</head>", 1)

    def pins(s, m):
        P = {}
        for k, a, b in (("desk", "--x", "--y"), ("phone", "--p", "--q")):
            for (h, n), (x, y) in zip(m.get(k + "_links") or m.get("links", []), m.get(k + "_pins", [])): P.setdefault((h, n), {}).update({a: x, b: y})
        return "".join(f'<a class="tp{"" if "--x" in v else " tp-p"}{"" if "--p" in v else " tp-d"}" href="{h}" style="' + ";".join(f"{a}:{round(b * 100, 2)}%" for a, b in v.items()) + f'"><span>{esc(n)}</span></a>' for (h, n), v in P.items())

    def figure(s, u, m, alt, cap, first=False, key="", extra="", cls="", links=True, credit=CREDIT, wrap=("", "")):
        """The map as a real picture, with a caption. key: a list of the numbered names."""
        d, p = s.size(m["desk"]), s.size(m.get("phone", ""))
        if not d: return ""
        pn = s.pins(m) if links else ""
        s.pics.setdefault(s.base + u, []).append("/" + m["desk"])
        src = f'<source media="(max-width:640px)" srcset="/{m["phone"]}" width="{p[0]}" height="{p[1]}">' if p else ""
        k = f'<details class="tkey"><summary>{key}</summary><ol>' + "".join(f'<li><a href="{h}">{esc(n)}</a></li>' for h, n in m["links"]) + "</ol></details>" if key and len(m.get("links", [])) > 3 else ""
        return (f'<!--pic-->{wrap[0]}<figure class="tmap {cls}"><div class="tmap-f"><picture>{src}<img src="/{m["desk"]}" width="{d[0]}" height="{d[1]}" alt="{esc(alt)}" '
                + ('fetchpriority="high"' if first else 'loading="lazy"') + f' decoding="async"></picture>{pn}</div><figcaption>{cap} <small>{credit}</small>{extra}</figcaption>{k}</figure>{wrap[1]}'
                + (f'<script defer src="{s.tap}"></script>' if pn else "") + "<!--/pic-->")

    def sitemap(s, local=r"assets/[A-Za-z0-9_/.-]+\.(?:jpg|webp|png)"):
        sp = os.path.join(s.site, "sitemap.xml"); sm = re.sub(r"\s*<image:image>.*?</image:image>", "", open(sp, encoding="utf-8").read(), flags=re.S)
        if "xmlns:image" not in sm: sm = re.sub(r"<urlset\b", '<urlset xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"', sm, count=1)
        P = {re.sub(r"\.html$", "", re.sub(r"/index(?:\.html)?$", "/", k)): v for k, v in s.pics.items()}; n = set()
        def add(x):
            L = list(dict.fromkeys(P.get(re.sub(r"\.html$", "", re.sub(r"/index(?:\.html)?$", "/", x.group(2))), [])))[:12]; n.update(L)
            return x.group(1) + "".join(f"<image:image><image:loc>{s.base}{esc(p)}</image:loc></image:image>" for p in L) + "</url>"
        sm = re.sub(r"(<url>\s*<loc>([^<]+)</loc>.*?)</url>", add, sm, flags=re.S); open(sp, "w", encoding="utf-8").write(sm)
        return len(n)


def names(L, k=4):
    L = [x[1] for x in L]
    if len(L) <= k + 1: return (", ".join(L[:-1]) + " and " + L[-1]) if len(L) > 1 else "".join(L)
    return ", ".join(L[:k]) + f" and {len(L) - k} more"


def end_tag(t, i, tag="div"):
    """Index just after the tag that closes the one opening at i."""
    d = 0
    for x in re.finditer(rf"<{tag}\b|</{tag}>", t[i:]):
        d += 1 if not x.group(0).startswith("</") else -1
        if d == 0: return i + x.end()
    return -1


def css(accent, ink, line, radius, font):
    return f"""
/* map pictures */
.tmap{{margin:26px 0 34px;padding:0;max-width:none}}
.tmap-f{{position:relative;border-radius:{radius};overflow:hidden;border:1px solid {line}}}
.tmap-f picture,.tmap-f img{{display:block;width:100%;height:auto;margin:0;border-radius:0}}
.tp{{position:absolute;left:var(--x);top:var(--y);width:28px;height:28px;margin:-14px 0 0 -14px;border-radius:50%;z-index:1}}
.tp span{{position:absolute;left:50%;bottom:calc(100% + 5px);transform:translateX(-50%);background:{ink};color:#fff;font:600 .84rem/1.25 {font};padding:6px 10px;border-radius:5px;white-space:nowrap;opacity:0;pointer-events:none}}
.tp:hover,.tp:focus-visible{{outline:3px solid {accent};outline-offset:-2px;background:rgba(255,255,255,.4);z-index:3}}
.tp:hover span,.tp:focus span{{opacity:1}}
.tp-p{{display:none}}
.tmap figcaption{{margin:11px 0 0;font-size:.95rem;line-height:1.5;text-align:left;max-width:none}}
.tmap figcaption small{{font-size:.8rem;opacity:.85}}
.tkey{{margin:12px 0 0;font-size:.95rem}}
.tkey summary{{cursor:pointer;font-weight:700;color:{accent};padding:6px 0}}
.tkey ol{{margin:6px 0 0;padding:0 0 0 1.9em;columns:3 230px;column-gap:28px}}
.tkey li{{margin:0 0 7px;break-inside:avoid;padding-left:3px}}
.tkey li::marker{{color:{accent};font-weight:700}}
@media(max-width:640px){{.tp{{left:var(--p);top:var(--q)}}.tp-d{{display:none}}.tp-p{{display:block}}.tkey ol{{columns:2 140px;column-gap:18px}}.tkey li a{{display:inline-block;padding:3px 0}}}}
/* map pictures end */
"""


def put_css(path, block):
    c = open(path, encoding="utf-8").read(); c = re.sub(r"\n?/\* map pictures \*/.*?/\* map pictures end \*/\n?", "", c, flags=re.S).rstrip() + "\n" + block.strip() + "\n"
    open(path, "w", encoding="utf-8").write(c)
