"""Wedding open days calendar, rebuilt on every Netlify publish (added 9 Dec 2026).

Reads data/open-days.json and writes:
  site/open-days/index.html         Sussex wedding fairs and open days, soonest first
  site/open-days/<id>.html          one page per open day, with schema.org Event markup
  the #wedding-open-days section of site/venues.html (same list, kept in step)
  an "Open days" link in the main menu, and sitemap entries.
Past dates drop off automatically. Facts only from the venue's own site (see the file's _note).
Never fails the build.
"""
import datetime as dt, html, json, os, re, sys, traceback

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SITE = os.path.join(ROOT, "site")
BASE = "https://www.aisleandacre.co.uk"
TODAY = dt.date.today()
E = html.escape


BIGC = []
def slugc(c): return re.sub(r'[^a-z0-9]+', '-', c.lower()).strip('-')

def nice(d):
    return f"{d:%A} {d.day} {d:%B %Y}"


def ident(e):
    words = re.sub(r"[^a-z0-9 ]+", "", (e["venue"] + " " + e["title"]).lower()).split()
    words = [w for w in words if w not in ("the", "at", "and", "hotel", "by", "appointment")][:6]
    return "-".join(words + [e["start"]])


def shell(title, desc, path, crumb, ld):
    src = open(os.path.join(SITE, "guides", "just-engaged.html"), encoding="utf-8").read()
    a, b = src.index("<main"), src.index("</main>")
    head, foot = src[:a], src[b:]
    url = BASE + path
    t, d = E(title), E(desc, quote=True)
    head = re.sub(r"<title>.*?</title>", lambda m: f"<title>{t}</title>", head, count=1, flags=re.S)
    for prop in ("og:title",):
        head = re.sub(rf'(<meta property="{prop}" content=")[^"]*', lambda m: m.group(1) + t, head)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + d, head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + d, head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, head)
    js = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: js, head, count=1, flags=re.S)
    head = head.replace(' aria-current="page"', "")
    crumbs = (f'<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li>'
              f'{crumb}</ol></nav></div>')
    return head, crumbs, foot


def venue_link(e, prefix="../"):
    if e["slug"] and os.path.exists(os.path.join(SITE, "venues", e["slug"] + ".html")):
        return f'<a href="{prefix}venues/{e["slug"]}.html">{E(e["venue"])}</a>'
    return E(e["venue"])


def main():
    data = json.load(open(os.path.join(ROOT, "data", "open-days.json"), encoding="utf-8"))
    evs = [e for e in data["events"] if dt.date.fromisoformat(e["end"]) >= TODAY]
    evs.sort(key=lambda e: (e["start"], e["venue"]))
    os.makedirs(os.path.join(SITE, "open-days"), exist_ok=True)
    for f in os.listdir(os.path.join(SITE, "open-days")):
        if f.endswith(".html"):
            os.remove(os.path.join(SITE, "open-days", f))
    paths = ["/open-days/index.html"]
    _cc = {}
    for _e in evs: _cc[_e.get("county", "Sussex")] = _cc.get(_e.get("county", "Sussex"), 0) + 1
    global BIGC
    BIGC = [c for c, k in sorted(_cc.items(), key=lambda x: -x[1]) if k >= 3]
    for e in evs:
        e["id"] = ident(e)
    for e in evs:
        st, en = dt.date.fromisoformat(e["start"]), dt.date.fromisoformat(e["end"])
        when = nice(st) + (f" to {nice(en)}" if en != st else "")
        title = f"{e['title']} at {e['venue']}, {st.day} {st:%b %Y}"
        if len(title) > 62:
            title = f"{e['venue']} {e['title'].lower()}, {st.day} {st:%b}"
        desc = f"{e['title']} at {e['venue']}, {e['town']}, {when}. What to expect, how to register and questions to ask on the day."[:158]
        path = f"/open-days/{e['id']}.html"
        ld = {"@context": "https://schema.org", "@type": "Event", "name": f"{e['title']} at {e['venue']}",
              "startDate": e["start"], "endDate": e["end"], "eventStatus": "https://schema.org/EventScheduled",
              "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "description": e["text"],
              "location": {"@type": "Place", "name": e["venue"], "address": {"@type": "PostalAddress", "addressLocality": e["town"], "addressRegion": e.get("county", "Sussex"), "addressCountry": "GB"}},
              "organizer": {"@type": "Organization", "name": e["venue"], "url": e["url"]}, "url": BASE + path}
        head, crumbs, foot = shell(title, desc, path, f'<li><a href="index.html">Open days</a></li><li aria-current="page">{E(e["venue"])}</li>', ld)
        book = {"register": "Register on the venue's website before you go.", "drop-in": "The venue says you can drop in.",
                "appointment": "By appointment only, so book a slot with the venue."}.get(e["booking"], "Check on the venue's website whether you need to register.")
        others = [o for o in evs if o is not e][:4]
        body = (f'<main id="main">\n{crumbs}\n<article class="wrap guide"><header class="guide-head"><p class="eyebrow">Wedding open day · {E(when)}</p>'
                f'<h1>{E(e["title"])} at {E(e["venue"])}</h1><p class="lede">{E(e["text"])}</p></header><div class="prose">'
                f'<h2>When and where</h2><ul><li><b>When:</b> {E(e["when"])}, {st.year}</li><li><b>Where:</b> {venue_link(e)}, {E(e["town"])}</li><li><b>Booking:</b> {E(book)}</li></ul>'
                f'<p><a href="{E(e["url"], quote=True)}" rel="noopener">Details on {E(e["venue"])}\'s website</a></p>'
                '<h2>Make the most of it</h2><p>Bring your rough guest number and two or three possible dates, and ask what\'s included, the finish time and the catering rules. '
                'Our <a href="../guides/questions-to-ask-a-wedding-venue.html">questions to ask a wedding venue</a> cover the rest.</p>'
                + (("<h2>Other open days coming up</h2><ul>" + "".join(f'<li><a href="{o["id"]}.html">{E(o["title"])} at {E(o["venue"])}</a>, {E(o["when"])}</li>' for o in others) + "</ul>") if others else "")
                + f'<p class="small">From {E(e["venue"])}\'s own website. Dates can change, so check before you travel. Listed {TODAY.day} {TODAY:%B %Y}.</p>'
                f'<p><a href="index.html">All wedding fairs and open days</a>' + (f' · <a href="{slugc(e.get("county", "Sussex"))}.html">{E(e.get("county", "Sussex"))} wedding fairs</a>' if e.get("county", "Sussex") in BIGC else '') + '</p></div></article>\n')
        if False:  # one calendar, no page per open day (retired 17 Dec 2026: thin pages)
            open(os.path.join(SITE, "open-days", e["id"] + ".html"), "w", encoding="utf-8").write(head + body + foot)
            paths.append(path)
    # hub
    months = {}
    for e in evs:
        months.setdefault(dt.date.fromisoformat(e["start"]).strftime("%B %Y"), []).append(e)
    lis = "".join(f"<h2>{m}</h2><ul>" + "".join(
        f'<li><b>{E(e["when"])}</b>: {E(e["title"])} at <a href="{E(e["url"], quote=True)}" rel="noopener">{E(e["venue"])}</a>, {E(e["town"])}, {E(e.get("county", "Sussex"))}. {E(e["text"])}</li>' for e in es) + "</ul>"
        for m, es in months.items())
    n = len(evs)
    span = f"{', '.join(list(months)[:2])}" if months else ""
    YR = TODAY.year + (1 if TODAY.month == 12 else 0)
    title = f"Wedding Fairs & Venue Open Days {YR} (UK)"
    desc = f"{n} wedding fairs, open days and showcases at UK wedding venues, soonest first, each from the venue's own website. Updated {TODAY.day} {TODAY:%b %Y}."
    faq = [("When are wedding fairs and open days held?", f"January and February are the busiest months. Coming up: " + "; ".join(f'{e["venue"]} ({e["when"]})' for e in evs[:4]) + "." if evs else "None listed right now."),
           ("Do I need to book a wedding open day?", "Some venues ask you to register and some are appointment-only. Each listing says what the venue says, with a link to its own page.")]
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "url": BASE + "/open-days/index.html", "dateModified": TODAY.isoformat()},
          ]
    head, crumbs, foot = shell(title, desc, "/open-days/index.html", '<li aria-current="page">Open days</li>', ld)
    body = (f'<main id="main">\n{crumbs}\n<article class="wrap guide"><header class="guide-head"><p class="eyebrow">Updated {TODAY.day} {TODAY:%B %Y}</p>'
            f'<h1>Wedding fairs and venue open days in the UK</h1><p class="lede">{n} chances to walk round a wedding venue before you book{", in " + span if span else ""}. '
            + ('By county: ' + ' · '.join(f'<a href="{slugc(c)}.html">{E(c)}</a>' for c in BIGC) + '. ' if BIGC else '')
            + 'Every date comes from the venue\'s own website, and dates drop off once they\'ve passed.</p></header><div class="prose">'
            + (lis or "<p>No open days listed right now. Check back soon.</p>")
            + "<h2>Common questions</h2>" + "".join(f"<h3>{E(q)}</h3><p>{E(a)}</p>" for q, a in faq)
            + '<p>Venues: if you have an open day coming up, reply to any of our emails and we\'ll add it free.</p></div></article>\n')
    open(os.path.join(SITE, "open-days", "index.html"), "w", encoding="utf-8").write(head + body + foot)
    # county pages
    for c in BIGC:
        ce = [e for e in evs if e.get("county", "Sussex") == c]
        cm = {}
        for e in ce: cm.setdefault(dt.date.fromisoformat(e["start"]).strftime("%B %Y"), []).append(e)
        clis = "".join(f"<h2>{m}</h2><ul>" + "".join(f'<li><b>{E(e["when"])}</b>: {E(e["title"])} at <a href="{E(e["url"], quote=True)}" rel="noopener">{E(e["venue"])}</a>, {E(e["town"])}. {E(e["text"])}</li>' for e in es) + "</ul>" for m, es in cm.items())
        ct = f"{c} Wedding Fairs & Open Days {YR}"
        cdesc = f"{len(ce)} wedding fairs, open days and showcases at {c} wedding venues, soonest first, each from the venue's own website. Updated {TODAY.day} {TODAY:%b %Y}."[:158]
        cp = f"/open-days/{slugc(c)}.html"
        chead, ccrumbs, cfoot = shell(ct, cdesc, cp, f'<li><a href="index.html">Open days</a></li><li aria-current="page">{E(c)}</li>',
            [{"@context": "https://schema.org", "@type": "CollectionPage", "name": ct, "url": BASE + cp, "dateModified": TODAY.isoformat()}])
        cbody = (f'<main id="main">\n{ccrumbs}\n<article class="wrap guide"><header class="guide-head"><p class="eyebrow">Updated {TODAY.day} {TODAY:%B %Y}</p>'
                 f'<h1>{E(c)} wedding fairs and open days</h1><p class="lede">{len(ce)} chances to walk round a {E(c)} wedding venue before you book. Every date comes from the venue\'s own website.</p></header><div class="prose">'
                 + clis + '<p><a href="index.html">All UK wedding fairs and open days</a></p></div></article>\n')
        open(os.path.join(SITE, "open-days", slugc(c) + ".html"), "w", encoding="utf-8").write(chead + cbody + cfoot)
        paths.append(cp)
    # venues.html section
    vp = os.path.join(SITE, "venues.html")
    v = open(vp, encoding="utf-8").read()
    items = "".join(f'<li>{E(e["when"])}: <a href="{E(e["url"], quote=True)}" rel="noopener">{E(e["venue"])}</a>, {E(e["title"].lower())}.</li>' for e in evs[:8])
    sec = (f'<section class="wrap block narrow prose" id="wedding-open-days"><h2>Wedding venue open days coming up</h2>'
           f'<p>Planning your shortlist? These dates are advertised by the venues, updated {TODAY.day} {TODAY:%B %Y}. '
           f'<a href="open-days/index.html">See all {n} open days</a>.</p><ul>{items}</ul></section>')
    v2 = re.sub(r'<section class="wrap block narrow prose" id="wedding-open-days">.*?</section>', lambda m: sec, v, count=1, flags=re.S)
    if v2 != v:
        open(vp, "w", encoding="utf-8").write(v2)
    # menu link everywhere
    added = 0
    for dp, _, fs in os.walk(SITE):
        for f in fs:
            if not f.endswith(".html"):
                continue
            p = os.path.join(dp, f)
            s = open(p, encoding="utf-8").read()
            if "open-days/index.html\">Open days" in s:
                continue
            m = re.search(r'<li><a href="([./]*)guides/index.html"( aria-current="page")?>Guides</a></li>', s)
            if not m:
                continue
            pre = m.group(1)
            s = s.replace(m.group(0), m.group(0) + f'<li><a href="{pre}open-days/index.html">Open days</a></li>', 1)
            open(p, "w", encoding="utf-8").write(s); added += 1
    # sitemap
    sp = os.path.join(SITE, "sitemap.xml")
    sm = open(sp, encoding="utf-8").read()
    sm = re.sub(r"<url>\s*<loc>[^<]*/open-days/[^<]*</loc>.*?</url>\s*", "", sm, flags=re.S)
    add = "".join(f"<url><loc>{BASE}{p}</loc><lastmod>{TODAY.isoformat()}</lastmod><changefreq>daily</changefreq></url>\n" for p in paths)
    sm = sm.replace("</urlset>", add + "</urlset>")
    open(sp, "w", encoding="utf-8").write(sm)
    print(f"open days: {n} live, {len(paths) - 1} event pages, menu links added {added}")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
    sys.exit(0)
