"""KiCad (pcbnew) oldal. 1. lepes: alkatreszek + halozatok -> pads.json; 2. lepes (routes.json megvan): utak, viak, GND-zonak, DRC-hez mentes.
Futtatas: KiCad python  pcb_build.py <kimeneti_mappa> [routes.json]"""
import sys, os, json, math, pcbnew
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
TERV = os.environ.get("PCB_DESIGN", "meshsolar_design")                 # melyik panel: nyak_terv (hovedelem) vagy mppt_terv
_T = __import__(TERV); BOARD, PARTS, NETS, WIDTH, DEFAULT_W, CLR, VIA_D, VIA_DRILL, LABELS = _T.BOARD, _T.PARTS, _T.NETS, _T.WIDTH, _T.DEFAULT_W, _T.CLR, _T.VIA_D, _T.VIA_DRILL, _T.LABELS
NAME = getattr(_T, "NAME", "hidegvedelem")
OUT = sys.argv[1]; ROUTES = sys.argv[2] if len(sys.argv) > 2 else None
FPDIR = os.environ.get("KICAD_FOOTPRINT_DIR") or os.path.expanduser("~/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints")   # mas gepen: KICAD_FOOTPRINT_DIR
O = 100.0                                          # a panel eltolasa a lapon
mm = pcbnew.FromMM
def P(x, y): return pcbnew.VECTOR2I(mm(x + O), mm(y + O))

b = pcbnew.BOARD()
ds = b.GetDesignSettings()
NCU = getattr(_T, "COPPER_LAYERS", 2)              # 4: F.Cu, In1 (tiszta GND sik), In2 (utak + GND), B.Cu
ds.SetCopperLayerCount(NCU)
LMAP = {0: pcbnew.F_Cu, 1: pcbnew.B_Cu, 2: pcbnew.In2_Cu}
ds.m_TrackMinWidth = mm(0.2); ds.m_MinClearance = mm(CLR); ds.m_ViasMinSize = mm(VIA_D); ds.m_MinThroughDrill = mm(VIA_DRILL)
ds.m_CopperEdgeClearance = mm(0.5)
if hasattr(_T, "DRC_CLR"):                          # alapertelmezett netclass hezag (a DRC ezt nezi)
    ds.m_NetSettings.GetDefaultNetclass().SetClearance(mm(_T.DRC_CLR)); ds.m_MinClearance = mm(_T.DRC_CLR)
nets = {}
for n in NETS:
    ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni
# panel korvonal (lekerekitett sarkok nelkul, egyszeru teglalap)
W, H = BOARD
for (x0, y0, x1, y1) in [(0, 0, W, 0), (W, 0, W, H), (W, H, 0, H), (0, H, 0, 0)]:
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(P(x0, y0)); s.SetEnd(P(x1, y1)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
for (x0, y0, x1, y1) in getattr(_T, "SLOTS", []):          # marasok (belso kivagas)
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_RECT); s.SetStart(P(x0, y0)); s.SetEnd(P(x1, y1)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
pinnet = {(r, p): n for n, lst in NETS.items() for r, p in lst}
fps = {}
for ref, (lib, fpn, val, lcsc, x, y, rot) in PARTS.items():
    m = pcbnew.FootprintLoad(lib + ".pretty" if os.path.isabs(lib) else os.path.join(FPDIR, lib + ".pretty"), fpn)   # abszolut ut: sajat konyvtar (sources/)
    m.SetReference(ref); m.SetValue(val); m.SetPosition(P(x, y)); m.SetOrientationDegrees(rot)
    if lcsc: m.SetField("LCSC", lcsc) if hasattr(m, "SetField") else None
    b.Add(m); fps[ref] = m
    if ref in getattr(_T, "BOTTOM", ()):              # also oldali alkatresz (tesztpont)
        try: m.Flip(m.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
        except Exception: m.Flip(m.GetPosition(), False)
    if ref in getattr(_T, "LOCAL_CLR", {}):
        for pad in m.Pads(): pad.SetLocalClearance(mm(_T.LOCAL_CLR[ref]))
    if getattr(_T, "TB_NO_CRTYD", False) and fpn.startswith("TerminalBlock"):   # egymashoz illeszkedo sorkapcsok: a gyari udvar 0.5 mm-rel nagyobb a testnel
        for g in list(m.GraphicalItems()):
            if g.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd): m.Remove(g)
    for pad in m.Pads():
        if fpn.startswith("TerminalBlock"):            # KF350: 1.3 mm furat, 2.6 mm forrasztofelulet
            pad.SetDrillSize(pcbnew.VECTOR2I(mm(1.3), mm(1.3))); pad.SetSize(pcbnew.VECTOR2I(mm(2.6), mm(2.6)))
        k = (ref, pad.GetNumber())
        if k in pinnet: pad.SetNet(nets[pinnet[k]])
    # Value a gyartasi retegrol el
    m.Value().SetVisible(False)
    bot = m.GetLayer() == pcbnew.B_Cu
    m.Reference().SetLayer(pcbnew.B_Fab if bot else pcbnew.F_Fab)
    for f in m.GetFields():                           # LCSC es egyeb mezok: gyartasi reteg, rejtve
        if not f.IsReference(): f.SetLayer(pcbnew.B_Fab if bot else pcbnew.F_Fab); f.SetVisible(False)
    if not getattr(_T, "SILK_KEEP", False) or fpn.startswith(getattr(_T, "SILK_SKIP", ("-",))):          # v1: apro, egymasba logo szitarajzok helyett csak a forrpont-feliratok
        for g in m.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS: g.SetLayer(pcbnew.F_Fab)            
# forrpont-feliratok a szitan
for ref, pn, lab, dx, dy, al in LABELS:
    pos = [p for p in fps[ref].Pads() if p.GetNumber() == pn][0].GetPosition()
    t = pcbnew.PCB_TEXT(b); t.SetText(lab); t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8))); t.SetTextThickness(mm(0.15))
    t.SetHorizJustify({"L": pcbnew.GR_TEXT_H_ALIGN_LEFT, "R": pcbnew.GR_TEXT_H_ALIGN_RIGHT, "C": pcbnew.GR_TEXT_H_ALIGN_CENTER}[al])
    t.SetPosition(pcbnew.VECTOR2I(pos.x + mm(dx), pos.y + mm(dy))); b.Add(t)

for txt, x, y, h, rot in getattr(_T, "SILK_TEXT", []):    # szabad helyre irt feliratok (blokk-nevek), mm-ben; h = betumagassag
    t = pcbnew.PCB_TEXT(b); t.SetText(txt); t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(mm(h), mm(h))); t.SetTextThickness(mm(max(0.15, h * 0.18)))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetPosition(P(x, y)); t.SetTextAngle(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T)); b.Add(t)

for txt, x, y, h in getattr(_T, "SILK_BACK", []):         # also oldali felirat (tukrozve), pl. specifikacio; tobb soros is lehet
    t = pcbnew.PCB_TEXT(b); t.SetText(txt); t.SetLayer(pcbnew.B_SilkS); t.SetMirrored(True)
    t.SetTextSize(pcbnew.VECTOR2I(mm(h), mm(h))); t.SetTextThickness(mm(max(0.15, h * 0.18)))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetPosition(P(x, y)); b.Add(t)

def dump_pads():
    out = []
    for ref, m in fps.items():
        for pad in m.Pads():
            bb = pad.GetBoundingBox()
            out.append(dict(ref=ref, num=pad.GetNumber(), net=pad.GetNetname() or None,
                            x0=pcbnew.ToMM(bb.GetLeft()) - O, y0=pcbnew.ToMM(bb.GetTop()) - O, x1=pcbnew.ToMM(bb.GetRight()) - O, y1=pcbnew.ToMM(bb.GetBottom()) - O,
                            cx=pcbnew.ToMM(pad.GetPosition().x) - O, cy=pcbnew.ToMM(pad.GetPosition().y) - O,
                            th=pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH), npth=pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH,
                            bot=pad.IsOnLayer(pcbnew.B_Cu) and not pad.IsOnLayer(pcbnew.F_Cu),
                            round=pad.GetShape(pcbnew.F_Cu if pad.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu) == pcbnew.PAD_SHAPE_CIRCLE))
    keep = []                                       # labnyomok tiltott teruletei (pl. SHT4x alatt): ide nem mehet ut
    for ref, m in fps.items():
        for z in m.Zones():
            if z.GetIsRuleArea() and z.GetDoNotAllowTracks():
                bb = z.GetBoundingBox()
                keep.append(dict(ref=ref, x0=pcbnew.ToMM(bb.GetLeft()) - O, y0=pcbnew.ToMM(bb.GetTop()) - O, x1=pcbnew.ToMM(bb.GetRight()) - O, y1=pcbnew.ToMM(bb.GetBottom()) - O,
                                 layers=[L for L, lid in LMAP.items() if z.IsOnLayer(lid)]))
    for (x0, y0, x1, y1) in getattr(_T, "SLOTS", []):    # maras + 0.5 mm rez-tavolsag
        keep.append(dict(ref="SLOT", x0=x0 - 0.5, y0=y0 - 0.5, x1=x1 + 0.5, y1=y1 + 0.5, layers=[0, 1]))
    crt = []                                        # alkatresz-udvarok (elrendezes-ellenorzeshez)
    for ref, m in fps.items():
        c = m.GetCourtyard(pcbnew.B_Cu if m.GetLayer() == pcbnew.B_Cu else pcbnew.F_Cu)
        bb = c.BBox() if c.OutlineCount() else m.GetBoundingBox(False, False)
        crt.append(dict(ref=ref, bot=m.GetLayer() == pcbnew.B_Cu, x0=pcbnew.ToMM(bb.GetLeft()) - O, y0=pcbnew.ToMM(bb.GetTop()) - O, x1=pcbnew.ToMM(bb.GetRight()) - O, y1=pcbnew.ToMM(bb.GetBottom()) - O))
    json.dump(dict(board=BOARD, pads=out, keepouts=keep, courtyards=crt), open(os.path.join(OUT, "pads.json"), "w"), indent=1)

if ROUTES is None:
    dump_pads(); print("pads.json kesz")
else:
    r = json.load(open(ROUTES))
    for t in r["tracks"]:
        tr = pcbnew.PCB_TRACK(b); tr.SetStart(P(*t["a"])); tr.SetEnd(P(*t["b"])); tr.SetWidth(mm(t["w"]))
        tr.SetLayer(LMAP[t["layer"]]); tr.SetNet(nets[t["net"]]); b.Add(tr)
    kept = []
    for v in r["vias"]:
        k = next((k for k in kept if k["net"] == v["net"] and math.dist(k["p"], v["p"]) < VIA_D), None)
        if k:                                         # ugyanazon halozat egymasba logo viaja (furat-furat hiba): elhagyva, a hozza futo utak rovid csonkkal a megmaradtra
            for t in r["tracks"]:
                if t["net"] == v["net"] and any(math.dist(e, v["p"]) < 0.01 for e in (t["a"], t["b"])):
                    tr = pcbnew.PCB_TRACK(b); tr.SetStart(P(*v["p"])); tr.SetEnd(P(*k["p"])); tr.SetWidth(mm(min(t["w"], VIA_D)))
                    tr.SetLayer(LMAP[t["layer"]]); tr.SetNet(nets[t["net"]]); b.Add(tr)
            continue
        kept.append(v)
        via = pcbnew.PCB_VIA(b); via.SetPosition(P(*v["p"])); via.SetWidth(mm(v.get("d", VIA_D))); via.SetDrill(mm(v.get("drill", VIA_DRILL))); via.SetNet(nets[v["net"]]); b.Add(via)
    # GND zonak mindket oldalon
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu) + ((pcbnew.In1_Cu, pcbnew.In2_Cu) if NCU == 4 else ()):
        z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(nets["GND"])
        z.SetLocalClearance(mm(0.3)); z.SetMinThickness(mm(0.25))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if getattr(_T, 'ZONE_FULL', False) else pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(mm(getattr(_T, "THERMAL_GAP", 0.3))); z.SetThermalReliefSpokeWidth(mm(getattr(_T, "SPOKE_W", 0.4)))
        try: z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)      # leszakadt rez-sziget ne maradjon
        except Exception: pass
        ol = z.Outline(); ol.NewOutline()
        for (x, y) in [(0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)]: ol.Append(mm(x + O), mm(y + O))
        b.Add(z)
    for ref, num in getattr(_T, "FULL_PADS", []):    # thermal relief helyett teljes kotes (EP, arnyekolas, ahol a kullok nem ferenek el)
        for pad in fps[ref].Pads():
            if pad.GetNumber() == num: pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    # GND varrat-via, amit egyik kitoltes sem er el es ut sem: torles, ujratoltes
    ends = {(t.GetStart().x, t.GetStart().y) for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T} | {(t.GetEnd().x, t.GetEnd().y) for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T}
    dead = [v for v in b.GetTracks() if v.Type() == pcbnew.PCB_VIA_T and v.GetNetname() == "GND" and (v.GetPosition().x, v.GetPosition().y) not in ends
            and not any(z.HitTestFilledArea(L, v.GetPosition()) for z in b.Zones() for L in (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu) if z.IsOnLayer(L))]
    for v in dead: b.Remove(v)
    if dead: print("kitoltes nelkuli GND via torolve:", len(dead)); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    path = os.path.join(OUT, NAME + ".kicad_pcb")
    b.Save(path); print("mentve", path)
    if hasattr(_T, "DRC_CLR"):                     # a netclass a projektfajlban van (KiCad 7+): minimalis .kicad_pro a DRC-hez
        json.dump({"meta": {"filename": NAME + ".kicad_pro", "version": 1},
                   "net_settings": {"meta": {"version": 3}, "classes": [{"name": "Default", "clearance": _T.DRC_CLR, "track_width": DEFAULT_W,
                                    "via_diameter": VIA_D, "via_drill": VIA_DRILL, "microvia_diameter": 0.3, "microvia_drill": 0.1,
                                    "diff_pair_gap": 0.25, "diff_pair_width": 0.2, "wire_width": 6, "bus_width": 12, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": 2147483647}]}},
                  open(os.path.join(OUT, NAME + ".kicad_pro"), "w"), indent=2)
