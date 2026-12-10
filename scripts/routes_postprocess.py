"""MeshSolarAllinOne: a router utan, az routes.json-on (python3 routes_postprocess.py ../pcb/routes.json).
A GND varrat-viak kozul torli azokat, amelyek furata tul kozel van a RAK tartolyukakhoz (furat-furat 0.25 mm, KiCad DRC);
a tartolyuk padja maga is GND, igy kapcsolat nem vesz el."""
import json, sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("PCB_DESIGN", "meshsolar_design")
T = __import__(os.environ["PCB_DESIGN"])
ST = [(v[-3], v[-2]) for k, v in T.PARTS.items() if k.startswith("ST")]
LIM = 2.13 / 2 + T.VIA_DRILL / 2 + 0.25 + 0.02
p = sys.argv[1]; J = json.load(open(p)); n0 = len(J["vias"])
J["vias"] = [v for v in J["vias"] if not (v["net"] == "GND" and any(math.hypot(v["p"][0] - x, v["p"][1] - y) < LIM for x, y in ST))]
json.dump(J, open(p, "w"), indent=1)
print(f"tartolyuk melletti GND via torolve: {n0 - len(J['vias'])}")
