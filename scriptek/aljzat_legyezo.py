"""WisBlock aljzat (0.4 mm osztas) jel-kivezetese "legyezovel" (MeshSolarAllinOne, 2026-12-02).
A 0.4 mm-es labak koze nem fer via (0.6 mm), es a lab elott elhalado ut sem fer el egy via mellett.
Ezert minden jel a padtol vizszintesen indul, 45 fokban szetterul 0.8 mm-es osztasra, es egy via-oszlopban er veget.
A fordulasi pontokat (xt) egy egyszeru kereso valasztja ugy, hogy minden hezag (ut-ut 0.2, pad 0.15) teljesuljon.
Futtatva (python3 aljzat_legyezo.py) kiirja a legkisebb hezagokat ellenorzeskeppen."""
import math

W = 0.2            # jel-ut szelesseg
VIA = 0.6          # via atmero
CLR = 0.2          # ut-ut / ut-via hezag
CLR_PAD = 0.15     # a sur u aljzat-padok melletti hezag (LOCAL_CLR)
PAD_L, PAD_W = 0.65, 0.23


def pins_y(yc, n):
    """aljzat 270 fokban: n-edik lab Y-ja (paratlan jobb oldalt, paros bal oldalt)"""
    return yc - 3.8 + 0.4 * ((n - 1) // 2)


def pad_rect(xc, yc, n):
    x = xc + (1.275 if n % 2 else -1.275); y = pins_y(yc, n)
    return (x - PAD_L / 2, y - PAD_W / 2, x + PAD_L / 2, y + PAD_W / 2)


def assign_vias(ys, first=None, pitch=0.8):
    """a via Y-ok: novekvo, legalabb pitch tavolsag, a lab Y-hoz minel kozelebb (max elteres minimalis)"""
    best = None
    for k in range(0, 121):
        sh = -2.4 + 0.05 * k
        v, out = None, []
        for y in ys:
            t = y + sh if v is None else max(y + sh, v + pitch)
            if first is not None and v is None: t = max(t, first)
            out.append(round(t, 3)); v = t
        m = max(abs(a - b) for a, b in zip(out, ys))
        if best is None or m < best[0] - 1e-9: best = (m, out)
    return best[1]


def seg_dist(a, b, c, d):
    def pd(p, a, b):
        ax, ay = a; bx, by = b; px, py = p
        dx, dy = bx - ax, by - ay; l2 = dx * dx + dy * dy
        t = 0 if l2 == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / l2))
        return math.hypot(px - ax - t * dx, py - ay - t * dy)
    def inter(a, b, c, d):
        def cr(o, p, q): return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
        d1, d2, d3, d4 = cr(c, d, a), cr(c, d, b), cr(a, b, c), cr(a, b, d)
        return (d1 * d2 < 0) and (d3 * d4 < 0)
    if inter(a, b, c, d): return 0.0
    return min(pd(a, c, d), pd(b, c, d), pd(c, a, b), pd(d, a, b))


def rect_seg_dist(r, a, b):
    x0, y0, x1, y1 = r
    if x0 <= a[0] <= x1 and y0 <= a[1] <= y1: return 0.0
    edges = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    return min(seg_dist(a, b, e0, e1) for e0, e1 in edges)


def fan(side, xc, yc, items, xv, extra=()):
    """side +1 (jobb, paratlan labak) / -1 (bal, paros labak); items: [(halozat, labszam)];
    xv: a via-oszlop X-e; extra: [(halozat, (a, b, w))] mar meglevo utak, amelyeket kerulni kell.
    Visszaad: (utak [(net, a, b, w)], viak [(net, (x, y))])"""
    pc = xc + side * 1.275; pe = xc + side * (1.275 + PAD_L / 2)
    ys = [pins_y(yc, n) for _, n in items]
    vs = assign_vias(ys)
    nets = [net for net, _ in items]
    pads = [(n, pad_rect(xc, yc, n)) for n in range(1, 41) if (n % 2 == 1) == (side > 0)]
    padnet = {n: net for net, n in items}
    xt = [pe + side * 0.25 for _ in items]

    def paths(i):
        y, v, x = ys[i], vs[i], xt[i]
        p = [(pc, y), (x, y), (x + side * abs(v - y), v), (xv, v)]
        return [(p[j], p[j + 1]) for j in range(3) if p[j] != p[j + 1]]

    def viol(i, j):
        """i es j kozti legkisebb hezag (negativ = utkozes)"""
        g = 9.0
        for a, b in paths(i):
            for c, d in paths(j): g = min(g, seg_dist(a, b, c, d) - W)
            g = min(g, seg_dist(a, b, (xv, vs[j]), (xv, vs[j])) - W / 2 - VIA / 2)
        for c, d in paths(j): g = min(g, seg_dist((xv, vs[i]), (xv, vs[i]), c, d) - W / 2 - VIA / 2)
        g = min(g, abs(vs[i] - vs[j]) - VIA) if i != j else g
        return g

    def pad_viol(i):
        g = 9.0
        for n, r in pads:
            if padnet.get(n) == nets[i]: continue
            for a, b in paths(i): g = min(g, rect_seg_dist(r, a, b) - W / 2 - CLR_PAD + CLR)
        for net, (a, b, w) in extra:
            if net == nets[i]: continue
            for c, d in paths(i): g = min(g, seg_dist(a, b, c, d) - w / 2 - W / 2)
            g = min(g, seg_dist(a, b, (xv, vs[i]), (xv, vs[i])) - w / 2 - VIA / 2)
        return g

    for _ in range(400):
        worst = None
        for i in range(len(items)):
            gi = pad_viol(i)
            if gi < CLR - 1e-6: worst = (gi, i, None); break
            for j in range(i + 1, len(items)):
                g = viol(i, j)
                if g < CLR - 1e-6: worst = (g, i, j); break
            if worst: break
        if not worst: break
        _, i, j = worst
        if j is None: xt[i] += side * 0.05; continue
        # aki kevesebbet mozdul fuggolegesen, az fordul kesobb (kijjebb)
        k = i if abs(vs[i] - ys[i]) <= abs(vs[j] - ys[j]) else j
        if abs(xt[k] + side * abs(vs[k] - ys[k]) - xv) < 0.35 or (xv - xt[k]) * side < 0.4:
            k = j if k == i else i
        xt[k] += side * 0.05
    else:
        raise SystemExit(f"legyezo: nem talalt megoldast ({nets})")
    tracks = [(nets[i], tuple(round(c, 3) for c in a), tuple(round(c, 3) for c in b), W) for i in range(len(items)) for a, b in paths(i)]
    vias = [(nets[i], (round(xv, 3), round(vs[i], 3))) for i in range(len(items))]
    gmin = min([pad_viol(i) for i in range(len(items))] + [viol(i, j) for i in range(len(items)) for j in range(i + 1, len(items))])
    return tracks, vias, round(gmin, 3)


if __name__ == "__main__":
    for args in [(+1, 28.5, 78.0, [("USBDP", 7), ("V5", 9), ("RESET", 13), ("SDA", 19), ("AIN0", 21), ("SPI_CS", 25), ("SPI_MISO", 27), ("IO1", 29), ("IO3", 31), ("IO5", 37)], 32.6),
                 (-1, 28.5, 78.0, [("USBDM", 8), ("LED1", 14), ("SCL", 20), ("SPI_CLK", 26), ("SPI_MOSI", 28), ("IO2", 30), ("IO4", 32), ("IO6", 38)], 24.4),
                 (+1, 28.5, 95.0, [("SPI_CS", 25), ("SPI_MISO", 27), ("IO1", 29), ("IO3", 31), ("IO5", 37)], 32.4),
                 (-1, 28.5, 95.0, [("SPI_CLK", 26), ("SPI_MOSI", 28), ("IO2", 30), ("IO4", 32), ("IO6", 38)], 24.6)]:
        t, v, g = fan(*args)
        print(args[0], args[2], "viak:", [p[1][1] for p in v], "legkisebb hezag", g)
