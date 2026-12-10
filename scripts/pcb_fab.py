"""JLCPCB gyartasi fajlok: Gerber + furat zip, BOM es CPL (pick&place) csv. Futtatas: gmshenv python pcb_fab.py <mappa>"""
import sys, os, csv, math, subprocess, zipfile, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
TERV = os.environ.get("PCB_DESIGN", "meshsolar_design")                 # melyik panel: nyak_terv (hovedelem) vagy mppt_terv
_T = __import__(TERV); PARTS = _T.PARTS
NAME = getattr(_T, "NAME", "hidegvedelem")
D = sys.argv[1]; PCB = os.path.join(D, NAME + ".kicad_pcb"); OUT = os.path.join(D, "jlcpcb"); os.makedirs(OUT, exist_ok=True)
CLI = os.environ.get("KICAD_CLI") or os.path.expanduser("~/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")   # mas gepen: KICAD_CLI
G = os.path.join(OUT, "gerber"); os.makedirs(G, exist_ok=True)
for f in glob.glob(G + "/*"): os.remove(f)
subprocess.run([CLI, "pcb", "export", "gerbers", "--layers", ("F.Cu,In1.Cu,In2.Cu,B.Cu" if getattr(_T, "COPPER_LAYERS", 2) == 4 else "F.Cu,B.Cu") + ",F.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts", "--no-protel-ext", "-o", G + "/", PCB], check=True, capture_output=True)
subprocess.run([CLI, "pcb", "export", "drill", "--format", "excellon", "--drill-origin", "absolute", "--excellon-units", "mm", "-o", G + "/", PCB], check=True, capture_output=True)
with zipfile.ZipFile(os.path.join(OUT, NAME + "_gerber.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(glob.glob(G + "/*")): z.write(f, os.path.basename(f))
pos = os.path.join(OUT, "_pos.csv")
subprocess.run([CLI, "pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "front", "-o", pos, PCB], check=True, capture_output=True)
rows = list(csv.DictReader(open(pos)))
# JLC-forgatas korrekcio LCSC szamonkent (fok, +CCW): a JLC sajat labnyomanak 0 foka mas, mint a KiCade.
# Forras: JLC placement nezet (1-es lab pottye) a KiCad 1-es labhoz merve, v3.4, 2026-12-01. Uj alkatresznel ujra ellenorizni!
JLC_ROT = {"C477943": 270, "C53712": 270, "C351410": 270, "C42459160": 270, "C3019759": 270,                                        # Q1, U1, U2, U8, U9
    "C10493": 180, "C105166": 180, "C250130": 180, "C8326": 180, "C3113": 180, "C110499": 180, "C43307": 180, "C20526": 180, "C5446": 180,                         # SOT-23
    "C2870632": 180, "C2830320": 180, "C919459": 180, "C65114": 90,
    # 2026-12-10: az EasyEDA/JLC labnyomokkal gepi uton osszevetve (jlc_rotation_check.py): U12, U11, U13, JP2
    "C2862740": 180, "C2687116": 270, "C16106": 180, "C49257": 270}                                                                # U5, Q5/Q8, U7, JP1 (a KF128-nak NEM kell: 0 foknal kifele nez)
# JLC az alkatresz kozepet varja, a KiCad ezeknel az 1-es labat (KF128, tuskesor) ill. mas pontot (USB-C) ad: (dx, dy) mm 0 foknal, KiCad tengelyek (y lefele)
JLC_OFF = {"C474920": (1.27, 0.0), "C65114": (1.27, 2.54), "C165948": (0.0, -1.5), "C49257": (0.0, 2.54)}
def jlc_hely(r):
    lcsc = PARTS[r["Ref"]][3]; rot = float(r["Rot"]); x, y = float(r["PosX"]), float(r["PosY"]); dx, dy = JLC_OFF.get(lcsc, (0, 0)); a = math.radians(rot)
    return x + dx * math.cos(a) + dy * math.sin(a), y - (-dx * math.sin(a) + dy * math.cos(a)), (rot + JLC_ROT.get(lcsc, 0)) % 360      # pos fajl: y felfele
with open(os.path.join(OUT, NAME + "_cpl.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for r in rows:
        if PARTS.get(r["Ref"], (None,) * 4)[3]: x, y, rot = jlc_hely(r); w.writerow([r["Ref"], f"{x:.6f}mm", f"{y:.6f}mm", "Top", f"{rot:.6f}"])
os.remove(pos)
grp = collections.OrderedDict()
for ref, (lib, fp, val, lcsc, *_ ) in PARTS.items():
    if lcsc: grp.setdefault((fp, lcsc), (val, []))[1].append(ref)      # azonos LCSC szam egy sorba: ket sornal a JLC mindkettot kihagyja (LED-ek)
with open(os.path.join(OUT, NAME + "_bom.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
    for (fp, lcsc), (val, refs) in grp.items(): w.writerow([val, ",".join(refs), fp, lcsc])
print("kesz:", os.listdir(OUT))
