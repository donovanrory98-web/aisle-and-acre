"""Last deploy step. Google was seeing two addresses for every page (/barns and /barns.html). This makes the short one the only one:
links, canonicals, structured data and the sitemap drop ".html", and the old address redirects. Source files keep .html."""
import os, re, sys
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site"); HOST = sys.argv[1]
def short(u):
    m = re.match(r"^([^#?]*)\.html([#?].*)?$", u)
    if not m: return u
    p, t = m.group(1), m.group(2) or ""
    if p == "index" : p = "./"
    elif p.endswith("/index"): p = p[:-5]
    return p + t
own = re.compile(r"https://" + re.escape(HOST) + r'/[^"<>\s]*?\.html')
pages = []; n = 0
for d, _, fs in os.walk(S):
    for f in fs:
        p = os.path.join(d, f); rel = os.path.relpath(p, S).replace(os.sep, "/")
        if f == "sitemap.xml" or f == "llms.txt":
            s = open(p, encoding="utf-8").read(); open(p, "w", encoding="utf-8").write(own.sub(lambda m: short(m.group(0)), s)); continue
        if not f.endswith(".html"): continue
        s0 = s = open(p, encoding="utf-8").read()
        s = own.sub(lambda m: short(m.group(0)), s)
        s = re.sub(r'(<a\b[^>]*?\shref=")(?!https?:|//|mailto:|tel:|#)([^"]+)(")', lambda m: m.group(1) + short(m.group(2)) + m.group(3), s)
        if s != s0: open(p, "w", encoding="utf-8").write(s); n += 1
        if f not in ("index.html", "404.html", "thanks.html") and not re.match(r"google[0-9a-f]+\.html$", f): pages.append(rel)
r = os.path.join(S, "_redirects"); cur = open(r, encoding="utf-8").read() if os.path.exists(r) else ""
have = {l.split()[0] for l in cur.splitlines() if l.strip() and not l.startswith("#")}
new = [f"/{p} /{p[:-5]} 301!" for p in sorted(pages) if "/" + p not in have]
open(r, "w", encoding="utf-8").write("\n".join(new) + "\n" + cur); print("clean_urls:", n, "pages,", len(new), "redirects")
