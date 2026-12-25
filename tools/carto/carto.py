"""Draws relief maps of England and Wales from official open data.
Hill shading: OS Terrain 50. Towns, stations: OS Open Names. Rivers: OS Open Rivers.
Boundaries: Office for National Statistics. All Open Government Licence v3.0.
Nothing here is guessed: every line and name comes from those files, every pin from the site's own data."""
import json, lzma, math, os, random
import cairocffi as cairo
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer

HERE = os.path.dirname(os.path.abspath(__file__))
GEO = os.path.join(HERE, "geo")
FONTS = os.path.join(HERE, "fonts")
W0, N0 = 80000, 660000                      # top-left corner of the rasters, metres on the National Grid
_tr = Transformer.from_crs(4326, 27700, always_xy=True)
CREDIT = "Contains OS data © Crown copyright 2026"


def en(lat, lng):
    return _tr.transform(lng, lat)


def _load(name):
    return json.loads(lzma.open(os.path.join(GEO, name + ".json.xz")).read())


def dec(f):
    x, y = f[0], f[1]
    pts = [(x * 10, y * 10)]
    for i in range(2, len(f), 2):
        x += f[i]; y += f[i + 1]
        pts.append((x * 10, y * 10))
    return pts


class Data:
    _c = {}

    @classmethod
    def get(cls, k):
        if k in cls._c:
            return cls._c[k]
        if k == "shade":
            p = os.path.join(GEO, "shade.npy")
            if os.path.exists(p):
                v = np.load(p)
            else:
                v = np.zeros((6600, 6000), "uint8")
                for i in range(4):
                    for j in range(3):
                        v[i * 1650:(i + 1) * 1650, j * 2000:(j + 1) * 2000] = np.array(
                            Image.open(os.path.join(GEO, f"sh_{i}{j}.avif")).convert("L"))
        elif k == "el":
            v = np.array(Image.open(os.path.join(GEO, "el.avif")).convert("L"))
        elif k == "lad":
            v = {c: (n, [dec(r) for r in rs]) for c, (n, rs) in _load("lad").items()}
        elif k == "fra":
            v = {c: (n, [dec(r) for r in rs]) for c, (n, rs) in _load("fra").items()}
        elif k == "land":
            v = [dec(r) for r in _load("land")]
            v = [r for r in v if not (max(p[0] for p in r) < 192000 and min(p[1] for p in r) > 440000 and max(p[1] for p in r) < 609000 and min(p[0] for p in r) < 160000)]
        elif k == "riv":
            v = {n: [dec(r) for r in rs] for n, rs in _load("riv").items()}
        elif k == "names":
            v = _load("names")
        elif k == "county":
            v = {n: [dec(r) for r in rs] for n, rs in _load("county").items()}
        cls._c[k] = v
        return v


def rgb(h, a=None):
    h = h.lstrip("#")
    t = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return t if a is None else t + (a,)


def rgb8(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


_fc = {}


def font(name, px):
    k = (name, round(px, 1))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(FONTS, name + ".ttf"), k[1])
    return _fc[k]


SS = 4
_big = {}


def big(f):
    k = (f.path, f.size)
    if k not in _big: _big[k] = ImageFont.truetype(f.path, f.size * SS)
    return _big[k]


def poly_bbox(rings):
    xs = [p[0] for r in rings for p in r]; ys = [p[1] for r in rings for p in r]
    return min(xs), min(ys), max(xs), max(ys)


class Map:
    """box: the ground that must be visible (E0,N0,E1,N1). room: the part of the picture it should sit in,
    as fractions left, top, right, bottom to leave clear for a title or key."""

    def __init__(s, box, W, H, st, u=1.5, room=(0.05, 0.05, 0.05, 0.05), max_scale=None):
        s.W, s.H, s.st, s.u = W, H, st, u
        l, t, r, b = room
        rw, rh = W * (1 - l - r), H * (1 - t - b)
        bw, bh = max(box[2] - box[0], 1), max(box[3] - box[1], 1)
        s.k = min(rw / bw, rh / bh)                   # pixels per metre
        if max_scale:
            s.k = min(s.k, max_scale)
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        s.E0 = cx - (W * l + rw / 2) / s.k
        s.Nt = min(cy + (H * t + rh / 2) / s.k, 659400)
        s.busy = []                                  # label rectangles already used
        s.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        s.c = cairo.Context(s.surf)
        s.c.set_line_join(cairo.LINE_JOIN_ROUND); s.c.set_line_cap(cairo.LINE_CAP_ROUND)
        s.im = None

    # ---- geometry
    def xy(s, e, n):
        return (e - s.E0) * s.k, (s.Nt - n) * s.k

    def ll(s, lat, lng):
        return s.xy(*en(lat, lng))

    def view(s, pad=0):
        return s.E0 - pad, s.Nt - s.H / s.k - pad, s.E0 + s.W / s.k + pad, s.Nt + pad

    def _sees(s, r, pad=3000):
        v = s.view(pad)
        xs = [p[0] for p in r]; ys = [p[1] for p in r]
        return not (max(xs) < v[0] or min(xs) > v[2] or max(ys) < v[1] or min(ys) > v[3])

    def path(s, rings, close=True, c=None):
        c = c or s.c
        for r in rings:
            if not s._sees(r):
                continue
            lx = ly = None
            for i, (e, n) in enumerate(r):
                x, y = s.xy(e, n)
                if i == 0:
                    c.move_to(x, y)
                elif abs(x - lx) + abs(y - ly) > 0.7 or i == len(r) - 1:
                    c.line_to(x, y)
                else:
                    continue
                lx, ly = x, y
            if close:
                c.close_path()

    # ---- base
    def base(s):
        st, W, H, c = s.st, s.W, s.H, s.c
        c.set_source_rgb(*rgb(st["sea"])); c.paint()
        land = Data.get("land")
        for w, col in st.get("shore", []):            # soft bands of lighter water along the coast
            s.path(land); c.set_line_width(w * s.u * 2); c.set_source_rgb(*rgb(col)); c.stroke()
        # relief
        v = s.view()
        M = np.float32([[s.k * 100, 0, (W0 - s.E0) * s.k + 50 * s.k], [0, s.k * 100, (s.Nt - N0) * s.k + 50 * s.k]])
        x0 = max(int((v[0] - W0) / 100) - 4, 0); y0 = max(int((N0 - v[3]) / 100) - 4, 0)
        x1 = min(int((v[2] - W0) / 100) + 5, 6000); y1 = min(int((N0 - v[1]) / 100) + 5, 6600)
        sh = Data.get("shade")[y0:y1, x0:x1]
        kk = s.k * 100
        if kk < 0.8:                                  # shrinking: average first so hills do not sparkle
            f = max(kk * 1.6, 0.05)
            sm = cv2.resize(sh, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
            fx, fy = sm.shape[1] / sh.shape[1], sm.shape[0] / sh.shape[0]
        else:
            sm, fx, fy = sh, 1, 1
        M2 = np.float32([[kk / fx, 0, M[0, 2] + x0 * kk], [0, kk / fy, M[1, 2] + y0 * kk]])
        shade = cv2.warpAffine(sm, M2, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=128)
        if kk > 2.2:
            shade = cv2.GaussianBlur(shade, (0, 0), kk * 0.22)
        el = Data.get("el")
        k4 = s.k * 400
        M3 = np.float32([[k4, 0, (W0 - s.E0) * s.k + 200 * s.k], [0, k4, (s.Nt - N0) * s.k + 200 * s.k]])
        e = cv2.warpAffine(el, M3, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        e = cv2.GaussianBlur(e, (0, 0), max(1.0, k4 * 0.6))
        stops = st["ramp"]                            # [(metres, colour)]
        m = (np.arange(256) / 7.7) ** 2
        lut = np.stack([np.interp(m, [a for a, _ in stops], [rgb8(b)[i] for _, b in stops]) for i in (2, 1, 0)], 1)
        col = cv2.LUT(cv2.merge([e, e, e]), lut.round().clip(0, 255).astype("uint8").reshape(1, 256, 3))
        g = st.get("relief", 1.0) * float(np.interp(kk, [.3, .8, 1.6, 3.0], [.72, .85, 1.0, .72]))
        d = (np.arange(256) - 128) / 128.0
        dark = np.clip(-d * g, 0, 1); lite = np.clip(d * g, 0, 1)
        sc = rgb8(st.get("shadow", "#5a4c33"))
        mul = np.stack([(1 - dark * (1 - sc[i] / 255.0)) * 255 for i in (2, 1, 0)], 1).round().astype("uint8")
        col = cv2.multiply(col, cv2.LUT(cv2.merge([shade] * 3), mul.reshape(1, 256, 3)), scale=1 / 255.0)
        add = (lite * st.get("glow", 60) * min(1, g)).round().astype("uint8")
        col = cv2.add(col, cv2.LUT(cv2.merge([shade] * 3), np.repeat(add[:, None], 3, 1).reshape(1, 256, 3)))
        s.relief_bgr = col
        rel = np.dstack([col, np.full((H, W), 255, "uint8")]).copy()
        rs = cairo.ImageSurface.create_for_data(rel.reshape(-1).data, cairo.FORMAT_ARGB32, W, H, W * 4)
        s.path(land); c.set_source_surface(rs, 0, 0); c.fill()
        if st.get("coast"):
            s.path(land); c.set_line_width(0.9 * s.u); c.set_source_rgba(*rgb(st["coast"], .8)); c.stroke()
        return s

    def rivers(s, w=1.0):
        c, st = s.c, s.st
        for n, rs in Data.get("riv").items():
            s.path(rs, close=False)
        c.set_line_width(w * s.u); c.set_source_rgba(*rgb(st["river"], .85)); c.stroke()
        return s

    def focus(s, rings, wash=.55, line=1.6):
        """Fade everything outside these areas a little and draw their edge."""
        c, st = s.c, s.st
        if wash:
            c.save(); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
            s.path(Data.get("land")); c.clip()
            g = cairo.ImageSurface(cairo.FORMAT_A8, s.W, s.H); gc = cairo.Context(g)
            gc.set_source_rgba(0, 0, 0, 1); gc.paint(); gc.set_operator(cairo.OPERATOR_CLEAR)
            s.path(rings, c=gc); gc.fill()
            c.set_source_rgba(*rgb(st["wash"], wash)); c.mask_surface(g, 0, 0); c.restore()
        if line:
            c.save()
            s.path(Data.get("land")); c.clip()
            s.path(rings); c.set_line_width(line * s.u); c.set_source_rgba(*rgb(st["edge"], .85)); c.stroke()
            c.restore()
        return s

    def edges(s, groups, w=.7, a=.5):
        c = s.c; c.save()
        s.path(Data.get("land")); c.clip()
        for rings in groups:
            s.path(rings)
        c.set_line_width(w * s.u); c.set_source_rgba(*rgb(s.st["edge"], a)); c.stroke(); c.restore()
        return s

    def ring(s, e, n, miles, label=None):
        c = s.c; x, y = s.xy(e, n); r = miles * 1609.344 * s.k
        c.save(); c.set_dash([5 * s.u, 5 * s.u]); c.arc(x, y, r, 0, 2 * math.pi)
        c.set_line_width(1.1 * s.u); c.set_source_rgba(*rgb(s.st["edge"], .65)); c.stroke(); c.restore()
        if label:
            s._ringlabels = getattr(s, "_ringlabels", []) + [(x, y, r, label)]
        return s

    # ---- moving to text
    def ink(s):
        if s.im is None:
            a = np.ndarray((s.H, s.W, 4), "uint8", s.surf.get_data()).copy()
            s.im = Image.fromarray(a[:, :, [2, 1, 0]]); s.d = ImageDraw.Draw(s.im)
        return s

    def cairo_again(s):
        """Go back from the text layer to shapes."""
        a = np.array(s.im)
        b = np.dstack([a[:, :, ::-1], np.full(a.shape[:2], 255, "uint8")]).copy()
        s._keep = b
        s.surf = cairo.ImageSurface.create_for_data(b.reshape(-1).data, cairo.FORMAT_ARGB32, s.W, s.H, s.W * 4)
        s.c = cairo.Context(s.surf); s.c.set_line_join(cairo.LINE_JOIN_ROUND); s.c.set_line_cap(cairo.LINE_CAP_ROUND)
        s.im = None
        return s

    def size(s, txt, f):
        b = big(f).getbbox(txt); b = tuple(v / SS for v in b)
        return b[2] - b[0], b[3] - b[1], b

    def free(s, r, pad=0, edge=6):
        x0, y0, x1, y1 = r[0] - pad, r[1] - pad, r[2] + pad, r[3] + pad
        e = edge * s.u
        if x0 < e or y0 < e or x1 > s.W - e or y1 > s.H - e:
            return False
        return all(x1 <= a or x0 >= c or y1 <= b or y0 >= d for a, b, c, d in s.busy)

    def take(s, r):
        s.busy.append(tuple(r))

    def spots(s, x, y, w, h, gap):
        return [(x + gap, y - h / 2), (x - gap - w, y - h / 2), (x - w / 2, y - gap - h), (x - w / 2, y + gap),
                (x + gap * .75, y - gap * .75 - h), (x + gap * .75, y + gap * .75),
                (x - gap * .75 - w, y - gap * .75 - h), (x - gap * .75 - w, y + gap * .75)]

    def text(s, x, y, txt, f, fill, halo=None, hw=0, box=None):
        """x, y is the top left of the visible letters."""
        F = big(f); b = F.getbbox(txt); pad = int(math.ceil(hw + 2))
        w = int(math.ceil((b[2] - b[0]) / SS)) + 2 * pad + 1; h = int(math.ceil((b[3] - b[1]) / SS)) + 2 * pad + 1
        ix, iy = math.floor(x), math.floor(y); fx, fy = x - ix, y - iy
        org = ((pad + fx) * SS - b[0], (pad + fy) * SS - b[1])
        def mask(sw):
            m = Image.new("L", (w * SS, h * SS), 0)
            ImageDraw.Draw(m).text(org, txt, font=F, fill=255, stroke_width=sw)
            return Image.fromarray(cv2.resize(np.array(m), (w, h), interpolation=cv2.INTER_AREA))
        at = (ix - pad, iy - pad)
        if halo and hw: s.im.paste(rgb8(halo), at, mask(int(round(hw * SS))))
        s.im.paste(rgb8(fill), at, mask(0))

    # ---- labels
    def towns(s, want=18, fname=None, sizes=(15, 13, 11.5), kinds="CT", keep=(), skip=(), area=None, faint=False, minbig=0):
        """Put on as many real town names as fit, biggest places first. area: only places inside these outlines."""
        s.ink(); st = s.st; fname = fname or st["f_town"]; done = 0; out = []; on = getattr(s, "towns_on", [])
        v = s.view(-1500); L = []; skip = set(skip) | set(on) | {"City of Westminster", "City of London", "Salford", "Ewell"}
        for n, k, x, y, big, _, dist in Data.get("names")["towns"]:
            e, nn = x * 100, y * 100
            if (k not in kinds and n not in keep) or n in skip or big < minbig: continue
            if not (v[0] < e < v[2] and v[1] < nn < v[3]) or any(ord(ch) > 0x2ff or ch in "ŵŷŴŶ" for ch in n): continue
            if area and not inside(e, nn, area): continue
            r = {"C": 0, "T": 1, "V": 2}[k]
            L.append((0 if n in keep else 1, r, -big, n, e, nn, r))
        L.sort(key=lambda t: t[:3])
        for _k, _r, _, n, e, nn, r in L:
            if done >= want: break
            x, y = s.xy(e, nn); f = font(fname[0] if r == 0 else fname[1], sizes[r] * s.u)
            w, h, b = s.size(n, f); g = 6.5 * s.u; dotr = (3.1, 2.6, 2.2)[r] * s.u
            under = not s.free((x - dotr, y - dotr, x + dotr, y + dotr), 1.5 * s.u)
            if under:                                 # only when a pin itself hides the dot, and only close by
                pp = getattr(s, "_pins", None)
                if not (r < 2 and big_ok(-_) and pp and any(math.hypot(px - x, py - y) < pp[2] + dotr + 1 for px, py in pp[1])): continue
            opts = s.spots(x, y, w, h, g) if not under else [q for gg in (12, 16, 20) for q in s.spots(x, y, w, h, gg * s.u)]
            if under: dotr = 0
            for (tx, ty) in opts:
                R = (tx - 2 * s.u, ty - 2 * s.u, tx + w + 2 * s.u, ty + h + 2 * s.u)
                if s.free(R):
                    s.take(R)
                    if dotr: s.take((x - dotr, y - dotr, x + dotr, y + dotr))
                    out.append((n, x, y, tx, ty, f, b, r, dotr)); done += 1
                    break
        col = st.get("town2", st["town"]) if faint else st["town"]
        for n, x, y, tx, ty, f, b, r, dotr in out:
            if dotr: s.d.ellipse((x - dotr, y - dotr, x + dotr, y + dotr), fill=st["paper"], outline=col, width=max(1, int(1.3 * s.u)))
            s.text(tx, ty, n, f, col, st["halo"], 2.0 * s.u, b)
        s.towns_on = on + [o[0] for o in out]
        return s

    def place(s, e, n, name, size=17, fname=None):
        """One place in bold, for the town a page is about."""
        s.ink(); st = s.st; x, y = s.xy(e, n); f = font(fname or st["f_num"], size * s.u); w, h, b = s.size(name, f); r = 5 * s.u
        s.towns_on = getattr(s, "towns_on", []) + [name]
        for tx, ty in s.spots(x, y, w, h, 9 * s.u) + s.spots(x, y, w, h, 20 * s.u):
            R = (tx - 3 * s.u, ty - 3 * s.u, tx + w + 3 * s.u, ty + h + 3 * s.u)
            if s.free(R):
                s.take(R); s.take((x - r, y - r, x + r, y + r))
                s.d.ellipse((x - r, y - r, x + r, y + r), fill=st["ink"], outline=st["halo"], width=max(1, int(1.6 * s.u)))
                s.text(tx, ty, name, f, st["ink"], st["halo"], 2.6 * s.u, b); break
        return s

    def stations(s, names, size=11.5, fname=None):
        """Mark named railway stations with a small square."""
        s.ink(); st = s.st
        S = {n: (x * 100, y * 100) for n, x, y in Data.get("names")["stations"]}
        f = font(fname or st["f_town"][1], size * s.u)
        for n in names:
            if n not in S: continue
            x, y = s.xy(*S[n]); r = 3.4 * s.u
            if not (0 < x < s.W and 0 < y < s.H): continue
            lab = n + " station"; w, h, b = s.size(lab, f)
            for tx, ty in s.spots(x, y, w, h, 7 * s.u):
                R = (tx - 2 * s.u, ty - 2 * s.u, tx + w + 2 * s.u, ty + h + 2 * s.u)
                if s.free(R):
                    s.take(R); s.take((x - r, y - r, x + r, y + r))
                    s.d.rectangle((x - r, y - r, x + r, y + r), fill=st["rail"], outline=st["paper"], width=max(1, int(1.2 * s.u)))
                    s.text(tx, ty, lab, f, st["rail"], st["halo"], 2 * s.u, b)
                    break
        return s

    def spread(s, pts, r, gap=1.12, rounds=400):
        """Nudge overlapping pins apart. Returns new centres."""
        P = [list(p) for p in pts]; mind = 2 * r * gap
        for _ in range(rounds):
            moved = False
            for i in range(len(P)):
                for j in range(i + 1, len(P)):
                    dx, dy = P[j][0] - P[i][0], P[j][1] - P[i][1]; d = math.hypot(dx, dy)
                    if d < mind:
                        if d < 1e-3: dx, dy, d = 1, .3, 1.04
                        m = (mind - d) / 2 + .1; ux, uy = dx / d, dy / d
                        P[i][0] -= ux * m; P[i][1] -= uy * m; P[j][0] += ux * m; P[j][1] += uy * m; moved = True
            for i, (ox, oy) in enumerate(pts):
                P[i][0] += (ox - P[i][0]) * .02; P[i][1] += (oy - P[i][1]) * .02
                P[i][0] = min(max(P[i][0], r + 4), s.W - r - 4); P[i][1] = min(max(P[i][1], r + 4), s.H - r - 4)
            if not moved: break
        return P

    def apart(s, pts, R, gap=1.5, rounds=500):
        """Nudge circles of different sizes until none overlap."""
        P = [list(p) for p in pts]
        for _ in range(rounds):
            moved = False
            for i in range(len(P)):
                for j in range(i + 1, len(P)):
                    dx, dy = P[j][0] - P[i][0], P[j][1] - P[i][1]; d = math.hypot(dx, dy) or .01; m = R[i] + R[j] + gap * s.u
                    if d < m: q = (m - d) / 2 + .05; P[i][0] -= dx / d * q; P[i][1] -= dy / d * q; P[j][0] += dx / d * q; P[j][1] += dy / d * q; moved = True
            for i in range(len(P)): P[i][0] = min(max(P[i][0], R[i] + 4), s.W - R[i] - 4); P[i][1] = min(max(P[i][1], R[i] + 4), s.H - R[i] - 4)
            if not moved: break
        return [tuple(p) for p in P]

    def place_pins(s, items, r=11, numbered=True, fnum=None):
        """items: dicts with lat,lng (or e,nn), n (name), c (colour) and num, both optional. Returns centres as fractions."""
        s.ink(); st = s.st; R = r * s.u
        true = [s.xy(i["e"], i["nn"]) if "e" in i else s.ll(i["lat"], i["lng"]) for i in items]
        pos = s.spread(true, R) if numbered else [list(p) for p in true]
        if numbered:                                  # leader lines where a pin had to move
            for (a, b), (x, y) in zip(true, pos):
                if math.hypot(a - x, b - y) > R * .9:
                    s.d.line((a, b, x, y), fill=st["pin"], width=max(1, int(1.2 * s.u)))
                    q = 2.2 * s.u; s.d.ellipse((a - q, b - q, a + q, b + q), fill=st["pin"])
        for x, y in pos: s.take((x - R - 1, y - R - 1, x + R + 1, y + R + 1))
        s._pins = (items, pos, R, {}, fnum, numbered); s.named = 0
        return [(round(x / s.W, 4), round(y / s.H, 4)) for x, y in pos]

    def name_pins(s, size=13, fname=None, tries=80, seed=3, only=None):
        s.ink(); st = s.st; items, pos, R, had, fnum, numbered = s._pins
        f = font(fname or st["f_pin"], size * s.u); geo = [s.size(i["n"], f) for i in items]
        rnd = random.Random(seed); best = {}; base = list(s.busy)
        idx = [i for i in range(len(items)) if (only is None or i in only) and i not in had]
        order = sorted(idx, key=lambda i: -geo[i][0])
        for t in range(tries):
            s.busy = list(base); cur = {}
            for i in order:
                x, y = pos[i]; w, h, b = geo[i]
                for tx, ty in s.spots(x, y, w, h, R + 4 * s.u):
                    B = (tx - 2.5 * s.u, ty - 2.5 * s.u, tx + w + 2.5 * s.u, ty + h + 2.5 * s.u)
                    if s.free(B): s.take(B); cur[i] = (tx, ty); break
            if len(cur) > len(best): best = cur
            if len(best) == len(idx): break
            miss = [i for i in order if i not in cur]; rest = [i for i in order if i in cur]; rnd.shuffle(rest); order = miss + rest
        s.busy = list(base)
        for i, (tx, ty) in best.items():
            w, h, b = geo[i]; s.take((tx - 2 * s.u, ty - 2 * s.u, tx + w + 2 * s.u, ty + h + 2 * s.u))
        s._pins = (items, pos, R, {**had, **{i: (best[i], geo[i], f) for i in best}}, fnum, numbered); s.named = len(had) + len(best)
        return s

    def under(s):
        """Draw the dots now, so town names and venue names go on top of them."""
        items, pos, R, placed, fnum, numbered = s._pins; s.ink(); s.cairo_again(); c = s.c
        for it, (x, y) in zip(items, pos):
            c.arc(x, y, R, 0, 7); c.set_source_rgb(*rgb(it.get("c") or s.st["pin"])); c.fill_preserve()
            c.set_line_width(1.1 * s.u); c.set_source_rgb(*rgb(s.st["pinline"])); c.stroke()
        s.ink(); s._under = True; return s

    def draw_pins(s):
        items, pos, R, placed, fnum, numbered = s._pins; st = s.st
        if getattr(s, "_under", False):
            for i, ((tx, ty), (w, h, b), f) in placed.items(): s.text(tx, ty, items[i]["n"], f, st["ink"], st["halo"], 2.4 * s.u, b)
            return s
        for i, ((tx, ty), (w, h, b), f) in placed.items():
            s.text(tx, ty, items[i]["n"], f, st["ink"], st["halo"], 2.4 * s.u, b)
        s.cairo_again(); c = s.c
        for it, (x, y) in zip(items, pos):
            c.arc(x, y + 1.2 * s.u, R + .4 * s.u, 0, 7); c.set_source_rgba(0, 0, 0, .22); c.fill()
            c.arc(x, y, R, 0, 7); c.set_source_rgb(*rgb(it.get("c") or st["pin"])); c.fill()
            c.arc(x, y, R - .1 * s.u, 0, 7); c.set_line_width(1.5 * s.u); c.set_source_rgb(*rgb(st["pinline"])); c.stroke()
        s.ink()
        if numbered:
            for i, (it, (x, y)) in enumerate(zip(items, pos)):
                t = str(it.get("num", i + 1)); f = font(fnum or st["f_num"], R * (1.12 if len(t) < 3 else .9))
                w, h, b = s.size(t, f); s.text(x - w / 2, y - h / 2, t, f, st["pinline"], box=b)
        return s

    def pin(s, x, y, R, col):
        """The big map pin for the place a picture is about. x, y is its point."""
        s.cairo_again(); c = s.c; k = s.u; st = s.st; cy = y - R * 1.45
        c.save(); c.translate(x, y); c.scale(1, .36); c.arc(0, 0, R * .55, 0, 7); c.restore(); c.set_source_rgba(0, 0, 0, .25); c.fill()
        c.move_to(x, y); c.curve_to(x - R * .35, y - R * .6, x - R, cy + R * .55, x - R, cy); c.arc(x, cy, R, math.pi, 2 * math.pi)
        c.curve_to(x + R, cy + R * .55, x + R * .35, y - R * .6, x, y); c.close_path()
        c.set_source_rgb(*rgb(col)); c.fill_preserve(); c.set_line_width(1.8 * k); c.set_source_rgb(*rgb(st["pinline"])); c.stroke()
        c.arc(x, cy, R * .36, 0, 7); c.set_source_rgb(*rgb(st["pinline"])); c.fill(); s.ink()
        return s

    def dots(s, items, pos, R):
        """Thousands of small dots, drawn before the town names."""
        s.ink(); s.cairo_again(); c = s.c
        for it, (x, y) in zip(items, pos):
            c.arc(x, y, R, 0, 7); c.set_source_rgba(*rgb(it.get("c") or s.st["pin"], .82)); c.fill()
        s.ink(); return s

    def panel(s, x, y, w, h, fill=None, a=.93, r=6):
        s.ink(); s.cairo_again(); c = s.c; r *= s.u
        c.new_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
        c.set_source_rgba(*rgb(fill or s.st["paper"], a)); c.fill(); s.ink()
        return s

    def title(s, big_, small=None, corner="bl", fbig=None, fsmall=None, sb=27, ss=13.5, reserve_only=False, pad=14, inset=18):
        """A small plate with the map's name. Call with reserve_only first so labels keep clear. Both parts may have line breaks."""
        s.ink(); st = s.st; u = s.u; F = font(fbig or st["f_title"], sb * u); f = font(fsmall or st["f_sub"], ss * u); lb = sb * 1.16 * u; lh = ss * 1.38 * u
        w, h = s.plate_size(big_, small, sb, ss, pad); x = inset * u if "l" in corner else s.W - w - inset * u; y = inset * u if "t" in corner else s.H - h - inset * u
        if reserve_only:
            s.take((x - 6 * u, y - 6 * u, x + w + 6 * u, y + h + 6 * u)); return s
        s.panel(x, y, w, h); ty = y + pad * u * .92; ref = s.size("Hx", F)[2][1]
        for t in big_.split("\n"): s.text(x + pad * u, ty + s.size(t, F)[2][1] - ref, t, F, st["title"]); ty += lb
        ty += 14 * u - (lb - s.size("Hx", F)[1]); top = s.size("Hx", f)[2][1]
        for t in (small or "").split("\n") if small else []: s.text(x + pad * u, ty + s.size(t, f)[2][1] - top, t, f, st["sub"]); ty += lh
        return s

    def best_corner(s, w, h, prefer=("bl", "tl", "tr", "br"), inset=18):
        """The corner whose plate would cover the fewest pins."""
        u = s.u; best = None
        for q, c in enumerate(prefer):
            x = inset * u if "l" in c else s.W - w - inset * u
            y = inset * u if "t" in c else s.H - h - inset * u
            hit = sum(1 for px, py in s._pins[1] if x - 16 * u < px < x + w + 16 * u and y - 16 * u < py < y + h + 16 * u)
            if best is None or (hit, q) < best[:2]: best = (hit, q, c)
        return best[2]

    def plate_size(s, big_, small=None, sb=27, ss=13.5, pad=14):
        st = s.st; u = s.u; F = font(st["f_title"], sb * u); f = font(st["f_sub"], ss * u); B = big_.split("\n"); L = (small or "").split("\n") if small else []
        w = max([s.size(t, F)[0] for t in B] + [s.size(t, f)[0] for t in L]) + 2 * pad * u
        return w, s.size("Hx", F)[1] + (len(B) - 1) * sb * 1.16 * u + (11 * u + ss * 1.38 * u * len(L) if L else 0) + 2 * pad * u * .92

    def scalebar(s, corner="br", inset=20, reserve_only=False, size=10.5):
        s.ink(); u = s.u; st = s.st
        for mi in (100, 50, 25, 20, 10, 5, 2, 1):
            w = mi * 1609.344 * s.k
            if w < s.W * .2: break
        f = font(st["f_town"][1], size * u); lab = f"{mi} mile" + ("s" if mi != 1 else "")
        tw, th, b = s.size(lab, f); x1 = s.W - inset * u; x0 = x1 - w; y = s.H - inset * u - 13 * u
        if corner == "tr": y = inset * u + th + 8 * u
        if corner == "bl": x0 = inset * u; x1 = x0 + w
        if reserve_only:
            s.take((x0 - 8 * u, y - th - 14 * u, s.W if corner != "bl" else x1 + 8 * u, s.H if corner != "tr" else y + 8 * u)); return s
        s.d.line((x0, y, x1, y), fill=st["halo"], width=int(4.4 * u)); s.d.line((x0, y, x1, y), fill=st["ink"], width=max(1, int(1.5 * u)))
        for q in (x0, x1): s.d.line((q, y - 4 * u, q, y + 1 * u), fill=st["ink"], width=max(1, int(1.5 * u)))
        s.text((x0 + x1) / 2 - tw / 2, y - th - 7 * u, lab, f, st["ink"], st["halo"], 1.8 * u, b)
        return s

    def credit(s, txt=None, size=7.6, corner="br"):
        s.ink(); u = s.u; f = font(s.st["f_town"][1], size * u); t = txt or CREDIT
        w, h, b = s.size(t, f); x = s.W - w - 8 * u if "r" in corner else 8 * u
        s.text(x, s.H - h - 7 * u, t, f, s.st["sub"], s.st["halo"], 1.4 * u, b)
        return s

    def ringlabels(s):
        s.ink(); u = s.u; f = font(s.st["f_town"][1], 10.5 * u)
        for x, y, r, t in getattr(s, "_ringlabels", []):
            w, h, b = s.size(t, f)
            for a in (-90, 90, -45, 45, -135, 135, 0, 180, -70, -110, 70, 110):
                q = math.radians(a); cx, cy = x + r * math.cos(q), y + r * math.sin(q)
                R = (cx - w / 2 - 3 * u, cy - h / 2 - 3 * u, cx + w / 2 + 3 * u, cy + h / 2 + 3 * u)
                if s.free(R):
                    s.take(R); s.text(cx - w / 2, cy - h / 2, t, f, s.st["sub"], s.st["halo"], 2.6 * u, b); break
        return s

    def save(s, path, q=74):
        s.ink(); os.makedirs(os.path.dirname(path), exist_ok=True)
        if path.endswith(".webp"): s.im.save(path, "WEBP", quality=q, method=5)
        elif path.endswith(".jpg"): s.im.save(path, "JPEG", quality=q, optimize=True, progressive=True)
        else: s.im.save(path)
        return os.path.getsize(path)


def big_ok(size):
    return size >= 34000


def inside(e, n, rings):
    hit = False
    for r in rings:
        j = len(r) - 1
        for i in range(len(r)):
            (x1, y1), (x2, y2) = r[i], r[j]
            if (y1 > n) != (y2 > n) and e < (x2 - x1) * (n - y1) / (y2 - y1) + x1: hit = not hit
            j = i
    return hit


# ---- areas
_byname = None


def county(*names):
    C = Data.get("county")
    return [r for n in names for r in C[n]]


def county_of(e, n):
    for k, rs in Data.get("county").items():
        b = poly_bbox(rs)
        if b[0] <= e <= b[2] and b[1] <= n <= b[3] and inside(e, n, rs): return k


def councils(*names):
    global _byname
    lad = Data.get("lad")
    if _byname is None:
        _byname = {n: c for c, (n, _) in lad.items()}
    return [lad[_byname[n]][1] for n in names]


def merge(groups):
    """Join council shapes into one outline."""
    from shapely.geometry import Polygon, MultiPolygon
    from shapely.ops import unary_union
    P = []
    for rings in groups:
        for r in rings:
            if len(r) > 3:
                p = Polygon(r).buffer(0)
                if p.area > 0: P.append(p)
    # holes come through as separate rings inside a bigger one; none of our counties need them
    m = unary_union([p.buffer(25) for p in P]).buffer(-25)
    L = m.geoms if isinstance(m, MultiPolygon) else [m]
    return [list(g.exterior.coords) for g in L if g.area > 2e5]
