"""Mark a venue's details as confirmed by the venue itself.

Usage: python3 tools/confirm_venue.py <slug> <facts.json>
facts.json: {"date": "2 December 2026", "contact": "the events team",
             "fields": {"Guests": "120 seated, 180 in the evening", "Ceremony": "...", ...},
             "keyfacts": {"Guests": "Up to 120", "Ceremony": "Licensed", "Food": "In-house", "Stay": "Rooms on site"},
             "winter": "optional one-line answer about December/January weddings, in their words"}
Field names must match the venue page's "At a glance" labels:
Guests, Ceremony, Outdoor ceremonies, Food and drink, Rooms, Exclusive use, Finish time.
Only pass what the venue wrote in its own email. Never guess. Safe to re-run.
"""
import html, json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site")
slug, src = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding="utf-8"))
p = os.path.join(ROOT, "venues", slug + ".html")
h = open(p, encoding="utf-8").read()
name = html.unescape(re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S).group(1)).strip()
esc = lambda s: html.escape(s, quote=False)
for label, value in d.get("fields", {}).items():
    pat = r"(<dt>" + re.escape(label) + r"</dt>\s*<dd>)(.*?)(</dd>)"
    if not re.search(pat, h, re.S):
        sys.exit(f"no field '{label}' on {slug}")
    h = re.sub(pat, lambda m: m.group(1) + esc(value) + m.group(3), h, count=1, flags=re.S)
for label, value in d.get("keyfacts", {}).items():  # short top-of-page values: Guests, Ceremony, Food, Stay
    h = re.sub(r"(<li><span>" + re.escape(label) + r"</span><b>)(.*?)(</b></li>)", lambda m: m.group(1) + esc(value) + m.group(3), h, count=1)
if d.get("winter"):
    block = f'<dt>Winter weddings</dt>\n<dd>{esc(d["winter"])}</dd>'
    if "<dt>Winter weddings</dt>" in h:
        h = re.sub(r"<dt>Winter weddings</dt>\s*<dd>.*?</dd>", block, h, count=1, flags=re.S)
    else:
        h = h.replace("</dl>", block + "\n</dl>", 1)
line = f'<p class="checked">Confirmed by {esc(name)} by email, {esc(d["date"])}.</p>'
h, n = re.subn(r'<p class="checked">.*?</p>', line, h, count=1, flags=re.S)
if not n: sys.exit("no 'checked' line found")
if 'class="confirmed-badge"' not in h:
    h = h.replace("</h1>", '</h1>\n<p class="confirmed-badge">Confirmed by the venue</p>', 1)
open(p, "w", encoding="utf-8").write(h)
print("confirmed", slug)
