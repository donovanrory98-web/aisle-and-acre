"""Tag outbound links to businesses so they can see visits from us in their own analytics.

Adds ?utm_source=<our domain>&utm_medium=referral&utm_campaign=listing to every
<a href="http..."> on the built site that points at another website, except big
platforms, government and reference sites (no point tagging those). Idempotent:
links that already carry utm_source are left alone. Runs after the site build.
Usage: python3 tools/utm.py <ourdomain>   e.g. python3 tools/utm.py thatchandtrail.com
"""
import html as htmllib
import os
import re
import sys
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

OURS = {"thatchandtrail.com", "aisleandacre.co.uk", "wattwell.co.uk", "pawsfold.co.uk",
        "sweepandstove.co.uk", "castandcreel.co.uk", "leadandlane.co.uk",
        "stirrupandstable.co.uk", "wealdcraft.co.uk"}
SKIP = ("google.", "goo.gl", "g.page", "gstatic", "googleapis", "facebook.", "fb.com", "instagram.",
        "twitter.", "x.com", "tiktok.", "youtube.", "youtu.be", "linkedin.", "pinterest.", "wa.me",
        "whatsapp.", "apple.com", "nationalrail.", "trainline.", "openstreetmap.", "wikipedia.",
        "gov.uk", "gov.wales", "nhs.uk", "ico.org.uk", "netlify.", "github.", "schema.org",
        "cloudflare", "jsdelivr", "unpkg", "what3words", "tripadvisor.", "booking.com", "airbnb.",
        "ofgem.", "mcscertified.", "hetas.", "apics.", "nacs.", "guild-of-master-sweeps", "ahrefs.")

HREF = re.compile(r'(<a\b[^>]*?\bhref=)(["\'])(https?://[^"\']+)\2', re.I)


def tag(url, source):
    try:
        p = urlsplit(url)
    except ValueError:
        return url
    host = (p.hostname or "").lower()
    if not host or host.removeprefix("www.") in OURS or any(s in host for s in SKIP):
        return url
    q = parse_qsl(p.query, keep_blank_values=True)
    if any(k.lower() == "utm_source" for k, _ in q):
        return url
    q += [("utm_source", source), ("utm_medium", "referral"), ("utm_campaign", "listing")]
    return urlunsplit((p.scheme, p.netloc, p.path or "/", urlencode(q), p.fragment))


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else "directory"
    root = "site"
    files = changed = links = 0
    for dirpath, _, names in os.walk(root):
        for n in names:
            if not n.endswith(".html"):
                continue
            path = os.path.join(dirpath, n)
            with open(path, encoding="utf-8") as f:
                html = f.read()
            count = [0]

            def sub(m):
                raw = htmllib.unescape(m.group(3))
                new = tag(raw, source)
                if new == raw:
                    return m.group(0)
                count[0] += 1
                return m.group(1) + m.group(2) + new.replace("&", "&amp;") + m.group(2)

            out = HREF.sub(sub, html)
            files += 1
            if out != html:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(out)
                changed += 1
                links += count[0]
    print(f"utm: {links} links tagged in {changed} of {files} pages ({source})")


if __name__ == "__main__":
    main()
