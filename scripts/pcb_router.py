"""Egyszeru racs-alapu utkereso (A*, 8 irany, 2 reteg + via) a hidegvedelem panelhez.
Bemenet: pads.json (pcb_build.py). Kimenet: routes.json (tracks + vias). Futtatas: gmshenv python pcb_router.py <mappa>"""
import json, sys, os, math, heapq, itertools
import numpy as np
from scipy.ndimage import distance_transform_edt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
TERV = os.environ.get("PCB_DESIGN", "meshsolar_design")                 # melyik panel: nyak_terv (hovedelem) vagy mppt_terv
_T = __import__(TERV); NETS, WIDTH, DEFAULT_W, CLR, VIA_D = _T.NETS, _T.WIDTH, _T.DEFAULT_W, _T.CLR, _T.VIA_D
NAME = getattr(_T, "NAME", "hidegvedelem")
D = sys.argv[1]
J = json.load(open(os.path.join(D, "pads.json")))
G = getattr(_T, "GRID", 0.1)                      # racs (mm); finom labu IC-hez 0.05
MED_W = getattr(_T, "MED_W", 0.5)                 # SOT-23 meretu padokhoz meno teljesitmenyag
THIN_PADS = getattr(_T, "THIN_PADS", set())
NECK_PADS = getattr(_T, "NECK_PADS", set()); NECK_R = getattr(_T, "NECK_R", 0.9)
LOCAL_CLR = getattr(_T, "LOCAL_CLR", {})
W, H = J["board"]; NX, NY = int(round(W / G)) + 1, int(round(H / G)) + 1
EDGE = 0.5
NID = {n: i + 1 for i, n in enumerate(NETS)}; NID_HOLE = 999
NL = getattr(_T, "ROUTE_LAYERS", 2)              # utvonal-retegek: 0 = F.Cu, 1 = B.Cu, 2 = In2.Cu (4 retegu panelen az In1 tiszta GND sik)
LAYERS = tuple(range(NL))
LCOST = getattr(_T, "LAYER_COST", {1: 4.0, 2: 1.6})
OUTER_ONLY_POWER = getattr(_T, "OUTER_ONLY_POWER", True)   # teljesitmenyag csak kulso (1 oz) retegen
PVIA = getattr(_T, "POWER_VIA", None)               # (atmero, furat): teljesitmenyag is valthat reteget egy nagyobb viaval (pl. 0.9 / 0.5 mm ~ 2-3 A); None = nem valthat
cu = np.zeros((NL, NY, NX), np.int16)               # rez a racson: halozat-azonosito
XS, YS = np.arange(NX) * G, np.arange(NY) * G
def rect_cells(x0, y0, x1, y1):
    ix0, ix1 = int(math.ceil(x0 / G - 1e-6)), int(math.floor(x1 / G + 1e-6)); iy0, iy1 = int(math.ceil(y0 / G - 1e-6)), int(math.floor(y1 / G + 1e-6))
    return max(iy0, 0), min(iy1, NY - 1), max(ix0, 0), min(ix1, NX - 1)
KO = np.zeros((NL, NY, NX), bool)                   # tiltott teruletek (nem rez: nem kell kore hezag, csak az ut ne logjon bele)
for k in J.get("keepouts", []):
    iy0, iy1, ix0, ix1 = rect_cells(k["x0"], k["y0"], k["x1"], k["y1"])
    for L in (LAYERS if k.get("ref") == "SLOT" else k["layers"]): KO[L, iy0:iy1 + 1, ix0:ix1 + 1] = True
KO_DIST = [distance_transform_edt(~KO[L]) * G if KO[L].any() else None for L in LAYERS]
KO2 = np.zeros((NL, NY, NX), bool)                  # tervben megadott ut-tiltas (pl. tekercs / kapcsolo csomopont alatt): csak jel-utakra es -viakra, a GND viakra nem
for (x0, y0, x1, y1, Ls) in getattr(_T, "ROUTE_KEEPOUTS", []):
    iy0, iy1, ix0, ix1 = rect_cells(x0, y0, x1, y1)
    for L in Ls:
        if L < NL: KO2[L, iy0:iy1 + 1, ix0:ix1 + 1] = True
def PL(p): return LAYERS if p["th"] else ((1,) if p.get("bot") else (0,))     # a pad retegei (also oldali SMD: csak 1)
pads_by = {}
for p in J["pads"]:
    nid = NID_HOLE if p["npth"] or p["net"] is None else NID[p["net"]]
    if p["npth"]:   # furat + kotelezo tavolsag
        p = dict(p, x0=p["x0"] - 0.2, y0=p["y0"] - 0.2, x1=p["x1"] + 0.2, y1=p["y1"] + 0.2)
    iy0, iy1, ix0, ix1 = rect_cells(p["x0"], p["y0"], p["x1"], p["y1"])
    for L in PL(p): cu[L, iy0:iy1 + 1, ix0:ix1 + 1] = nid
    pads_by[(p["ref"], p["num"])] = p
# 2026-12-10: via ne keruljon forrasztott SMD padra (a nyitott furat elszivja a forraszt): a furat szele legalabb NOVIA_M mm-re minden felso SMD padtol
NOVIA_M = getattr(_T, "NOVIA_MARGIN", 0.25); NOVIA_SKIP = set(getattr(_T, "NOVIA_SKIP", []))
_pm = np.zeros((NY, NX), bool)
for p in J["pads"]:
    if p["th"] or p.get("bot") or not p["num"] or p["ref"].startswith(("FID", "TP")) or (p["ref"], p["num"]) in NOVIA_SKIP: continue
    iy0, iy1, ix0, ix1 = rect_cells(p["x0"], p["y0"], p["x1"], p["y1"]); _pm[iy0:iy1 + 1, ix0:ix1 + 1] = True
_pd = distance_transform_edt(~_pm) * G
def novia(drill): return _pd < drill / 2 + NOVIA_M + 0.5 * G
NOVIA = novia(getattr(_T, "VIA_DRILL", 0.3)); NOVIA_P = novia(PVIA[1]) if PVIA else NOVIA
def paint_seg(L, a, b, hw, nid):
    (x0, y0), (x1, y1) = a, b
    iy0, iy1, ix0, ix1 = rect_cells(min(x0, x1) - hw, min(y0, y1) - hw, max(x0, x1) + hw, max(y0, y1) + hw)
    X, Y = np.meshgrid(XS[ix0:ix1 + 1], YS[iy0:iy1 + 1])
    dx, dy = x1 - x0, y1 - y0; l2 = dx * dx + dy * dy
    t = np.clip(((X - x0) * dx + (Y - y0) * dy) / l2, 0, 1) if l2 > 0 else 0
    d = np.hypot(X - (x0 + t * dx), Y - (y0 + t * dy))
    sub = cu[L, iy0:iy1 + 1, ix0:ix1 + 1]; sub[d <= hw] = nid
def paint_disc(L, c, r, nid): paint_seg(L, c, c, r, nid)
edge_ok = np.zeros((NY, NX), bool)
def legal_map(nid, hw, clr=None):
    """hol lehet a nid halozat hw felszelessegu utjanak kozepe (retegenkent)"""
    clr = CLR if clr is None else clr
    m = []
    for L in LAYERS:
        other = (cu[L] != 0) & (cu[L] != nid)
        dist = distance_transform_edt(~other) * G
        ok = dist > hw + clr + 1.0 * G         # racs-hiba tartalek
        if KO_DIST[L] is not None: ok &= KO_DIST[L] > hw + 0.5 * G
        X, Y = np.meshgrid(XS, YS)
        ok &= (X >= EDGE + hw) & (X <= W - EDGE - hw) & (Y >= EDGE + hw) & (Y <= H - EDGE - hw)
        m.append(ok)
    return np.array(m)
MOVES = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
def astar(starts, goals, legal, vlegal, bottom_cost=4.0, via_cost=25.0):
    gset = set(goals); gx = np.array([g[2] for g in goals]); gy = np.array([g[1] for g in goals])
    def hfun(L, y, x): return float(np.min(np.hypot(gx - x, gy - y)))
    openh = []; best = {}; prev = {}; cnt = itertools.count()
    for s in starts:
        best[s] = 0.0; heapq.heappush(openh, (hfun(*s), next(cnt), s))
    while openh:
        f, _, s = heapq.heappop(openh)
        if s in gset:
            path = [s]
            while path[-1] in prev: path.append(prev[path[-1]])
            return path[::-1]
        L, y, x = s; g0 = best[s]
        lastd = None
        if s in prev:
            pL, py, px = prev[s]; lastd = (x - px, y - py) if pL == L else None
        for dx, dy, c in MOVES:
            nx, ny = x + dx, y + dy
            if not (0 <= nx < NX and 0 <= ny < NY) or not legal[L, ny, nx]: continue
            if dx and dy and not (legal[L, y, nx] and legal[L, ny, x]): continue
            cc = c * LCOST.get(L, 1.0) + (0.3 if lastd is not None and lastd != (dx, dy) else 0.0)
            n = (L, ny, nx); ng = g0 + cc
            if ng < best.get(n, 1e18): best[n] = ng; prev[n] = s; heapq.heappush(openh, (ng + hfun(*n), next(cnt), n))
        if vlegal[y, x]:
            for L2 in LAYERS:
                if L2 == L: continue
                n = (L2, y, x); ng = g0 + via_cost
                if legal[L2, y, x] and ng < best.get(n, 1e18): best[n] = ng; prev[n] = s; heapq.heappush(openh, (ng + hfun(*n), next(cnt), n))
    return None
def pad_cells(p, layers):
    iy0, iy1, ix0, ix1 = rect_cells(p["x0"] + 0.05, p["y0"] + 0.05, p["x1"] - 0.05, p["y1"] - 0.05)
    cells = [(L, y, x) for L in layers for y in range(iy0, iy1 + 1) for x in range(ix0, ix1 + 1)]
    if p["th"] or p.get("round"):   # furatos / kerek pad -> csak a beirt korben
        r = min(p["x1"] - p["x0"], p["y1"] - p["y0"]) / 2 - 0.1
        cells = [c for c in cells if math.hypot(c[2] * G - p["cx"], c[1] * G - p["cy"]) <= r]
    return cells
tracks, vias = [], []
def emit(path, net, w):
    pv = PVIA if (PVIA and w >= MED_W) else None         # vastag es kozepes (SOT-23 lab) ag retegvaltasa: nagy via
    vd = pv[0] if pv else VIA_D
    pts = [(L, x * G, y * G) for L, y, x in path]
    i = 0
    while i < len(pts) - 1:
        if pts[i + 1][0] != pts[i][0]:                       # retegvaltas = via
            vias.append(dict(p=(round(pts[i][1], 3), round(pts[i][2], 3)), net=net, **(dict(d=pv[0], drill=pv[1]) if pv else {})))
            for L in LAYERS: paint_disc(L, pts[i][1:], vd / 2, NID[net])
            i += 1; continue
        j = i + 1
        d0 = (round((pts[j][1] - pts[i][1]) / G), round((pts[j][2] - pts[i][2]) / G))
        while j + 1 < len(pts) and pts[j + 1][0] == pts[i][0] and (round((pts[j + 1][1] - pts[j][1]) / G), round((pts[j + 1][2] - pts[j][2]) / G)) == d0: j += 1
        a, b = pts[i][1:], pts[j][1:]
        tracks.append(dict(a=(round(a[0], 3), round(a[1], 3)), b=(round(b[0], 3), round(b[1], 3)), w=w, layer=pts[i][0], net=net))
        paint_seg(pts[i][0], a, b, w / 2, NID[net]); i = j
def route_net(net):
    """a vastag (teljesitmeny) agak csak a vastag fahoz kapcsolodhatnak; a finom IC-labakhoz vekony ag megy (azok nem adnak tovabb aramot);
    NECK_PADS: apro labu teljesitmeny-IC (pl. SOT-563): vastag ut, csak a lab koruli NECK_R sugaron belul vekony"""
    w = WIDTH.get(net, DEFAULT_W); nid = NID[net]
    pins = [pads_by[k] for k in NETS[net]]
    def thin(p): return min(p["x1"] - p["x0"], p["y1"] - p["y0"]) < 0.5 or (p["ref"], p["num"]) in THIN_PADS
    def neck(p): return (p["ref"], p["num"]) in NECK_PADS and w > DEFAULT_W
    tree = pad_cells(pins[0], PL(pins[0])); wide = list(tree)
    rest = pins[1:]
    comps = pre_components(nid) if net in PRE_NETS else []    # atvett / kezzel megadott rezdarabok: csak ha mar a fahoz er, akkor resze
    def absorb(cells):
        nonlocal tree, wide
        cs = set(cells); hit = [c for c in comps if c[1] & cs]
        for c in hit:
            comps.remove(c); tree = tree + c[0]; wide = wide + c[0]
            absorb(c[0])                                     # lancolt darabok
    absorb(near_cells(tree))
    while rest:
        changed = True
        while changed:                                      # ami mar (atvett rezen at) a fahoz er, azt elobb bekebelezi
            changed = False
            for q in list(rest):
                g = near_cells(pad_cells(q, PL(q)))
                if g & set(tree): absorb(g); rest.remove(q); changed = True
        if not rest: break
        cx = np.mean([t[2] for t in tree]); cy = np.mean([t[1] for t in tree])
        rest.sort(key=lambda p: (thin(p) and not neck(p) and w > DEFAULT_W, math.hypot(p["cx"] / G - cx, p["cy"] / G - cy)))
        p = rest.pop(0)
        md = min(p["x1"] - p["x0"], p["y1"] - p["y0"])
        nk = neck(p)
        wc = w if nk else (min(w, DEFAULT_W) if thin(p) else (min(w, MED_W) if md < 0.7 else w))    # SOT-23 labak (0.6 mm): kozepes ag
        power = wc > DEFAULT_W
        legal = legal_map(nid, wc / 2); vl = legal_map(nid, VIA_D / 2)
        near = None
        if nk:                                              # a lab kozeleben a vekony ut is megengedett
            X, Y = np.meshgrid(XS, YS)
            near = (X >= p["x0"] - NECK_R) & (X <= p["x1"] + NECK_R) & (Y >= p["y0"] - NECK_R) & (Y <= p["y1"] + NECK_R)
            legal = legal | (legal_map(nid, DEFAULT_W / 2) & near[None])
        for q in [p] + [q for q in pins if q is not p and q["ref"] in LOCAL_CLR]:   # suru labu alkatresz (SOT-563, USB-C): a lab mellett kisebb hezag (a DRC-ben is ez van)
            if q["ref"] not in LOCAL_CLR: continue
            X, Y = np.meshgrid(XS, YS); r = 0.6
            nr = (X >= q["x0"] - r) & (X <= q["x1"] + r) & (Y >= q["y0"] - r) & (Y <= q["y1"] + r)
            lm2 = legal_map(nid, wc / 2, LOCAL_CLR[q["ref"]] - 1.0 * G + 0.02) & nr[None]; lm2[1:] = False      # csak a felso (pad) retegen, a sajat szelesseggel
            legal = legal | lm2
            if q is p: near = nr if near is None else (near | nr)
        vlegal = (legal_map(nid, PVIA[0] / 2).all(axis=0) if (power and PVIA and wc >= MED_W) else np.zeros_like(vl[0])) if power else vl.all(axis=0)
        if power and OUTER_ONLY_POWER and NL > 2: legal[2:] = False     # teljesitmenyag nem valt reteget (egy via ~1 A)
        own = (cu == nid)                                   # a sajat (rogzitett) rez a tiltott teruleten is jarhato (pl. aljzat-legyezo)
        legal &= ~(KO2 & ~own); vlegal = vlegal & ~KO2.any(axis=0)
        vlegal = vlegal & ~(NOVIA_P if (power and PVIA and wc >= MED_W) else NOVIA)
        for v in FIXED_VIAS:                                # a tiltott teruleten csak a meglevo sajat via valthat reteget
            if v[0] == net: vlegal[int(round(v[1][1] / G)), int(round(v[1][0] / G))] = True
        goals = pad_cells(p, PL(p))
        if p["ref"] in FAN_REFS:                            # legyezovel kivezetett aljzat-lab: a cel a legyezo viaja (a lab mar be van kotve)
            fv = [v[1] for v in FIXED_VIAS if v[0] == net and math.hypot(v[1][0] - p["cx"], v[1][1] - p["cy"]) < 5.0]
            if fv: goals = [(L, int(round(y / G)), int(round(x / G))) for (x, y) in fv for L in LAYERS]
        if set(near_cells(goals)) & set(tree): absorb(near_cells(goals)); continue    # mar a fahoz er: nem kell csonk
        start = wide if wc > DEFAULT_W else tree
        if wc > DEFAULT_W:                                  # vastag ag ne induljon apro (pl. SOT-563) lab mellol: a padhoz atvett vekony darab is a faban van
            tr = [(q["x0"] - 0.6, q["y0"] - 0.6, q["x1"] + 0.6, q["y1"] + 0.6) for q in pins if q is not p and thin(q)]
            start = [c for c in start if not any(x0 <= c[2] * G <= x1 and y0 <= c[1] * G <= y1 for x0, y0, x1, y1 in tr)] or start
        for c in start + goals: legal[c] = True
        path = astar([c for c in start if legal[c]], goals, legal, vlegal, via_cost=80.0 if power else 25.0)
        if path is None: print("   nem eri el:", net, p["ref"], p["num"]); return False
        if nk:                                              # a lab melletti resz vekonyan, a tobbi vastagon
            k = next(i for i, c in enumerate(path) if near[c[1], c[2]])
            if k > 0: emit(path[:k + 1], net, wc)
            emit(path[k:], net, DEFAULT_W)
            wide = wide + path[:k + 1]; tree = tree + path + goals
            absorb(near_cells(path + goals))
            continue
        emit(path, net, wc)
        tree = tree + path + goals
        absorb(near_cells(path + goals))
        if wc >= w or (wc > DEFAULT_W and md < 0.7): wide = wide + path + goals
    return True
def near_cells(cells, r=2):
    """a cellak es r cellanyi kornyezetuk (ugyanazon a retegen); a pad_cells 0.05 mm-rel kisebb a festett padnal, ezert r = 2"""
    out = set()
    for L, y, x in cells:
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1): out.add((L, y + dy, x + dx))
    return out
from scipy.ndimage import label as nd_label
def pre_components(nid):
    """az adott halozat atvett / kezzel megadott rezenek osszefuggo darabjai (retegenkent, a viak osszekotik): [(cellalista, szomszed-halmaz)]"""
    lab = []; parts = []
    for L in LAYERS:
        m = (cu[L] == nid) & PRE_CELLS[L]; lb, n = nd_label(m, structure=np.ones((3, 3)))
        lab.append(lb)
        for i in range(1, n + 1):
            ys, xs = np.nonzero(lb == i); parts.append([(L, int(y), int(x)) for y, x in zip(ys, xs)])
    idx = {}; k = 0
    for L in LAYERS:
        for i in range(1, lab[L].max() + 1): idx[(L, i)] = k; k += 1
    par = list(range(len(parts)))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for v in vias:                                          # a mar lerakott viak (atvett) osszekotik a ket reteg darabjait
        iy, ix = int(round(v["p"][1] / G)), int(round(v["p"][0] / G))
        hit = [idx[(L, lab[L][iy, ix])] for L in LAYERS if lab[L][iy, ix]]
        for h in hit[1:]: par[f(h)] = f(hit[0])
    grp = {}
    for i, c in enumerate(parts): grp.setdefault(f(i), []).extend(c)
    return [(c, set(c)) for c in grp.values()]
def gnd_vias():
    """minden GND SMD padhoz egy via a kozeleben a hatso GND reteghez"""
    nid = NID["GND"]; ok = True; done_gnd = []
    for (ref, num) in NETS["GND"]:
        p = pads_by[(ref, num)]
        if p["th"] or p.get("bot") or (ref, num) in NO_GND_VIA: continue     # also oldali pad: a hatso kitoltes eri el
        if any(abs(p["cx"] - q["cx"]) < 0.05 and abs(p["cy"] - q["cy"]) < 0.05 for q in done_gnd): continue
        done_gnd.append(p)
        vl = legal_map(nid, VIA_D / 2); legal = legal_map(nid, DEFAULT_W / 2)
        best = None
        for r, strict in [(r, True) for r in np.arange(0.6, 3.6, 0.1)] + [(r, False) for r in np.arange(0.0, 2.6, 0.1)]:   # ha a pad mellett sehol nem fer el: a padba (kiirva)
            for a in np.linspace(0, 2 * math.pi, 48, endpoint=False):
                x, y = p["cx"] + r * math.cos(a), p["cy"] + r * math.sin(a)
                ix, iy = int(round(x / G)), int(round(y / G))
                if not (0 <= ix < NX and 0 <= iy < NY) or not vl[:, iy, ix].all() or (strict and NOVIA[iy, ix]): continue
                # egyenes ut a pad kozeperol
                n = max(2, int(r / G * 1.5)); good = True
                for t in np.linspace(0, 1, n):
                    jx, jy = int(round((p["cx"] + t * (x - p["cx"])) / G)), int(round((p["cy"] + t * (y - p["cy"])) / G))
                    if not (legal[0, jy, jx] or cu[0, jy, jx] == nid): good = False; break
                if good:
                    best = (ix * G, iy * G)
                    if not strict: print("  GND via PADBAN marad:", ref, num)
                    break
            if best: break
        if best is None: print("  nincs GND via:", ref, num); ok = False; continue
        tracks.append(dict(a=(round(p["cx"], 3), round(p["cy"], 3)), b=(round(best[0], 3), round(best[1], 3)), w=0.3, layer=0, net="GND"))
        paint_seg(0, (p["cx"], p["cy"]), best, 0.15, nid)
        vias.append(dict(p=(round(best[0], 3), round(best[1], 3)), net="GND"))
        for L in LAYERS: paint_disc(L, best, VIA_D / 2, nid)
    return ok
NO_GND_VIA = set(getattr(_T, "NO_GND_VIA", []))
FIXED = getattr(_T, "FIXED_TRACKS", [])                  # kezzel megadott rovid utak: (net, (x0, y0), (x1, y1), w)
FIXED_VIAS = getattr(_T, "FIXED_VIAS", [])
FAN_REFS = set(getattr(_T, "FAN_REFS", ()))              # kezzel megadott viak: (net, (x, y)) – pl. surun egymas melle eso IC-labak kivezetese
def fixed_tracks():
    for f in FIXED:                                     # (net, a, b, w[, reteg]) – reteg: 0 F.Cu, 1 B.Cu, 2 In2.Cu
        net, a, b, w = f[:4]; L = f[4] if len(f) > 4 else 0
        tracks.append(dict(a=a, b=b, w=w, layer=L, net=net)); paint_seg(L, a, b, w / 2, NID[net])
    for v in FIXED_VIAS:                                # (net, (x, y)[, (atmero, furat)])
        net, p = v[:2]; dd = v[2] if len(v) > 2 else None
        vias.append(dict(p=p, net=net, **(dict(d=dd[0], drill=dd[1]) if dd else {})))
        for L in LAYERS: paint_disc(L, p, (dd[0] if dd else VIA_D) / 2, NID[net])
PRE = getattr(_T, "PREROUTE", None)                     # (routes.json, (dx, dy), [halozatok]): bevalt nyomvonalak atvetele egy korabbi panelrol
PRE_NETS = (set(PRE[2]) if PRE else set()) | {f[0] for f in FIXED} | {v[0] for v in FIXED_VIAS}     # a kezzel megadott utak is a fa reszei
def preroute():
    if not PRE: return
    r = json.load(open(os.path.join(HERE, PRE[0]))); dx, dy = PRE[1]; n_ok = n_skip = 0
    for net in PRE[2]:
        nid = NID[net]; lm = {}
        for t in r["tracks"]:
            if t["net"] != net: continue
            a = (t["a"][0] + dx, t["a"][1] + dy); b = (t["b"][0] + dx, t["b"][1] + dy)
            key = round(t["w"] / 2, 3)
            if key not in lm: lm[key] = legal_map(nid, t["w"] / 2 - 1.0 * G - 0.01)
            L = t["layer"]; ok = True
            for k in range(21):
                x = a[0] + (b[0] - a[0]) * k / 20; y = a[1] + (b[1] - a[1]) * k / 20
                if not lm[key][L, int(round(y / G)), int(round(x / G))]: ok = False; break
            if not ok:
                n_skip += 1
                if os.environ.get("NYAK_DEBUG"): print("   kihagyva:", net, a, b, t["w"], L)
                continue
            tracks.append(dict(a=a, b=b, w=t["w"], layer=L, net=net)); paint_seg(L, a, b, t["w"] / 2, nid); n_ok += 1
        vm = legal_map(nid, VIA_D / 2 - 1.0 * G - 0.01)
        for v in r["vias"]:
            if v["net"] != net: continue
            p = (v["p"][0] + dx, v["p"][1] + dy); iy, ix = int(round(p[1] / G)), int(round(p[0] / G))
            if not vm[:, iy, ix].all() or NOVIA[iy, ix]: n_skip += 1; continue
            vias.append(dict(p=p, net=net))
            for L in LAYERS: paint_disc(L, p, VIA_D / 2, nid)
    print(f"atvett szakaszok: {n_ok}, kihagyva (utkozes): {n_skip}")
order = sorted([n for n in NETS if n != "GND"], key=lambda n: (-WIDTH.get(n, DEFAULT_W), len(NETS[n])))
for n in reversed(getattr(_T, "ROUTE_FIRST", [])): order.remove(n); order.insert(0, n)      # szuk helyen levo IC labai elobb
base = cu.copy()
for attempt in range(int(os.environ.get("NYAK_PROBA", 12))):
    cu[:] = base; tracks.clear(); vias.clear(); failed = None
    snap = cu.copy(); fixed_tracks(); preroute(); PRE_CELLS = (cu != snap)
    if not gnd_vias(): sys.exit("GND via nem fer el")     # a GND viak elsokent foglalnak helyet
    PARTIAL = os.environ.get("NYAK_PARTIAL")             # hibakereseshez: az elakado halozatokat kihagyja, a tobbit menti
    for n in order:
        if not route_net(n):
            print("   kihagyva:", n) if PARTIAL else None
            failed = failed or n
            if not PARTIAL: break
    if failed is None or PARTIAL: break
    print(f"proba {attempt}: elakadt: {failed}")
    if failed: order.remove(failed); order.insert(0, failed)
else:
    sys.exit("nem sikerult")
def stitch():
    """GND varrat-viak: a ket GND kitoltest suruen osszekoti (a panel szelen es belul ahol szabad hely van)"""
    st = getattr(_T, "STITCH", None)
    if not st: return 0
    pitch, inset, inner = st; nid = NID["GND"]; n = 0
    vl = legal_map(nid, VIA_D / 2 + 0.3)               # a kitoltes ~0.3 mm-rel tavolabb marad mas haloztatol: a via teljesen a GND-ben legyen
    pts = []
    for x in np.arange(inset, W - inset + 1e-6, pitch): pts += [(x, inset), (x, H - inset)]
    for y in np.arange(inset + pitch, H - inset - 1e-6, pitch): pts += [(inset, y), (W - inset, y)]
    for x in np.arange(inset + inner, W - inset - 1e-6, inner):
        for y in np.arange(inset + inner, H - inset - 1e-6, inner): pts.append((x, y))
    for (x, y) in pts:
        ix, iy = int(round(x / G)), int(round(y / G))
        if not vl[:, iy, ix].all() or NOVIA[iy, ix]: continue
        if any(math.hypot(v["p"][0] - ix * G, v["p"][1] - iy * G) < 1.2 for v in vias): continue    # mas via (GND is) ne legyen kozel
        vias.append(dict(p=(round(ix * G, 3), round(iy * G, 3)), net="GND")); n += 1
        for L in LAYERS: paint_disc(L, (ix * G, iy * G), VIA_D / 2, nid)
        vl = legal_map(nid, VIA_D / 2 + 0.3) if n % 20 == 0 else vl
    return n
print("GND varrat-viak:", stitch())
_dv = []                                                # ugyanazon halozat egymasra eso viai (atvett + uj): egy marad
for v in vias:
    if not any(w["net"] == v["net"] and math.hypot(w["p"][0] - v["p"][0], w["p"][1] - v["p"][1]) < 0.3 for w in _dv): _dv.append(v)
vias[:] = _dv
json.dump(dict(tracks=tracks, vias=vias), open(os.path.join(D, "routes.json"), "w"), indent=1)
print(f"kesz: {len(tracks)} szakasz, {len(vias)} via, also retegen {sum(t['layer'] == 1 for t in tracks)}, belso (In2) {sum(t['layer'] == 2 for t in tracks)} szakasz; sorrend {order}")
