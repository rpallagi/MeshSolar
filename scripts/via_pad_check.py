"""Fuggetlen ellenorzes a kesz lapon (.kicad_pcb): van-e via, amelynek furata forrasztott SMD pad maszknyilasaba er (a via_pullout.py-tol fuggetlen szamolas).
Futtatas: python3 via_pad_check.py ../pcb/meshsolar.kicad_pcb"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); O = 100e6
SKIP = {("U8", "11"), ("U1", "17"), ("U4", "17")}                    # hutopad: szandekos
pads = [(f.GetReference(), p) for f in b.GetFootprints() for p in f.Pads()
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and p.GetNumber() and p.IsOnLayer(pcbnew.F_Cu) and not f.GetReference().startswith("FID")]
polys = [(ref, p.GetNumber(), p.GetNetname(), p.GetEffectivePolygon(pcbnew.F_Cu, pcbnew.ERROR_INSIDE), p.GetBoundingBox()) for ref, p in pads]
bad = []; nv = 0; mind = 9e9
for t in b.GetTracks():
    if t.Type() != pcbnew.PCB_VIA_T: continue
    nv += 1; c = t.GetPosition(); r = t.GetDrillValue() // 2; lim = r + 150000          # furat szele < 0.15 mm a pad rezetol
    for ref, num, net, ps, bb in polys:
        if (ref, num) in SKIP: continue
        if c.x < bb.GetLeft() - lim or c.x > bb.GetRight() + lim or c.y < bb.GetTop() - lim or c.y > bb.GetBottom() + lim: continue
        d = 0 if ps.Contains(c) else ps.Outline(0).Distance(c)
        mind = min(mind, d - r)
        if d < lim: bad.append((ref, num, net, round((c.x - O) / 1e6, 2), round((c.y - O) / 1e6, 2), round((d - r) / 1e6, 3)))
print("viak:", nv, " padba / maszknyilasba ero furat:", len(bad), " legkisebb furatszel-pad tavolsag: %.3f mm" % (mind / 1e6))
for x in bad: print("  ", x)
