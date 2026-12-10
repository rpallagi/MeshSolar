"""JLC beultetes ellenorzese rendeles elott: minden CPL-sorra letolti az alkatresz EasyEDA/JLC labnyomat (forras: JLCEDA/EasyEDA hivatalos konyvtar,
https://easyeda.com, https://lceda.cn), a CPL szerinti helyre es szogbe teszi, es osszeveti a lap tenyleges padjaival.
Hibat jelez, ha egy szamozott lab nem a sajat padjara esik (rossz forgatas / eltolas / mas labnyom).
Futtatas: NYAK_TERV=meshsolar_terv python3 jlc_forgatas_ellenorzes.py ../nyak [gyorsitotar-mappa]"""
import sys, os, csv, json, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_T = __import__(os.environ.get("NYAK_TERV", "meshsolar_terv")); PARTS = _T.PARTS; NAME = _T.NAME
import pcbnew
D = sys.argv[1]; CACHE = sys.argv[2] if len(sys.argv) > 2 else os.path.join(D, ".easyeda"); os.makedirs(CACHE, exist_ok=True)
# ahol az EasyEDA labszamozas mas, mint a KiCad labnyome, de az alkatresz fizikailag ugyanugy all: csak azt nezzuk, hogy minden lab padra esik-e
ANY_PAD = {"C691131": "aljzat: szimmetrikus, a ket sor szamozasa tukrozott", "C356828": "CMC: a ket tekercs felcserelheto", "C318884": "gomb: 4 lab, soronkent kozos",
           "C165948": "USB-C: osszevont labnevek"}
def easy(c):
    f = os.path.join(CACHE, c + ".json")
    if not os.path.exists(f) or os.path.getsize(f) < 500:
        subprocess.run(["curl", "-s", "-m", "40", f"https://easyeda.com/api/products/{c}/components?version=6.4.19.5", "-o", f], check=True)
    j = json.load(open(f))["result"]; ds = j["packageDetail"]["dataStr"]; ox, oy = ds["head"]["x"], ds["head"]["y"]
    pads = [(p[8], (float(p[2]) - ox) * 0.254, (float(p[3]) - oy) * 0.254) for p in (s.split("~") for s in ds["shape"]) if p[0] == "PAD"]
    names = {}
    for s in j["dataStr"]["shape"]:
        if s.startswith("P~"):
            g = s.split("^^"); names[s.split("~")[3]] = g[3].split("~")[4] if len(g) > 3 else ""
    return pads, names
b = pcbnew.LoadBoard(os.path.join(D, NAME + ".kicad_pcb")); FP = {f.GetReference(): f for f in b.GetFootprints()}
bad = 0
for r in csv.DictReader(open(os.path.join(D, "jlcpcb", NAME + "_cpl.csv"))):
    ref = r["Designator"]; lcsc = PARTS[ref][3]; x, y, rot = float(r["Mid X"][:-2]), -float(r["Mid Y"][:-2]), math.radians(float(r["Rotation"]))
    try: epads, names = easy(lcsc)
    except Exception as e: print(f"?? {ref:5} {lcsc}: nincs EasyEDA labnyom ({type(e).__name__}) -> kezzel ellenorizni"); continue
    kp = [(p.GetNumber(), p.GetBoundingBox()) for p in FP[ref].Pads() if p.GetNumber()]
    two_pin_pol = len(epads) == 2 and set(names.values()) & {"K", "C", "A"}          # dioda / LED: funkcio szerint (K = KiCad 1-es lab)
    worst = 0; miss = []
    for num, ex, ey in epads:
        px, py = x + ex * math.cos(rot) + ey * math.sin(rot), y - ex * math.sin(rot) + ey * math.cos(rot)
        if two_pin_pol: want = "1" if names.get(num) in ("K", "C") else "2"
        elif lcsc in ANY_PAD: want = None
        else: want = num
        cand = [bb for n, bb in kp if want is None or n == want]
        if not cand: continue                                                         # pl. kozepso hutopad, ami a KiCad labnyomban nincs
        d = min(math.hypot(max(bb.GetLeft() / 1e6 - px, 0, px - bb.GetRight() / 1e6), max(bb.GetTop() / 1e6 - py, 0, py - bb.GetBottom() / 1e6)) for bb in cand)
        worst = max(worst, d)
        if d > 0.15: miss.append(num)
    ok = not miss; bad += not ok
    if not ok or "-v" in sys.argv: print(f"{'OK ' if ok else 'HIBA'} {ref:5} {lcsc:10} forg {r['Rotation'][:5]:>5}  legnagyobb elteres {worst:.2f} mm {('rossz labak: ' + ','.join(miss[:8])) if miss else ''} {ANY_PAD.get(lcsc, '')}")
print("HIBAS sorok:", bad)
