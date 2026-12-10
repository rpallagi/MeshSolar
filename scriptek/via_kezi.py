"""Kezi via-athelyezesek (2026-12-10): azok a padban ulo viak, amelyeket a via_kihuzas.py nem tudott kihuzni, mert a padot mas vezetek zarta korul.
Itt a kornyezo vezetekeket is at kellett rajzolni. Az utak.json-t modositja; ismetelve nem valtoztat (a mar torolt elemeket nem talalja -> kihagyja a lepest).
Futtatas: python3 via_kezi.py ../nyak   (utana nyak_epit + DRC + via_pad_ellenorzes)"""
import sys, os, json, math
D = sys.argv[1]; F = os.path.join(D, "utak.json"); J = json.load(open(F))
def near(p, q): return math.dist(p, q) < 0.011
def has_via(net, p): return any(v["net"] == net and near(v["p"], p) for v in J["vias"])
def rm_via(net, p):
    n = len(J["vias"]); J["vias"] = [v for v in J["vias"] if not (v["net"] == net and near(v["p"], p))]
    assert len(J["vias"]) == n - 1, ("via?", net, p)
def rm_trk(net, layer, a, b):
    n = len(J["tracks"])
    J["tracks"] = [t for t in J["tracks"] if not (t["net"] == net and t["layer"] == layer and ((near(t["a"], a) and near(t["b"], b)) or (near(t["a"], b) and near(t["b"], a))))]
    assert len(J["tracks"]) < n, ("track?", net, layer, a, b)
def trk(net, layer, w, *pts):
    for a, b in zip(pts, pts[1:]): J["tracks"].append(dict(net=net, a=list(a), b=list(b), w=w, layer=layer))
def via(net, p, d=None):
    v = dict(net=net, p=list(p))
    if d: v["d"], v["drill"] = d, 0.3
    J["vias"].append(v)
F_, B_, I_ = 0, 1, 2

# --- U5.3 LVDH: a padot az LS vezetek zarta korul. Az LS lejjebb kerul, a via a pad ala, a masik via az LS ala.
if has_via("LVDH", (25.2, 32.6)):
    rm_via("LVDH", (25.2, 32.6)); rm_via("LVDH", (25.2, 33.9))
    rm_trk("LVDH", I_, (25.2, 32.6), (25.2, 33.9)); rm_trk("LVDH", F_, (25.2, 33.9), (25.2, 34.3)); rm_trk("LVDH", F_, (25.2, 34.3), (25.4, 34.5))
    rm_trk("LS", F_, (23.85, 33.25), (25.45, 33.25)); rm_trk("LS", F_, (25.45, 33.25), (25.9, 32.8))
    trk("LS", F_, 0.2, (23.85, 33.25), (24.46, 33.25), (25.01, 33.8), (25.6, 33.8), (25.9, 33.5), (25.9, 32.8))
    via("LVDH", (25.25, 33.17)); via("LVDH", (25.45, 34.45))
    trk("LVDH", F_, 0.2, (25.25, 32.6), (25.25, 33.17)); trk("LVDH", I_, 0.2, (25.25, 33.17), (25.25, 34.25), (25.45, 34.45)); trk("LVDH", F_, 0.2, (25.45, 34.45), (25.4, 34.5))

# --- BMS: U2.5 BMSV, U2.3 OC, Q5.4 OC. A ket IC-labsor kozti resbe 0.5-os viak kerulnek (BN, BMSV, OC), a BN a B retegen megy fel az U2.6-hoz,
#     az OD B-retegu atloja lejjebb kerul, hogy a Q5.4 folott legyen hely az OC vianak.
if has_via("BMSV", (18.35, 55.75)):
    for a, b in (((17.25, 57.45), (17.7, 57.0)), ((17.7, 57.0), (17.7, 55.35)), ((17.7, 55.35), (17.95, 55.1)), ((17.95, 55.1), (18.15, 55.1))): rm_trk("BN", F_, a, b)
    trk("BN", F_, 0.2, (17.25, 57.45), (17.5, 57.65)); via("BN", (17.5, 57.65))
    trk("BN", B_, 0.2, (17.5, 57.65), (16.85, 57.0), (16.85, 55.4), (17.3, 54.95), (17.6, 54.95)); via("BN", (17.6, 54.95), 0.5); trk("BN", F_, 0.2, (17.6, 54.95), (18.2, 54.95))
    rm_via("BMSV", (18.35, 55.75)); rm_trk("BMSV", I_, (17.75, 55.15), (18.35, 55.75)); rm_trk("BMSV", I_, (13.55, 55.15), (17.75, 55.15))
    trk("BMSV", I_, 0.2, (13.55, 55.15), (16.95, 55.15), (17.6, 55.8)); via("BMSV", (17.6, 55.8), 0.5); trk("BMSV", F_, 0.2, (18.2, 55.8), (17.6, 55.8))
    for p in ((16.1, 56.85), (14.8, 58.4), (17.75, 57.9)): rm_via("OC", p)
    for a, b in (((16.1, 56.85), (14.8, 58.15)), ((14.8, 58.15), (14.8, 58.4)), ((16.7, 56.85), (17.75, 57.9))): rm_trk("OC", I_, a, b)
    rm_trk("OC", F_, (17.75, 57.9), (18.05, 58.2)); rm_trk("OC", F_, (18.05, 58.2), (18.05, 58.4))
    trk("OC", I_, 0.2, (14.5, 58.03), (14.92, 58.03), (16.1, 56.85)); trk("OC", I_, 0.2, (16.7, 56.85), (17.5, 56.85), (17.6, 56.75), (18.4, 57.55), (18.4, 57.75))
    via("OC", (14.5, 58.03), 0.5); via("OC", (17.6, 56.75), 0.5); via("OC", (18.4, 57.75))
    trk("OC", F_, 0.2, (17.0, 56.75), (17.6, 56.75)); trk("OC", F_, 0.2, (18.4, 57.75), (18.4, 58.5)); trk("OC", F_, 0.2, (14.5, 58.03), (14.5, 58.5))
    rm_trk("OD", B_, (15.4, 56.85), (13.25, 59.0)); trk("OD", B_, 0.2, (15.4, 56.85), (15.4, 58.05), (14.45, 59.0), (13.25, 59.0))

# --- U8 (CH224A) 7/8/9: a labak kozt nincs hely vianak. A VBUS vegig a felso retegen megy a labsor es a hutopad kozti csatornaban,
#     az USBDM via feljebb kerul; a CFG1 a lap szele felol felfele, a CC1 lefele kerul ki a labsor vegen tuli viahoz.
if has_via("VBUS", (39.6, 27.5)):
    rm_via("VBUS", (39.6, 27.5)); rm_via("VBUS", (38.7, 24.55)); rm_trk("VBUS", F_, (37.9, 25.35), (38.7, 24.55))
    for a, b in (((38.7, 24.55), (38.9, 24.55)), ((38.9, 24.55), (39.6, 25.25)), ((39.6, 25.25), (39.6, 27.5))): rm_trk("VBUS", I_, a, b)
    rm_via("USBDM", (38.8, 25.4)); rm_trk("USBDM", F_, (40.4, 23.75), (38.8, 25.35)); rm_trk("USBDM", F_, (38.8, 25.35), (38.8, 25.4))
    trk("USBDM", F_, 0.2, (40.4, 23.75), (39.4, 24.75)); via("USBDM", (39.4, 24.75)); trk("USBDM", I_, 0.2, (39.4, 24.75), (38.8, 25.35), (38.8, 25.4))
    trk("VBUS", F_, 0.2, (37.9, 25.35), (38.7, 25.35), (39.02, 25.67), (39.02, 27.28), (39.34, 27.6), (39.6, 27.6))
    rm_via("CFG1", (41.1, 26.75)); rm_trk("CFG1", F_, (41.0, 26.75), (41.1, 26.75))
    trk("CFG1", F_, 0.2, (40.9, 26.6), (41.4, 26.1), (41.4, 25.2), (41.1, 24.9), (41.1, 24.7)); via("CFG1", (41.1, 24.7)); trk("CFG1", I_, 0.2, (41.1, 24.7), (41.1, 26.75))
    rm_via("CC1", (40.4, 28.5)); trk("CC1", I_, 0.2, (40.4, 28.5), (40.4, 30.5)); via("CC1", (40.4, 30.5))
    trk("CC1", F_, 0.2, (40.9, 28.6), (41.0, 28.6), (41.4, 29.0), (41.4, 30.1), (41.0, 30.5), (40.4, 30.5))

json.dump(J, open(F, "w"), indent=1)
