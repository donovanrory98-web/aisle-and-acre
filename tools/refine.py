"""Aisle & Acre page clean-up and comparison tables. Idempotent; runs after build_open_days.py (netlify.toml).

1. Venue pages: no placeholder text. Removes "Photographs ... to follow", key facts and At-a-glance rows that
   only say "Not stated" / "Ask the venue", and FAQ answers that say the venue's website doesn't answer them.
   Removes FAQ structured data (Google retired FAQ rich results in 2026; real answers stay on the page).
2. Builds a comparison table from every venue's own At-a-glance facts and puts it on venues.html and on
   each type and area hub, so every hub carries data only this site has compiled.
Facts come only from the venue pages, which come only from each venue's own website or its own emails."""
import glob, html, os, re, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SITE = os.path.join(ROOT, "site")
E = lambda s: html.escape(str(s), quote=True)
NONANSWER = re.compile(r"doesn.t give|does not give|not stated|isn.t stated|ask the venue|check with the venue|doesn.t say|does not say|doesn.t answer", re.I)
FAQ_LD = re.compile(r'<script type="application/ld\+json">\s*\{[^<]*?"@type": "FAQPage".*?</script>', re.S)
HUBS = {"barn-wedding-venues-sussex.html": ("type", "Barn"), "castle-wedding-venues-sussex.html": ("type", "Historic"),
        "country-house-wedding-venues-sussex.html": ("type", "Country house"), "hotel-wedding-venues-sussex.html": ("type", "Hotel"),
        "unusual-wedding-venues-sussex.html": ("type", "Something different"), "vineyard-wedding-venues-sussex.html": ("type", "Vineyard"),
        "wedding-venues-east-sussex-brighton.html": ("county", "East Sussex"), "wedding-venues-west-sussex.html": ("county", "West Sussex")}
COLS = [("Guests", "Guests"), ("Price guide", "Price guide"), ("Ceremony", "Ceremony"), ("Rooms", "Rooms"), ("Exclusive use", "Exclusive use"), ("Finish time", "Finish time")]


def clean_venue(h):
    h = re.sub(r"<figcaption>Photographs from [^<]* to follow\.</figcaption>", "", h)
    h = re.sub(r"<li><span>[^<]*</span><b>(?:Ask the venue|On request|Not stated)</b></li>", "", h)
    h = re.sub(r"<dt>[^<]*</dt><dd>Not stated[^<]*</dd>", "", h)

    def faq(m):
        block = m.group(0)
        qas = re.findall(r'<div class="qa">.*?</div>', block, re.S)
        keep = [q for q in qas if not NONANSWER.search(re.sub(r"<h3>.*?</h3>", "", q, flags=re.S))]
        if not keep:
            return ""
        return block.split('<div class="faq">')[0] + '<div class="faq">' + "".join(keep) + "</div>"
    h = re.sub(r'<h2>[^<]*: questions couples ask</h2><div class="faq">(?:<div class="qa">.*?</div>)*</div>', faq, h, flags=re.S)
    h = FAQ_LD.sub("", h)
    h = re.sub(r'<p class="eyebrow">([^<]*)</p>', lambda m: '<p class="eyebrow">' + m.group(1).replace(" · ", ", ") + "</p>", h)
    return h


def facts(h, slug):
    name = re.search(r"<h1>([^<]*)</h1>", h).group(1)
    eb = re.search(r'<p class="eyebrow">([^<]*)</p>', h).group(1)
    parts = [x.strip() for x in re.split(r",\s*| · ", html.unescape(eb))]
    vtype, county = parts[0], parts[-1]
    where = ", ".join(parts[1:-1])
    dl = re.search(r"<dl>(.*?)</dl>", h, re.S)
    d = dict(re.findall(r"<dt>([^<]*)</dt><dd>(.*?)</dd>", dl.group(1), re.S)) if dl else {}
    d = {k: html.unescape(re.sub(r"<[^>]+>", "", v)).strip() for k, v in d.items()}
    return {"slug": slug, "name": html.unescape(name), "type": vtype, "county": county, "where": where, **d}


def table(rows, prefix=""):
    head = '<th scope="col">Venue</th><th scope="col">Type</th><th scope="col">Where</th>' + "".join(f'<th scope="col">{E(c)}</th>' for c, _ in COLS)
    body = "".join(f'<tr><th scope="row"><a href="{prefix}venues/{r["slug"]}.html">{E(r["name"])}</a></th><td>{E(r["type"])}</td><td>{E(r["where"])}, {E(r["county"])}</td>'
                   + "".join(f"<td>{E(r.get(k, ''))}</td>" if r.get(k) else '<td class="dash">&ndash;</td>' for _, k in COLS) + "</tr>" for r in rows)
    return (f'<div class="tablewrap" tabindex="0" role="region" aria-label="Venues compared"><table class="compare"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
            '<p class="small">From each venue\'s own website or emails to us, as dated on its page. A dash means the venue hasn\'t published it yet: ask when you enquire.</p>')


def run():
    rows = []
    for f in sorted(glob.glob(os.path.join(SITE, "venues", "*.html"))):
        h0 = open(f, encoding="utf-8").read()
        h = clean_venue(h0)
        if h != h0:
            open(f, "w", encoding="utf-8").write(h)
        try:
            rows.append(facts(h, os.path.basename(f)[:-5]))
        except Exception as ex:
            print("refine: skipped", f, repr(ex))
    rows.sort(key=lambda r: (r["county"], r["name"]))
    targets = {"venues.html": rows}
    for page, (field, val) in HUBS.items():
        targets[page] = [r for r in rows if r[field] == val]
    for page, rs in targets.items():
        p = os.path.join(SITE, page)
        if not os.path.exists(p) or not rs:
            continue
        h0 = h = open(p, encoding="utf-8").read()
        h = FAQ_LD.sub("", h)
        title = "Compare every venue" if page == "venues.html" else f"Compare these {len(rs)} venues side by side"
        sec = (f'<section class="wrap block" id="compare"><h2>{title}</h2><p>Guest numbers, prices, ceremonies, rooms, exclusive use and finish times, '
               f'as each venue publishes them.</p>{table(rs)}</section>')
        if 'id="compare"' in h:
            h = re.sub(r'<section class="wrap block" id="compare">.*?</section>', lambda m: sec, h, count=1, flags=re.S)
        else:
            h = h.replace("</main>", sec + "\n</main>", 1)
        if h != h0:
            open(p, "w", encoding="utf-8").write(h)
    for p in glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True):
        h0 = open(p, encoding="utf-8").read(); h = FAQ_LD.sub("", h0)
        if h != h0:
            open(p, "w", encoding="utf-8").write(h)
    print("refine: venues", len(rows), "tables", len(targets))


if __name__ == "__main__":
    try:
        run()
    except Exception as ex:
        print("refine failed:", repr(ex), file=sys.stderr)
    sys.exit(0)
