"""MeshSolar 2026-12-10: az EMC kiegeszitesek (meshsolar_design.py vege) atvezetese a meglevo huzalozasba, teljes ujrahuzalozas nelkul.
Futtatas: python3 emc_changes.py ../pcb/routes.json   (egyszer; ismetelve nem valtoztat)"""
import json, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import meshsolar_design as T
p = sys.argv[1]; J = json.load(open(p))
near = lambda a, b: math.dist(a, b) < 0.02
def keep(t):
    if any(t["net"] == n and ((near(t["a"], a) and near(t["b"], b)) or (near(t["a"], b) and near(t["b"], a))) for n, a, b in T.EMC_KEEP_TRACKS): return True
    return not any(t["net"] == n and (near(t["a"], e) or near(t["b"], e)) for n, e in T.EMC_DEL_TRACK_ENDS)
n0, v0 = len(J["tracks"]), len(J["vias"])
J["tracks"] = [t for t in J["tracks"] if keep(t)]
J["vias"] = [v for v in J["vias"] if not any(v["net"] == n and near(v["p"], q) for n, q in T.EMC_DEL_VIAS)]
print("torolve:", n0 - len(J["tracks"]), "ut,", v0 - len(J["vias"]), "via")
for f in T.EMC_TRACKS:
    t = dict(net=f[0], a=list(f[1]), b=list(f[2]), w=f[3], layer=f[4] if len(f) > 4 else 0)
    if not any(x["net"] == t["net"] and x["layer"] == t["layer"] and near(x["a"], t["a"]) and near(x["b"], t["b"]) for x in J["tracks"]): J["tracks"].append(t)
for f in T.EMC_VIAS:
    v = dict(net=f[0], p=list(f[1]))
    if len(f) > 2: v["d"], v["drill"] = f[2]
    if not any(x["net"] == v["net"] and near(x["p"], v["p"]) for x in J["vias"]): J["vias"].append(v)
json.dump(J, open(p, "w"), indent=1)
print("utak:", len(J["tracks"]), "viak:", len(J["vias"]))
