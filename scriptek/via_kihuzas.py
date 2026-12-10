"""Via-k kihuzasa a forrasztopadokbol (2026-12-10). A router a padot hasznalta via-helynek: a nyitott furat beultetesnel elszivja a forraszt.
Ez az utofeldolgozo minden olyan viat, amelynek furata SMD padra vagy annak maszknyilasara esik, a legkozelebbi szabad helyre tesz a pad melle
(a furat szele legalabb 0.15 mm-re a pad szeletol -> a via maszk ala kerul; ha maskepp nem fer el, 0.5 mm-es viaval), es rovid csonkkal koti vissza: a felso retegen a padhoz, a tobbi retegen
az ott vegzodo utakhoz. Minden retegen tavolsag-ellenorzes (0.2 mm), furat-furat 0.25 mm. Ismetelve nem valtoztat.
Futtatas (a lap megepitese utan, mert a padok alakjat a .kicad_pcb-bol veszi):
  NYAK_TERV=meshsolar_terv python3 via_kihuzas.py ../nyak        -> ../nyak/utak.json modosul; utana nyak_epit ujra
Teljes ujrahuzalozas utan sorrend: nyak_router -> emc_modositas -> nyak_epit -> via_kihuzas -> nyak_epit."""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_T = __import__(os.environ.get("NYAK_TERV", "meshsolar_terv"))
import pcbnew
from shapely.geometry import Point, LineString, Polygon, box
from shapely.strtree import STRtree
D = sys.argv[1]; O = 100.0; W, H = _T.BOARD
CLR, H2H, MASK = 0.2, 0.25, 0.15                 # rez-rez, furat-furat, furat szele a pad szeletol
SKIP_PADS = {("U8", "11"), ("U1", "17")}          # hutopad alatti via: szandekos (hoelvezetes)
EPS = -0.02                                      # tartalek a kor-kozelites es a kerekites miatt (a DRC pontosan 0.2-nel mar hibat jelez)
b = pcbnew.LoadBoard(os.path.join(D, _T.NAME + ".kicad_pcb"))
J = json.load(open(os.path.join(D, "utak.json")))

def poly_of(pad, layer):
    ps = pad.GetEffectivePolygon(layer, pcbnew.ERROR_INSIDE); o = ps.Outline(0)
    return Polygon([(o.CPoint(i).x / 1e6 - O, o.CPoint(i).y / 1e6 - O) for i in range(o.PointCount())])
# akadalyok: (reteg-halmaz, halozat, alakzat, fajta, extra)
OBJ = []
SMD = []                                         # felso SMD padok (forrasztott): (ref, num, net, polygon)
for f in b.GetFootprints():
    ref = f.GetReference()
    for p in f.Pads():
        net = p.GetNetname() or None; at = p.GetAttribute()
        if at in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
            ds = p.GetDrillSize(); c = Point(p.GetPosition().x / 1e6 - O, p.GetPosition().y / 1e6 - O)
            hole = c.buffer(max(ds.x, ds.y) / 2e6)
            cu = poly_of(p, pcbnew.F_Cu) if at == pcbnew.PAD_ATTRIB_PTH else hole
            OBJ.append(({0, 1, 2}, net, cu.union(hole), "th", hole))
        else:
            top = p.IsOnLayer(pcbnew.F_Cu); pg = poly_of(p, pcbnew.F_Cu if top else pcbnew.B_Cu)
            OBJ.append(({0} if top else {1}, net, pg, "smd", None))
            if top and p.GetNumber() and not ref.startswith("FID"): SMD.append((ref, p.GetNumber(), net, pg))
            if ref.startswith("FID"): OBJ.append(({0}, None, pg.buffer(0.5), "keep", None))
    for z in f.Zones():
        if z.GetIsRuleArea():
            bb = z.GetBoundingBox(); OBJ.append(({L for L, lid in ((0, pcbnew.F_Cu), (1, pcbnew.B_Cu), (2, pcbnew.In2_Cu)) if z.IsOnLayer(lid)}, None,
                                                 box(bb.GetLeft() / 1e6 - O, bb.GetTop() / 1e6 - O, bb.GetRight() / 1e6 - O, bb.GetBottom() / 1e6 - O), "keep", None))
for (x0, y0, x1, y1) in getattr(_T, "SLOTS", []): OBJ.append(({0, 1, 2}, None, box(x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5), "keep", None))
def trk_obj(t): return ({t["layer"]}, t["net"], LineString([t["a"], t["b"]]).buffer(t["w"] / 2), "trk", None)
def via_obj(v): return ({0, 1, 2}, v["net"], Point(v["p"]).buffer(v.get("d", _T.VIA_D) / 2), "via", Point(v["p"]).buffer(v.get("drill", _T.VIA_DRILL) / 2))
TOBJ = [trk_obj(t) for t in J["tracks"]]; VOBJ = [via_obj(v) for v in J["vias"]]
KEEP = [(box(x0, y0, x1, y1), set(Ls)) for (x0, y0, x1, y1, Ls) in getattr(_T, "ROUTE_KEEPOUTS", [])]
BOARD_OK = box(0.5, 0.5, W - 0.5, H - 0.5)
smd_tree = STRtree([s[3] for s in SMD])

def offenders():
    out = []
    for i, v in enumerate(J["vias"]):
        r = v.get("drill", _T.VIA_DRILL) / 2; c = Point(v["p"])
        hit = [SMD[k] for k in smd_tree.query(c.buffer(r + MASK)) if SMD[k][3].distance(c) < r + MASK - 0.03 and (SMD[k][0], SMD[k][1]) not in SKIP_PADS]
        skip = any((SMD[k][0], SMD[k][1]) in SKIP_PADS and SMD[k][3].contains(c) for k in smd_tree.query(c))
        if hit and not skip: out.append((i, hit))
    return out

def all_obj(skip_via=None, skip_tracks=()):
    return OBJ + [o for k, o in enumerate(TOBJ) if k not in skip_tracks] + [o for k, o in enumerate(VOBJ) if k != skip_via]

def clear_shape(shape, layers, net, objs, tree, clr=CLR):
    for k in tree.query(shape.buffer(clr + 0.01)):
        Ls, n, g, kind, _ = objs[k]
        if not (Ls & layers): continue
        if kind == "keep" or n != net:
            if g.distance(shape) < clr - EPS: return False
    return True

def try_move(i, hit, small=False):
    v = J["vias"][i]; net = v["net"]; p = tuple(v["p"]); d = v.get("d", _T.VIA_D); dr = v.get("drill", _T.VIA_DRILL)
    if small and d <= 0.6: d = 0.5                 # JLC: 0.5 / 0.3 mm via meg felar nelkul gyarthato
    R, r = d / 2, dr / 2
    objs = all_obj(skip_via=i); tree = STRtree([o[2] for o in objs])
    node = {}                                    # reteg -> az itt vegzodo utak szelessege
    for t in J["tracks"]:
        if t["net"] == net and (math.dist(t["a"], p) < 0.01 or math.dist(t["b"], p) < 0.01): node.setdefault(t["layer"], []).append(t["w"])
    # a pad, amihez a via tartozik: amelyikben benne van / amelyikhez a legkozelebb
    own = min(hit, key=lambda s: s[3].distance(Point(p)))
    pg = own[3]; inner = pg.buffer(-0.12) if not pg.buffer(-0.12).is_empty else pg
    from shapely.ops import nearest_points
    p0 = nearest_points(inner, Point(p))[0]; p0 = (round(p0.x, 3), round(p0.y, 3))      # a felso csonk kezdopontja a padon belul
    in_keep = [k for k, (g, Ls) in enumerate(KEEP) if g.contains(Point(p))]
    old_disc = Point(p).buffer(v.get("d", _T.VIA_D) / 2 - 0.01); exempt = pg.union(old_disc)
    best = None; sites = 0
    def path(a, q, w, L):
        """a -> q a megadott retegen: egyenes, vagy egy toressel (a koztes pont a kezdopont koruli gyurukon)"""
        def free(pts):
            s = LineString(pts).buffer(w / 2)
            if not BOARD_OK.contains(s): return False
            s = s.difference(exempt if L == 0 else old_disc)      # a sajat pad / a regi via rezen belul eddig is rez volt: ott nem kell ujra merni
            if s.is_empty: return True
            if not clear_shape(s, {L}, net, objs, tree): return False
            if net != "GND" and L in (1, 2) and any(g.intersects(s) and k not in in_keep and L in Ls for k, (g, Ls) in enumerate(KEEP)): return False
            return True
        if free([a, q]): return [a, q]
        for rr in [x * 0.1 for x in range(3, 31)]:
            for an in range(0, 360, 15):
                m = (round(a[0] + rr * math.cos(math.radians(an)), 3), round(a[1] + rr * math.sin(math.radians(an)), 3))
                if math.dist(m, q) < 0.2: continue
                if free([a, m, q]): return [a, m, q]
        return None
    for rad in [x * 0.05 for x in range(8, 91)]:
        for ang in range(0, 360, 15):
            q = (round(p[0] + rad * math.cos(math.radians(ang)), 3), round(p[1] + rad * math.sin(math.radians(ang)), 3)); Q = Point(q)
            if not BOARD_OK.contains(Q.buffer(R)): continue
            if net != "GND" and any(g.contains(Q) and k not in in_keep and (Ls & {1, 2}) for k, (g, Ls) in enumerate(KEEP)): continue
            if any(g.contains(Q) and k not in in_keep and Ls == {0} for k, (g, Ls) in enumerate(KEEP)): continue
            if any(SMD[k][3].distance(Q) < r + MASK - EPS for k in smd_tree.query(Q.buffer(r + MASK + 0.01))): continue
            vs = Q.buffer(R)
            if not clear_shape(vs, {0, 1, 2}, net, objs, tree): continue
            ok = True
            for k in tree.query(Q.buffer(1.2)):
                Ls, n, g, kind, hole = objs[k]
                if hole is not None and hole.distance(Q) < r + H2H - EPS: ok = False; break
                if kind == "via" and n == net and g.centroid.distance(Q) < _T.VIA_D + 0.05: ok = False; break
            if not ok: continue
            sites += 1
            if sites > 400: break
            segs = []
            wf = min(max(node.get(0, [0.3 if d < 0.8 else 0.5])), 0.8)
            for w_try in ([wf, 0.25, 0.2] if wf > 0.25 else [wf, 0.2]):
                pts = path(p0, q, w_try, 0)
                if pts: segs += [dict(net=net, a=list(pts[k]), b=list(pts[k + 1]), w=w_try, layer=0) for k in range(len(pts) - 1)]; break
            else: continue
            if 0 in node and math.dist(p0, p) > 0.01: segs.append(dict(net=net, a=list(p), b=list(p0), w=min(min(node[0]), 0.3), layer=0))
            for L in (1, 2):
                if L not in node: continue
                for w in dict.fromkeys([min(max(node[L]), 0.8), min(min(node[L]), 0.8)]):
                    pts = path(p, q, w, L)
                    if pts: segs += [dict(net=net, a=list(pts[k]), b=list(pts[k + 1]), w=w, layer=L) for k in range(len(pts) - 1)]; break
                else: ok = False; break
            if not ok: continue
            best = (q, segs); break
        if best or sites > 400: break
    if best is not None and small and d == 0.5: best = (best[0], best[1], 0.5)
    if best is None and small: print(f"  (nincs megoldas: {net} {p} {own[0]}.{own[1]}; szabad via-hely: {sites}; retegek: {sorted(node)})")
    return best, own

moved, failed = [], []
for _round in range(3):
    off = offenders()
    if not off: break
    progress = False
    for i, hit in off:
        res, own = try_move(i, hit)
        if res is None: res, own = try_move(i, hit, small=True)
        v = J["vias"][i]
        if res is None:
            if _round == 2: failed.append((v["net"], v["p"], own[0] + "." + own[1]))
            continue
        if len(res) == 3: v["d"], v["drill"] = 0.5, 0.3
        q, segs = res[0], res[1]; moved.append((v["net"], tuple(v["p"]), q, own[0] + "." + own[1]))
        v["p"] = list(q); VOBJ[i] = via_obj(v)
        for s in segs: J["tracks"].append(s); TOBJ.append(trk_obj(s))
        progress = True
    if not progress: failed = [(J["vias"][i]["net"], J["vias"][i]["p"], h[0][0] + "." + h[0][1]) for i, h in offenders()]; break
json.dump(J, open(os.path.join(D, "utak.json"), "w"), indent=1)
print("athelyezve:", len(moved), " nem sikerult:", len(failed))
for f in failed: print("  NEM:", f)
if "-v" in sys.argv:
    for m in moved: print("  ", m)
