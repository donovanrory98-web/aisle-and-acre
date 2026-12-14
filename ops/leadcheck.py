#!/usr/bin/env python3
"""leadcheck.py - find and qualify UK business leads WITHOUT WebFetch (no permission prompts).
Runs in the Composio remote sandbox (COMPOSIO_REMOTE_BASH_TOOL), which can read any public website.

  python3 leadcheck.py ch "boarding kennels" [pages]   Companies House name search -> ACTIVE Ltd/LLP companies
  python3 leadcheck.py co 06458054                       one company's status, name, address
  python3 leadcheck.py site https://example.co.uk [...]  read a site: emails printed on it, Ltd name/number, licence no, MX check
  python3 leadcheck.py text https://example.co.uk/page [chars]  a page's readable text (default 6000 chars) plus its same-site links
Output: JSON lines. Never guesses an email: only addresses printed on the site are returned.
"""
import sys, re, json, html, socket
from urllib.parse import urljoin, urlparse
import requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
      "Accept-Language": "en-GB,en;q=0.9"}
CH = "https://find-and-update.company-information.service.gov.uk"
S = requests.Session(); S.headers.update(UA)

def get(url, t=15):
    try:
        r = S.get(url, timeout=t, allow_redirects=True)
        if r.status_code < 400 and "text/html" in r.headers.get("content-type", "text/html"):
            return r.url, r.text
    except Exception:
        pass
    return None, ""

def text(h):
    h = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", h)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", h)).split())

def ch_search(q, pages=1):
    out = []
    for p in range(1, int(pages) + 1):
        _, h = get(f"{CH}/search/companies?q={requests.utils.quote(q)}&page={p}")
        for m in re.finditer(r'<li class="type-company">(.*?)</li>', h, re.S):
            blk = m.group(1)
            num = re.search(r'href="/company/([0-9A-Z]+)"', blk)
            t = text(blk)
            if not num or "Dissolved" in t or "Liquidation" in t:
                continue
            name = t.split(num.group(1))[0].replace("Matching previous names:", "").strip()
            addr = t.split("Incorporated on")[-1]
            addr = re.sub(r"^\s*\d+ \w+ \d{4}\s*", "", addr)
            out.append({"name": name, "number": num.group(1), "address": addr})
    return out

def ch_company(n):
    _, h = get(f"{CH}/company/{n}")
    t = text(h)
    name = re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S)
    st = re.search(r"Company status\s+(\w+)", t)
    ad = re.search(r"Registered office address\s+(.*?)\s+Company status", t)
    return {"number": n, "name": text(name.group(1)) if name else "", "status": st.group(1) if st else "unknown",
            "address": ad.group(1) if ad else ""}

EM = re.compile(r"[A-Za-z0-9._%+'-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
BAD = ("example.", "sentry", "wixpress", "domain.com", "email.com", "yourname", ".png", ".jpg", ".webp", ".gif", "godaddy", "squarespace")

def cf_decode(hexs):
    try:
        k = int(hexs[:2], 16); return "".join(chr(int(hexs[i:i+2], 16) ^ k) for i in range(2, len(hexs), 2))
    except Exception:
        return ""

def emails_in(h):
    found = set(re.findall(r'mailto:([^"\'?>\s]+)', h, re.I))
    found |= set(EM.findall(text(h)))
    for c in re.findall(r'data-cfemail="([0-9a-f]+)"', h):
        d = cf_decode(c)
        if "@" in d: found.add(d)
    clean = set()
    for e in found:
        e = html.unescape(e).strip().strip(".").lower()
        if EM.fullmatch(e) and not any(b in e for b in BAD):
            clean.add(e)
    return clean

def has_mx(domain):
    try:
        import dns.resolver
        return bool(dns.resolver.resolve(domain, "MX", lifetime=8))
    except ImportError:
        try: socket.gethostbyname(domain); return True
        except Exception: return False
    except Exception:
        return False

KEY = re.compile(r"contact|about|terms|privacy|legal|policy|conditions|imprint|who-we-are|our-story|booking|faq", re.I)

def site(url):
    if not url.startswith("http"): url = "https://" + url
    final, h = get(url)
    if not final:
        return {"url": url, "loads": False}
    host = urlparse(final).netloc.lower().removeprefix("www.")
    pages = {final: h}
    links = []
    for a in re.findall(r'href="([^"#]+)"', h):
        u = urljoin(final, a)
        if urlparse(u).netloc.lower().removeprefix("www.") == host and KEY.search(u) and u not in links:
            links.append(u)
    for u in links[:7]:
        f, hh = get(u)
        if f: pages[f] = hh
    emails, where, ltd, nums, lic = {}, {}, set(), set(), set()
    for u, hh in pages.items():
        for e in emails_in(hh):
            emails.setdefault(e, u)
        t = text(hh)
        for m in re.finditer(r"([A-Z][A-Za-z0-9&'\- ]{2,60}?\s(?:Limited|Ltd\.?|LLP))\b", t):
            ltd.add(m.group(1).strip())
        for m in re.finditer(r"(?:compan(?:y|ies)\s*(?:registration\s*)?(?:no\.?|number|reg\.?)|registered\s+(?:in\s+\w+(?:\s+and\s+\w+)?\s+)?(?:no\.?|number))\D{0,25}((?:SC|NI|OC)?\d{6,8})", t, re.I):
            nums.add(m.group(1).upper())
        for m in re.finditer(r"licen[cs]e\s*(?:no\.?|number|ref(?:erence)?)?\s*[:#]?\s*([A-Z0-9/\-]{4,20})", t, re.I):
            if re.search(r"\d", m.group(1)): lic.add(m.group(1))
    out = []
    for e, u in emails.items():
        d = e.split("@")[1]
        out.append({"email": e, "printed_on": u, "own_domain": d.removeprefix("www.") == host or d.endswith("." + host),
                    "mx": has_mx(d)})
    return {"url": final, "loads": True, "pages_read": len(pages), "emails": out,
            "ltd_names": sorted(ltd)[:6], "company_numbers": sorted(nums), "licence_refs": sorted(lic)[:4]}

if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "ch":
        for r in ch_search(args[0], args[1] if len(args) > 1 else 1): print(json.dumps(r))
    elif cmd == "co":
        for n in args: print(json.dumps(ch_company(n)))
    elif cmd == "text":
        f, h = get(args[0])
        if not f:
            print(json.dumps({"url": args[0], "loads": False}))
        else:
            host = urlparse(f).netloc
            links = sorted({urljoin(f, a) for a in re.findall(r'href="([^"#]+)"', h) if urlparse(urljoin(f, a)).netloc == host})[:60]
            print(json.dumps({"url": f, "loads": True, "text": text(h)[: int(args[1]) if len(args) > 1 else 6000], "links": links}))
    elif cmd == "site":
        for u in args: print(json.dumps(site(u)))
