"""Helpers for credited Wikimedia Commons photos, shared by the directory sites' tools/photos.py.
A slot is (file name on Commons, original width, original height, author, licence)."""
import hashlib, os, urllib.parse, urllib.request

LIC_URL = {"CC BY-SA 2.0": "https://creativecommons.org/licenses/by-sa/2.0/", "CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/",
           "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/", "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/",
           "CC BY 2.0": "https://creativecommons.org/licenses/by/2.0/", "CC0": "https://creativecommons.org/publicdomain/zero/1.0/"}


def urls(fn, width, want=1280):
    f = fn.replace(" ", "_")
    md = hashlib.md5(f.encode("utf-8")).hexdigest()
    q = urllib.parse.quote(f, safe="-_.~")
    if width > want:
        return f"https://thumb.wikimedia.org/wikipedia/commons/thumb/{md[0]}/{md[:2]}/{q}/{want}px-{q}"
    return f"https://upload.wikimedia.org/wikipedia/commons/{md[0]}/{md[:2]}/{q}"


def source(fn):
    return "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(fn.replace(" ", "_"), safe="-_.~,()'")


def fetch(url, dest, ua):
    """Download once per build. Returns True if a real JPEG is in place."""
    if os.path.exists(dest) and os.path.getsize(dest) > 10000:
        return True
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": ua})
        with urllib.request.urlopen(req, timeout=40) as r:
            data = r.read()
        if len(data) < 10000 or data[:2] != b"\xff\xd8":
            print("photos: not a jpeg", url); return False
        open(dest, "wb").write(data)
        return True
    except Exception as e:
        print("photos: could not fetch", url, e)
        return False


def credit_html(p, esc):
    """'Photo: Author, CC BY-SA 2.0' with links to the Commons page and the licence."""
    a = f'<a href="{esc(source(p["file"]))}" rel="noopener">{esc(p["author"])}</a>'
    lic = p["license"]
    if lic in LIC_URL:
        return f'Photo: {a}, <a href="{LIC_URL[lic]}" rel="license noopener">{esc(lic)}</a>'
    return f"Photo: {a}, public domain"


def cdn(path, w, q=74):
    return f"/.netlify/images?url={urllib.parse.quote(path, safe='/')}&amp;w={w}&amp;q={q}"
