"""Kezi via-athelyezesek (2026-12-10): azok a padban ulo viak, amelyeket a via_pullout.py nem tudott kihuzni, mert a padot mas vezetek zarta korul.
Itt a kornyezo vezetekeket is at kellett rajzolni. Az routes.json-t modositja; ismetelve nem valtoztat (a mar torolt elemeket nem talalja -> kihagyja a lepest).
Futtatas: python3 via_manual.py ../pcb   (utana pcb_build + DRC + via_pad_check)"""
import sys, os, json, math
D = sys.argv[1]; F = os.path.join(D, "routes.json"); J = json.load(open(F))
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

# --- RTC: U9.6 RTCB es U9.4 SDA. A C29 0.4 mm-rel lejjebb kerult (meshsolar_design.py), igy az U9.4 es a C29.1 koze befer egy 0.5-os via.
#     Az U9.6 mellol egy GND via es az U9.5 GND atloja elkerul (az U9.5 a C29.2 GND viajara kot).
if has_via("RTCB", (2.6, 41.05)):
    rm_via("RTCB", (2.6, 41.05)); rm_via("GND", (3.875, 41.19)); rm_trk("GND", F_, (4.42, 40.8), (3.875, 41.19)); rm_trk("GND", F_, (3.205, 41.95), (5.713, 39.687))
    trk("GND", F_, 0.3, (3.2, 41.95), (4.25, 42.138))
    via("RTCB", (3.75, 41.05), 0.5); trk("RTCB", F_, 0.2, (3.2, 41.05), (3.75, 41.05)); trk("RTCB", I_, 0.2, (2.6, 41.05), (3.75, 41.05))
    for a, b in (((2.975, 43.35), (3.55, 43.35)), ((3.305, 43.35), (4.25, 42.138)), ((3.55, 43.35), (3.305, 43.35))): rm_trk("GND", F_, a, b)
    trk("GND", F_, 0.3, (2.975, 43.75), (3.305, 43.75), (4.25, 42.138))
    for a, b in (((1.9, 42.85), (1.8, 42.95)), ((1.9, 42.85), (2.05, 42.85)), ((2.05, 42.85), (2.1, 42.8))): rm_trk("RTCB", F_, a, b)
    trk("RTCB", F_, 0.2, (2.1, 42.8), (1.7, 43.2), (1.7, 43.4))
    rm_via("SDA", (1.3, 42.25)); rm_trk("SDA", F_, (1.3, 42.2), (1.3, 42.25)); rm_trk("SDA", B_, (1.3, 42.25), (1.25, 42.3)); rm_trk("SDA", B_, (1.25, 42.3), (1.25, 44.5))
    for a, b in (((1.3, 42.25), (1.3, 42.6)), ((1.3, 42.6), (1.25, 42.65)), ((1.25, 42.65), (1.25, 43.15))): rm_trk("SDA", I_, a, b)
    via("SDA", (1.3, 42.7), 0.5); trk("SDA", F_, 0.2, (1.3, 42.2), (1.3, 42.7)); trk("SDA", B_, 0.2, (1.3, 42.7), (1.25, 42.75), (1.25, 44.5)); trk("SDA", I_, 0.2, (1.3, 42.7), (1.25, 42.75), (1.25, 43.15))

# --- U4.3 GND: a via 0.05 mm-rel odebb, kisebb (0.5) mereten
if has_via("GND", (13.15, 47.4)):
    rm_via("GND", (13.15, 47.4)); rm_trk("GND", F_, (12.45, 47.375), (13.15, 47.4)); trk("GND", F_, 0.3, (12.45, 47.375), (13.2, 47.4)); via("GND", (13.2, 47.4), 0.5)
# --- C23.2 GND: a via a pad fole kerul; az alatta futo VBL (In2) lejjebb megy
if has_via("GND", (35.2, 22.25)):
    rm_via("GND", (35.2, 22.25)); rm_trk("GND", F_, (34.6, 22.25), (35.2, 22.25)); trk("GND", F_, 0.3, (34.6, 22.25), (34.6, 21.4)); via("GND", (34.6, 21.4), 0.5)
    rm_trk("VBL", I_, (36.65, 21.55), (34.55, 21.55)); rm_trk("VBL", I_, (34.55, 21.55), (33.3, 22.8))
    trk("VBL", I_, 0.2, (36.65, 21.55), (35.55, 21.55), (35.05, 22.05), (34.05, 22.05), (33.3, 22.8))
# --- R41.2 RTCIN: a via feljebb es jobbra, a szomszed 3V3 via 0.2 mm-rel jobbra
if has_via("RTCIN", (12.4, 50.7)):
    rm_via("RTCIN", (12.4, 50.7)); rm_trk("RTCIN", F_, (12.4, 50.85), (12.4, 50.7)); rm_trk("RTCIN", I_, (12.4, 50.7), (11.7, 50.0))
    via("RTCIN", (12.53, 50.47), 0.5); trk("RTCIN", F_, 0.2, (12.53, 50.47), (12.53, 50.9)); trk("RTCIN", I_, 0.2, (11.7, 50.0), (12.17, 50.47), (12.53, 50.47))
    rm_via("3V3", (13.0, 50.1)); rm_trk("3V3", F_, (13.0, 50.1), (14.3, 51.4))
    via("3V3", (13.2, 50.1), 0.5); trk("3V3", I_, 0.2, (13.0, 50.1), (13.2, 50.1)); trk("3V3", F_, 0.2, (13.2, 50.1), (13.2, 50.3), (14.3, 51.4))
# --- C31.1 3V3C (2 via a padban): a LED1 eddig korbefogta a padot. A LED1 a C31 ket padja kozt megy at, a 3V3C torzs az In2-n megy tovabb a C20.1-hez,
#     a C31.1 a felso retegen kot a C20.1-re, a C31.2 GND a szomszed C32.2 GND-jere (a sajat GND viaja utban volt).
if has_via("3V3C", (34.75, 74.35)):
    rm_via("GND", (34.95, 73.5))
    for a, b in (((34.35, 72.825), (34.95, 72.8)), ((34.705, 72.8), (34.95, 73.5)), ((34.95, 72.8), (34.705, 72.8))): rm_trk("GND", F_, a, b)
    trk("GND", F_, 0.3, (33.1, 72.6), (34.2, 72.6))
    pts = [(32.95, 73.45), (33.5, 74.0), (33.5, 74.95), (33.75, 75.2), (34.95, 75.2), (35.15, 75.0), (35.15, 74.9), (35.2, 74.85), (35.2, 74.8), (35.6, 74.4), (37.5, 74.4)]
    for a, b in zip(pts, pts[1:]): rm_trk("LED1", F_, a, b)
    trk("LED1", F_, 0.2, (32.95, 73.45), (33.1, 73.6), (35.2, 73.6), (36.0, 74.4), (37.5, 74.4))
    rm_via("3V3C", (34.1, 73.85)); rm_via("3V3C", (34.75, 74.35)); rm_trk("3V3C", F_, (34.1, 73.85), (34.1, 74.0))
    trk("3V3C", I_, 0.2, (34.1, 73.85), (34.6, 74.35), (34.75, 74.35)); trk("3V3C", F_, 0.3, (34.7, 74.6), (35.3, 75.2), (35.7, 75.2))

json.dump(J, open(F, "w"), indent=1)
