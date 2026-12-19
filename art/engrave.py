"""Draws creatures as copperplate engravings: solid forms, shaded only with lines that follow the form.
Units are 168 x 124 per plate; everything is worked at S pixels per unit and reduced at the end."""
import numpy as np, cv2
from scipy.interpolate import splprep, splev
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt, gaussian_filter
S = 8; W, H = 168 * S, 124 * S
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32) / S
L = np.array([-.48, -.62, .62]); L /= np.linalg.norm(L)
rng = np.random.default_rng(4)
def field(scale, seed):  # smooth noise, about -1..1
    r = np.random.default_rng(seed); n = r.standard_normal((int(H / S / scale) + 4, int(W / S / scale) + 4)).astype(np.float32)
    return np.clip(cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC), -2, 2) / 1.6
PRESS = field(5, 1)  # uneven pressure of the burin
def smooth(p, n=220, closed=False):
    p = np.asarray(p, float)
    if closed: p = np.vstack([p, p[:1]])
    k = min(3, len(p) - 1); tck, _ = splprep(p.T, s=0, k=k, per=closed); return np.array(splev(np.linspace(0, 1, n), tck)).T
def lines(u, sp, w):  # ink where coordinate u is near a multiple of sp; w = line width in units
    g = np.hypot(*np.gradient(u)) * S + 1e-6; d = np.abs((u / sp + .5) % 1 - .5) * sp / np.maximum(g, .25)
    return np.clip((w / 2 - d) * S + .5, 0, 1)
class Plate:
    def __init__(s): s.ink = np.zeros((H, W), np.float32); s.body = np.zeros((H, W), np.float32)
    def lay(s, m, ink):  # a form in front hides what is behind it
        s.ink = s.ink * (1 - m) + ink * m; s.body = np.maximum(s.body, m)
    def shade(s, tone, u, u2, sp, dark=1.):
        t = np.clip(tone * dark + PRESS * .05, 0, 1)
        a = lines(u, sp, np.clip((t - .2) * 1.0, 0, .8) * sp); b = lines(u2, sp * 1.1, np.clip((t - .62) * 1.3, 0, .55) * sp)
        return np.maximum(a, b)
    def tube(s, pts, tex=None, sp=1.35, dark=1., parts=1, lw=.5, cap=True, belly=0, n=260):
        c = smooth([p[:3] for p in pts], n); xy, r = c[:, :2], np.maximum(c[:, 2], .12)
        d = np.gradient(xy, axis=0); T = d / (np.hypot(*d.T)[:, None] + 1e-9); N = np.c_[-T[:, 1], T[:, 0]]
        arc = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]; cuts = np.linspace(0, n - 1, parts + 1).astype(int)
        for a, b in zip(cuts[:-1], cuts[1:]):
            lo = np.maximum(((xy[a:b + 1] - r[a:b + 1, None] - 1) * S).min(0).astype(int), 0); hi = ((xy[a:b + 1] + r[a:b + 1, None] + 1) * S).max(0).astype(int) + 1
            sl = np.s_[lo[1]:min(hi[1], H), lo[0]:min(hi[0], W)]; X, Y = XX[sl], YY[sl]
            if X.size == 0: continue
            dist, j = cKDTree(xy[a:b + 1]).query(np.c_[X.ravel(), Y.ravel()]); j = j + a
            q = np.c_[X.ravel(), Y.ravel()] - xy[j]; along = (q * T[j]).sum(1); v = (q * N[j]).sum(1) / r[j]; rr = r[j]
            inside = dist < rr; step = arc[-1] / n
            if a > 0: inside &= ~((j == a) & (along < -step))
            if b < n - 1: inside &= ~((j == b) & (along > step))
            if not cap: inside &= ~(((j == 0) & (along < -step)) | ((j == n - 1) & (along > step)))
            v = np.where((j == 0) | (j == n - 1), np.sign(v) * np.minimum(dist / rr, 1), v); v = np.clip(v, -1, 1)
            h = np.sqrt(1 - v * v); nx, ny = N[j, 0] * v, N[j, 1] * v; tone = 1 - np.clip(nx * L[0] + ny * L[1] + h * L[2], 0, 1)
            R = lambda z: z.reshape(X.shape).astype(np.float32)
            u = arc[j] + along + .55 * rr * h
            press = PRESS[sl]; t = np.clip(R(tone) * dark + press * .05, 0, 1)
            U = R(u); ink = lines(U, sp, np.clip((t - .24) * 1.05, 0, .8) * sp)
            ink = np.maximum(ink, lines(R(v * rr * 1.0), sp, np.clip((t - .66) * 1.3, 0, .5) * sp))
            if tex == 'scales':
                k = np.clip(rr * .34, .9, 2.3); row = np.floor((arc[j] + along) / k); ph = (np.arcsin(v) * rr / (k * 1.15) + .5 * (row % 2)) % 1 - .5
                fr = (arc[j] + along) / k - row; e = np.abs(fr - (.15 + .8 * np.sqrt(np.clip(1 - (2 * ph) ** 2, 0, 1))))
                sc = np.clip((.11 + .13 * tone) - e, 0, .12) / .12; ink = np.maximum(ink * .75, R(sc) * (t > .16))
            if belly: # plated underside
                side = v * belly > .42; pl = lines(R(arc[j] + along + 1.2 * np.abs(v) * rr * .5), max(sp * 1.5, 1.8), np.full(X.shape, .34, np.float32)); ink = np.where(R(side) > 0, np.maximum(pl, lines(U, sp, np.clip((t - .5), 0, .5) * sp)), ink)
                ink = np.maximum(ink, np.clip(.22 - np.abs(R(v) * belly - .42) * R(rr), 0, .1) / .1)
            if tex == 'suckers':
                k = np.clip(rr * .62, .8, 3); g = ((arc[j] + along) / k) % 1 - .5; e = np.hypot(g * k, (v - .45) * rr) / (k * .36); ink = np.where(R(e) < 1, np.clip((R(e) - .55) * 4, 0, 1), ink)
            edge = (1 - np.abs(v)) * rr; w = lw * (1 + .9 * np.clip(tone - .45, 0, 1)) * np.clip(rr / 2, .45, 1); ink = np.maximum(ink, np.clip((R(w) - R(edge)) * S + .5, 0, 1))
            m = R(inside.astype(np.float32)); s.ink[sl] = s.ink[sl] * (1 - m) + ink * m; s.body[sl] = np.maximum(s.body[sl], m)
        return xy, r, T, N
    def form(s, pts, puff=8, ang=60, sp=1.35, dark=1., lw=.5, closed=True, sm=True, radiate=None, flat=0, warp=.9):
        c = smooth(pts, 400, True) if sm else np.asarray(pts, float); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(c * S * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        m = m.astype(np.float32) / 255; d = distance_transform_edt(m > .5).astype(np.float32) / S; k = np.minimum(d / puff, 1); h = gaussian_filter(puff * np.sqrt(np.maximum(1 - (1 - k) ** 2, 0)), S * .9)
        gy, gx = np.gradient(h * S); gx, gy = gx, gy; q = np.sqrt(gx * gx + gy * gy + 1); tone = 1 - np.clip((-gx * L[0] - gy * L[1] + L[2]) / q, 0, 1); tone = np.maximum(tone, flat)
        a = np.deg2rad(ang); u = XX * np.cos(a) + YY * np.sin(a) + warp * h
        if radiate: cx, cy, k2 = radiate; u = np.arctan2(YY - cy, XX - cx) * k2 + .02 * h
        u2 = XX * np.cos(a + 1.1) + YY * np.sin(a + 1.1) + warp * h; ink = s.shade(tone, u, u2, sp, dark)
        ink = np.maximum(ink, np.clip((lw * (1 + .9 * np.clip(tone - .45, 0, 1)) - d) * S + .5, 0, 1)); s.lay(m, ink); return m
    def line(s, pts, w=.35, w2=None, sm=True, white=False, under=False):
        c = smooth(pts, 60) if sm and len(pts) > 2 else np.array([np.linspace(a, b, 40) for a, b in zip(pts[0], pts[-1])]).T if len(pts) == 2 else np.asarray(pts, float)
        ws = np.linspace(w, w if w2 is None else w2, len(c)); buf = np.zeros((H, W), np.uint8)
        for i in range(len(c) - 1): cv2.line(buf, tuple(np.round(c[i] * S * 16).astype(int)), tuple(np.round(c[i + 1] * S * 16).astype(int)), 255, max(1, int(round(ws[i] * S))), cv2.LINE_AA, 4)
        b = buf.astype(np.float32) / 255
        if white: s.ink *= 1 - b; s.body = np.maximum(s.body, b)
        elif under: s.ink = np.maximum(s.ink, b * (1 - s.body))
        else: s.ink = np.maximum(s.ink, b)
    def hair(s, pts, w, white=False):  # a quick small stroke
        c = smooth(pts, 10); lo = np.maximum(((c.min(0) - 2) * S).astype(int), 0); hi = ((c.max(0) + 2) * S).astype(int); sl = np.s_[lo[1]:min(hi[1], H), lo[0]:min(hi[0], W)]
        if s.ink[sl].size == 0: return
        b = np.zeros(s.ink[sl].shape, np.uint8)
        for i in range(9): cv2.line(b, tuple(np.round((c[i] * S - lo) * 16).astype(int)), tuple(np.round((c[i + 1] * S - lo) * 16).astype(int)), 255, max(1, int(round(w * S * (1 - i * .09)))), cv2.LINE_AA, 4)
        b = b.astype(np.float32) / 255; s.ink[sl] = s.ink[sl] * (1 - b) if white else np.maximum(s.ink[sl], b); s.body[sl] = np.maximum(s.body[sl], b)
    def solid(s, pts, sm=True):
        c = smooth(pts, 80, True) if sm else np.asarray(pts, float); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(c * S * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); s.ink = np.maximum(s.ink, m / 255.); s.body = np.maximum(s.body, m / 255.)
    def spines(s, tube, side, every=10, length=5, lean=.5, start=.05, end=.95, w=1.5):
        xy, r, T, N = tube; n = len(xy)
        for i in range(int(n * start), int(n * end), every):
            b = xy[i] + N[i] * side * r[i] * .82; q = length * np.clip(r[i] / r.max(), .35, 1); tip = b + N[i] * side * q - T[i] * lean * q
            s.form([b - T[i] * w, (b - T[i] * w + tip) / 2 + N[i] * side * .3, tip, (b + T[i] * w + tip) / 2, b + T[i] * w], puff=1.5, ang=np.rad2deg(np.arctan2(*N[i])) , sp=1., lw=.32, sm=False)
    def water(s, y, x0, x1, rows=7, amp=1.1, seed=2):
        r = np.random.default_rng(seed); yy = y + amp * np.sin(XX * .42) + .5 * np.sin(XX * .9 + 1); below = np.clip((YY - yy) * S, 0, 1); s.ink *= 1 - below; s.body *= 1 - below
        for k in range(rows):
            yk = y + .2 + k * 2.0 + k * k * .12; inset = (k * 3.2) if k else 0; x = x0 + inset + r.uniform(0, 4)
            while x < x1 - inset:
                l = r.uniform(9, 22) * (1 - k * .05); xs = np.linspace(x, min(x + l, x1), 24); ys = yk + amp * np.sin(xs * .42 + k * .9) * (1 - k * .06) + .5 * np.sin(xs * .9 + 1 + k); s.line(np.c_[xs, ys], .5 - k * .035, .18, sm=False); x += l + r.uniform(1.5, 6)
    def ground(s, y, x0, x1, seed=3, tufts=5):
        r = np.random.default_rng(seed); old = Plate()
        for k in range(7):
            yk = y + k * 1.15; ins = abs(k - 1.5) * 4.5
            x = x0 + ins + r.uniform(0, 5)
            while x < x1 - ins: l = r.uniform(7, 20); old.line([[x, yk + r.uniform(-.2, .2)], [x + l / 2, yk + r.uniform(-.3, .3)], [min(x + l, x1), yk]], .38, .15); x += l + r.uniform(1, 5)
        for _ in range(tufts):
            x = r.uniform(x0, x1)
            for a in (-.6, -.2, .25, .6): old.line([[x, y + 2], [x + a * 2, y - 1.5], [x + a * 5, y - 3.5 - r.uniform(0, 2)]], .35, .12)
        s.ink = np.maximum(s.ink, old.ink * (1 - s.body))
    def out(s, size=(504, 372)):
        # a hand is never perfectly steady, and a worn plate drops a little ink
        mx = (XX + field(13, 11) * .42 + field(3.2, 12) * .1) * S; my = (YY + field(13, 13) * .42 + field(3.2, 14) * .1) * S
        ink = cv2.remap(s.ink, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR); body = cv2.remap(s.body, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR)
        ink *= np.clip(1.12 + field(1.1, 15) * .38, .35, 1); return cv2.resize(ink, size, interpolation=cv2.INTER_AREA), cv2.resize(gaussian_filter(body, S * .25), size, interpolation=cv2.INTER_AREA)
def place(p, at, ang, k=1., flip=1):  # local drawing coordinates -> plate
    p = np.asarray(p, float) * [flip, 1] * k; a = np.deg2rad(ang); return np.c_[p[:, 0] * np.cos(a) - p[:, 1] * np.sin(a), p[:, 0] * np.sin(a) + p[:, 1] * np.cos(a)] + at
