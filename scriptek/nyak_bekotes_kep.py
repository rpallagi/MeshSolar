"""Bekotesi kep: a KiCad 3D render (nyak/panel_felul_3d.png) + feliratok a forrpontokhoz -> nyak/panel_bekotes.png
Futtatas: python3 nyak_bekotes_kep.py <nyak_mappa>"""
import sys, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
nyak_terv = __import__(os.environ.get("NYAK_TERV", "nyak_terv")); BOARD, PARTS = nyak_terv.BOARD, nyak_terv.PARTS; TERM = getattr(nyak_terv, "TERM", True)
D = sys.argv[1]
im = Image.open(os.path.join(D, "panel_felul_3d.png")).convert("RGB"); a = np.asarray(im).astype(int)
dark = a.sum(2) < 250; ys, xs = np.nonzero(dark)
x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
sx, sy = (x1 - x0) / BOARD[0], (y1 - y0) / BOARD[1]
crop = (x0 - 30, y0 - 30, x1 + 30, y1 + 30); im = im.crop(crop)
PADS = {(p["ref"], p["num"]): (p["cx"], p["cy"]) for p in json.load(open(os.path.join(D, "pads.json")))["pads"]}
PIN = getattr(nyak_terv, "PIN", {})             # ugyanaz a hozzarendeles, mint a panelen
def px(ref):
    c = PADS[PIN[ref] if TERM and ref in PIN else (ref, "1")] if ref.startswith("TP") else (PARTS[ref][4], PARTS[ref][5])
    return (x0 + c[0] * sx - crop[0], y0 + c[1] * sy - crop[1])
ML, MR, MT, MB = (150, 150, 70, 330) if TERM else (430, 430, 70, 210)
_TOP = [c for c in getattr(nyak_terv, "CAPTIONS", None) or [] if PADS[(c[0], c[1])][1] < BOARD[1] / 2]   # felso elen levo sorkapocs (v3: napelem)
if _TOP: MT, MB = 280, 450
W, H = im.width + ML + MR, im.height + MT + MB
c = Image.new("RGB", (W, H), "white"); c.paste(im, (ML, MT)); d = ImageDraw.Draw(c)
F = "/System/Library/Fonts/Supplemental/Arial.ttf"; FB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
f, fb = ImageFont.truetype(F, 28), ImageFont.truetype(FB, 32)
RED, DRED = (200, 20, 20), (140, 0, 0)
t = getattr(nyak_terv, "TITLE", None) or f"Hővédelem panel – {'sorkapcsos' if TERM else 'forrpontos'} – bekötés ({BOARD[0]:.0f} × {BOARD[1]:.0f} mm, {sum(1 for k in PARTS if k[0] == 'H')} db M2.5 csavarlyuk)"
d.text((W / 2, 30), t, font=fb, fill="black", anchor="mm")
def line(ref, side, text):
    x, y = px(ref); x += ML; y += MT
    if side == "L":
        d.line((40, y, x, y), fill=RED, width=4); d.multiline_text((30, y - 12), text, font=f, fill="black", anchor="ld", spacing=4)
    elif side == "R":
        d.line((x, y, W - 40, y), fill=RED, width=4); d.multiline_text((W - 30, y - 12), text, font=f, fill="black", anchor="rd", spacing=4, align="right")
    else:
        d.line((x, y, x, MT + im.height + 80), fill=RED, width=4)
    d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=RED)
CAPS = getattr(nyak_terv, "CAPTIONS", None)
if CAPS:                                       # sajat feliratlista (pl. MPPT panel): (ref, pad, szoveg)
    for i, (ref, pn, text) in enumerate(CAPS):
        pc = PADS[(ref, pn)]; x, y = x0 + pc[0] * sx - crop[0] + ML, y0 + pc[1] * sy - crop[1] + MT
        if pc[1] < BOARD[1] / 2:                 # felso sorkapocs: felfele vonal, felirat folotte
            yb_ = MT - (40 if i % 2 == 0 else 120); d.line((x, y, x, yb_), fill=RED, width=4)
            d.multiline_text((x, yb_ - 8), text, font=f, fill="black", anchor="md", align="center", spacing=4)
        else:
            yb_ = MT + im.height + (40 if i % 2 == 0 else 120); d.line((x, y, x, yb_), fill=RED, width=4)
            d.multiline_text((x, yb_ + 8), text, font=f, fill="black", anchor="ma", align="center", spacing=4)
        d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=RED)
elif TERM:                                       # mind az also elen: lefele vonal, valtakozo magassagu felirat
    for i, (ref, text) in enumerate([("TP1", "NAPELEM +\n(GX12-től)"), ("TP2", "Waveshare\nSOLAR IN +"), ("TP5", "NTC"), ("TP6", "NTC"),
                                     ("TP3", "AKKU +"), ("TP4", "AKKU −\n/ GND")]):
        x, y = px(ref); x += ML; y += MT; yb_ = MT + im.height + (40 if i % 2 == 0 else 120)
        d.line((x, y, x, yb_), fill=RED, width=4); d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=RED)
        d.multiline_text((x, yb_ + 8), text, font=f, fill="black", anchor="ma", align="center", spacing=4)
else:
    line("TP1", "L", "NAPELEM +\n(a GX12-től)"); line("TP2", "L", "Waveshare\nSOLAR IN +")
    line("TP3", "R", "AKKU +\n(cellák +)"); line("TP4", "R", "AKKU − / GND")
    line("TP5", "B", ""); line("TP6", "B", "")
for h in [k for k in PARTS if k[0] == "H"]:
    x, y = px(h); d.text((x + ML, y + MT + 52), "M2.5", font=f, fill=(0, 0, 160), anchor="mm")
yb = MT + im.height + (250 if TERM else 110)
d.text((W / 2, yb), "NTC két lába (mindegy melyik melyik) — az NTC a cellára ragasztva", font=f, fill="black", anchor="mm")
d.multiline_text((W / 2, yb + 45), getattr(nyak_terv, "NOTE", "A napelem − NEM megy a panelre: közvetlenül a Waveshare GND-jére"), font=f, fill=DRED, anchor="ma", align="center", spacing=6)
c.save(os.path.join(D, "panel_bekotes.png")); print("kesz", W, H)
