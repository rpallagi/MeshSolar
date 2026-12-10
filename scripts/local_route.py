"""Helyi huzalozo kezi modositasokhoz (2026-12-10): ket pont kozott utat keres a meglevo huzalozas kozott, 3 retegen (F, B, In2), viaval,
a tavolsagi szabalyok betartasaval (rez-rez 0.2, furat-furat 0.25, via nem kerulhet forrasztopad 0.15 mm-es kornyezetebe).
A megepitett .kicad_pcb-bol veszi a padokat, a routes.json-bol az utakat; az eredmenyt a routes.json-ba irja (save()).
Hasznalat (lasd rev_a_ina_mppt.py):
    import local_route as LR
    LR.load("../pcb"); LR.rm_trk(...); LR.route("NET", (x, y, layer), (x, y, layer)); LR.save()
Retegek: 0 = F.Cu, 1 = B.Cu, 2 = In2.Cu."""
import sys, os, json, math, heapq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_T = __import__(os.environ.get("PCB_DESIGN", "meshsolar_design"))
import numpy as np, shapely, pcbnew
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union
O = 100.0; W, H = _T.BOARD
CLR, H2H, MASK, EPS = 0.2, 0.25, 0.15, 0.03
F_, B_, I_ = 0, 1, 2
S = {}                                            # allapot: J (routes), OBJ (padok, tiltasok), SMD (forrasztott padok), dir

def _poly(pad, layer):
    o = pad.GetEffectivePolygon(layer, pcbnew.ERROR_INSIDE).Outline(0)
    return Polygon([(o.CPoint(i).x / 1e6 - O, o.CPoint(i).y / 1e6 - O) for i in range(o.PointCount())])

def load(D):
    b = pcbnew.LoadBoard(os.path.join(D, _T.NAME + ".kicad_pcb")); OBJ, SMD = [], []
    for f in b.GetFootprints():
        ref = f.GetReference()
        for p in f.Pads():
            net = p.GetNetname() or None; at = p.GetAttribute()
            if at in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
                ds = p.GetDrillSize(); c = Point(p.GetPosition().x / 1e6 - O, p.GetPosition().y / 1e6 - O); hole = c.buffer(max(ds.x, ds.y) / 2e6)
                cu = _poly(p, pcbnew.F_Cu) if at == pcbnew.PAD_ATTRIB_PTH else hole
                OBJ.append(({0, 1, 2}, net, cu.union(hole), "th", hole))
            else:
                top = p.IsOnLayer(pcbnew.F_Cu); pg = _poly(p, pcbnew.F_Cu if top else pcbnew.B_Cu)
                OBJ.append(({0} if top else {1}, net, pg, "smd", None))
                if p.GetNumber() and not ref.startswith("FID"): SMD.append((ref, p.GetNumber(), net, pg))
                if ref.startswith("FID"): OBJ.append(({0}, None, pg.buffer(0.5), "keep", None))
        for z in f.Zones():
            if z.GetIsRuleArea():
                bb = z.GetBoundingBox(); Ls = {L for L, lid in ((0, pcbnew.F_Cu), (1, pcbnew.B_Cu), (2, pcbnew.In2_Cu)) if z.IsOnLayer(lid)}
                OBJ.append((Ls, None, box(bb.GetLeft() / 1e6 - O, bb.GetTop() / 1e6 - O, bb.GetRight() / 1e6 - O, bb.GetBottom() / 1e6 - O), "keep", None))
    for (x0, y0, x1, y1) in getattr(_T, "SLOTS", []): OBJ.append(({0, 1, 2}, None, box(x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5), "keep", None))
    S.update(D=D, OBJ=OBJ, SMD=SMD, J=json.load(open(os.path.join(D, "routes.json"))),
             KEEP=[(box(x0, y0, x1, y1), set(Ls)) for (x0, y0, x1, y1, Ls) in getattr(_T, "ROUTE_KEEPOUTS", [])])

def save(): json.dump(S["J"], open(os.path.join(S["D"], "routes.json"), "w"), indent=1)
def near(p, q): return math.dist(p, q) < 0.011
def has_via(net, p): return any(v["net"] == net and near(v["p"], p) for v in S["J"]["vias"])
def has_trk(net, layer, a, b): return any(t["net"] == net and t["layer"] == layer and ((near(t["a"], a) and near(t["b"], b)) or (near(t["a"], b) and near(t["b"], a))) for t in S["J"]["tracks"])
def rm_via(net, p):
    J = S["J"]; n = len(J["vias"]); J["vias"] = [v for v in J["vias"] if not (v["net"] == net and near(v["p"], p))]
    assert len(J["vias"]) == n - 1, ("via?", net, p)
def rm_trk(net, layer, *pts):
    J = S["J"]
    for a, b in zip(pts, pts[1:]):
        n = len(J["tracks"])
        J["tracks"] = [t for t in J["tracks"] if not (t["net"] == net and t["layer"] == layer and ((near(t["a"], a) and near(t["b"], b)) or (near(t["a"], b) and near(t["b"], a))))]
        assert len(J["tracks"]) < n, ("track?", net, layer, a, b)
def trk(net, layer, w, *pts):
    for a, b in zip(pts, pts[1:]): S["J"]["tracks"].append(dict(net=net, a=list(a), b=list(b), w=w, layer=layer))
def via(net, p, d=None):
    v = dict(net=net, p=list(p))
    if d: v["d"], v["drill"] = d, 0.3
    S["J"]["vias"].append(v)
def rename(old, new, layer, *pts):
    """a megadott torottvonal szakaszait masik halozatra irja at"""
    for a, b in zip(pts, pts[1:]):
        hit = [t for t in S["J"]["tracks"] if t["net"] == old and t["layer"] == layer and ((near(t["a"], a) and near(t["b"], b)) or (near(t["a"], b) and near(t["b"], a)))]
        assert hit, ("track?", old, layer, a, b)
        for t in hit: t["net"] = new

def _objs(win):
    out = [o for o in S["OBJ"] if o[2].intersects(win)]
    for t in S["J"]["tracks"]:
        g = LineString([t["a"], t["b"]]).buffer(t["w"] / 2)
        if g.intersects(win): out.append(({t["layer"]}, t["net"], g, "trk", None))
    for v in S["J"]["vias"]:
        c = Point(v["p"])
        if c.buffer(1.0).intersects(win): out.append(({0, 1, 2}, v["net"], c.buffer(v.get("d", _T.VIA_D) / 2), "via", c.buffer(v.get("drill", _T.VIA_DRILL) / 2)))
    return out

def route(net, A, B, w=0.2, via_d=0.5, margin=3.0, g=0.05, layers=(0, 1, 2), via_cost=1.5, lcost=(1.0, 1.25, 1.15), verbose=True):
    """A = (x, y, reteg) -> B = (x, y, reteg). A talalt utat es viakat hozzaadja a huzalozashoz. Kivetelt dob, ha nincs ut."""
    plane = B is None                              # B = None: a legkozelebbi szabad via-helyig megy, es oda viat tesz (GND: a belso sikra kot)
    if plane: B = A
    (ax, ay, La), (bx, by, Lb) = A, B; R, r = via_d / 2, 0.15
    x0, x1 = max(0.0, min(ax, bx) - margin), min(W, max(ax, bx) + margin); y0, y1 = max(0.0, min(ay, by) - margin), min(H, max(ay, by) + margin)
    nx, ny = int(round((x1 - x0) / g)) + 1, int(round((y1 - y0) / g)) + 1
    xs = ax + g * (np.arange(nx) - int(round((ax - x0) / g))); ys = ay + g * (np.arange(ny) - int(round((ay - y0) / g))); X, Y = np.meshgrid(xs, ys)
    win = box(x0 - 1.5, y0 - 1.5, x1 + 1.5, y1 + 1.5); objs = _objs(win)
    def mask(geoms, dist):
        geoms = [q for q in geoms if not q.is_empty]
        if not geoms: return np.zeros(X.shape, bool)
        return shapely.contains_xy(unary_union([q.buffer(dist) for q in geoms]), X, Y)
    def inbox(m): return (X >= 0.5 + m) & (X <= W - 0.5 - m) & (Y >= 0.5 + m) & (Y <= H - 0.5 - m)
    inA = [k for k, (q, Ls) in enumerate(S["KEEP"]) if q.contains(Point(ax, ay)) or q.contains(Point(bx, by))]
    blocked = {}
    for L in layers:
        bl = mask([o[2] for o in objs if L in o[0] and (o[3] == "keep" or o[1] != net)], CLR + w / 2 + EPS) | ~inbox(w / 2)
        if net != "GND" and L in (1, 2): bl |= mask([q for k, (q, Ls) in enumerate(S["KEEP"]) if k not in inA and L in Ls], w / 2 + 0.01)
        if L == 0: bl |= mask([q for k, (q, Ls) in enumerate(S["KEEP"]) if k not in inA and Ls == {0}], w / 2 + 0.01)
        bl &= ~mask([o[2] for o in objs if L in o[0] and o[1] == net and o[3] in ("smd", "th")], 0.0)      # sajat pad belseje: eddig is rez
        blocked[L] = bl
    site = inbox(R)
    site &= ~mask([o[2] for o in objs if o[3] == "keep" or o[1] != net], CLR + R + EPS)
    site &= ~mask([o[4] for o in objs if o[4] is not None], r + H2H + 0.02)
    site &= ~mask([o[2].centroid for o in objs if o[3] == "via" and o[1] == net], _T.VIA_D + 0.05)
    site &= ~mask([s[3] for s in S["SMD"] if s[3].intersects(win)], r + MASK + 0.02)
    if net != "GND": site &= ~mask([q for k, (q, Ls) in enumerate(S["KEEP"]) if k not in inA and (Ls & {1, 2})], 0.0)
    site &= ~mask([q for k, (q, Ls) in enumerate(S["KEEP"]) if k not in inA and Ls == {0}], 0.0)
    for L in layers: site &= ~blocked[L] | True     # (a via helyen a csatlakozo ut ugyis szabad cellan megy)
    ia, ja = int(round((ay - ys[0]) / g)), int(round((ax - xs[0]) / g)); ib, jb = int(round((by - ys[0]) / g)), int(round((bx - xs[0]) / g))
    blocked[La][ia, ja] = False; blocked[Lb][ib, jb] = False
    if plane: site &= ~mask([o[2] for o in objs if o[1] == net and o[3] == "smd"], r + MASK + 0.02)
    dist = {L: np.full(X.shape, np.inf) for L in layers}; prev = {}; dist[La][ia, ja] = 0.0; hq = [(0.0, La, ia, ja)]
    MOV = ((1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142))
    found = False
    while hq:
        d0, L, i, j = heapq.heappop(hq)
        if d0 > dist[L][i, j]: continue
        if plane:
            if site[i, j]: found = True; ib, jb = i, j; bx, by = float(xs[j]), float(ys[i]); break
        elif (L, i, j) == (Lb, ib, jb): found = True; break
        bl = blocked[L]; dl = dist[L]; lc = lcost[L] * g
        for di, dj, c in MOV:
            i2, j2 = i + di, j + dj
            if 0 <= i2 < ny and 0 <= j2 < nx and not bl[i2, j2]:
                nd = d0 + c * lc
                if nd < dl[i2, j2] - 1e-9: dl[i2, j2] = nd; prev[(L, i2, j2)] = (L, i, j); heapq.heappush(hq, (nd, L, i2, j2))
        if site[i, j] and not plane:
            for L2 in layers:
                if L2 != L and not blocked[L2][i, j]:
                    nd = d0 + via_cost
                    if nd < dist[L2][i, j] - 1e-9: dist[L2][i, j] = nd; prev[(L2, i, j)] = (L, i, j); heapq.heappush(hq, (nd, L2, i, j))
    if not found: raise RuntimeError(f"nincs ut: {net} {A} -> {B}")
    cells = [(Lb, ib, jb)]
    while cells[-1] != (La, ia, ja): cells.append(prev[cells[-1]])
    cells.reverse(); runs = []; vias = []
    for L, i, j in cells:
        p = (round(float(xs[j]), 3), round(float(ys[i]), 3))
        if runs and runs[-1][0] == L: runs[-1][1].append(p)
        else:
            if runs and p not in vias: vias.append(p)
            runs.append((L, [p]))
    nseg = 0
    for k_, (L, pts) in enumerate(runs):
        if k_ == len(runs) - 1 and pts[-1] != (round(bx, 3), round(by, 3)): pts.append((round(bx, 3), round(by, 3)))
        simp = [pts[0]]
        for k in range(1, len(pts) - 1):
            (xa, ya), (xb, yb), (xc, yc) = simp[-1], pts[k], pts[k + 1]
            if abs((xb - xa) * (yc - yb) - (yb - ya) * (xc - xb)) > 1e-6: simp.append(pts[k])
        if len(pts) > 1: simp.append(pts[-1])
        if len(simp) > 1: trk(net, L, w, *simp); nseg += len(simp) - 1
    if plane: vias.append((round(bx, 3), round(by, 3)))
    for p in vias: via(net, p, via_d)
    if verbose: print(f"  {net}: {A} -> {B}: {nseg} szakasz, {len(vias)} via {vias}, retegek {[L for L, _ in runs]}")
    return runs, vias
