"""rev A (2026-12-10): INA3221 Kelvin-bekotes + bemeneti szuro, MPPT 6 V / 9 V atkotes huzalozasa a routes.json-ban.
Hasznalat: python3 pcb_build.py ../pcb ../pcb/routes.json  (padok az uj alkatreszekkel), majd  python3 rev_a_changes.py ../pcb  (egyszer fut le)."""
import sys
import local_route as LR
from local_route import F_, B_, I_, trk, rm_trk, rm_via, route
LR.load(sys.argv[1])
if not any(t["net"] == "I2P" for t in LR.S["J"]["tracks"]):
    # --- regi erzekelo vezetekek torlese
    rm_trk("SYS", F_, (16.0, 44.15), (13.8, 46.35), (13.8, 47.7), (13.5, 48.0), (12.8, 48.0)); rm_trk("SYS", F_, (13.65, 47.85), (13.75, 47.95), (13.8, 47.95))
    rm_trk("SYS", I_, (13.8, 47.95), (13.2, 48.55), (13.2, 49.25)); rm_trk("SYS", F_, (13.2, 49.25), (12.95, 49.25), (11.75, 50.45), (11.3, 50.45), (10.9, 50.05), (10.9, 50.0))
    rm_via("SYS", (13.8, 47.95)); rm_via("SYS", (13.2, 49.25))
    rm_trk("BATS", F_, (12.0, 52.2), (11.7, 51.9), (11.65, 51.9), (10.25, 50.5), (10.25, 50.0))
    rm_trk("BATS", F_, (17.2, 47.15), (17.2, 45.9), (18.05, 45.05), (18.05, 43.95))
    rm_trk("LS", F_, (21.4, 47.15), (21.4, 45.9), (20.85, 45.35), (20.85, 43.95))
    rm_trk("LS", F_, (21.0, 49.4), (20.35, 49.4), (19.55, 48.6))
    rm_trk("LS", F_, (19.55, 48.6), (12.8, 48.6))
    rm_trk("GND", F_, (12.45, 47.375), (13.2, 47.4)); rm_via("GND", (13.2, 47.4))
    trk("GND", F_, 0.2, (12.45, 47.375), (11.0, 47.375), (11.0, 48.2)); LR.via("GND", (11.0, 48.2), 0.5)
    rm_trk("SCL", F_, (9.35, 50.6), (10.2, 51.45)); rm_trk("SCL", F_, (10.2, 51.45), (10.2, 58.6))
    trk("SCL", F_, 0.2, (9.35, 50.6), (9.35, 51.3), (10.2, 52.15), (10.2, 58.6))
    # --- Kelvin-leagazas a sontok padjainak belso szelerol, a tok alatt
    trk("SYS", F_, 0.2, (16.4, 45.15), (16.4, 45.7), (14.81, 45.7)); trk("BATS", F_, 0.2, (16.4, 47.25), (16.4, 46.7), (14.81, 46.7))
    trk("SYS", F_, 0.2, (22.2, 45.15), (22.2, 45.7), (20.41, 45.7)); trk("LS", F_, 0.2, (22.2, 47.25), (22.2, 46.7), (20.41, 46.7))
    # --- szurt oldal: CH3 (akku, RS2) a chip jobb oldalan, vegig a felso retegen
    trk("I3P", F_, 0.2, (13.79, 45.85), (13.215, 45.85), (13.215, 47.7), (13.6, 47.84)); trk("I3P", F_, 0.2, (13.215, 47.7), (12.9, 48.025), (12.45, 48.025))
    trk("I3N", F_, 0.2, (13.9, 46.9), (14.22, 47.22), (14.22, 48.5), (13.88, 48.84), (13.6, 48.84), (13.2, 48.675), (12.45, 48.675))
    # --- CH2 (terheles, RS3): kondenzator a 14 / 15 labnal
    trk("I2N", F_, 0.2, (10.175, 49.9), (10.175, 50.9)); trk("I2P", F_, 0.2, (10.825, 49.9), (10.825, 50.35), (11.13, 50.65), (11.13, 50.9))
    route("I2P", (19.39, 45.7, F_), (11.13, 50.9, F_))
    route("I2N", (19.39, 46.7, F_), (10.17, 50.9, F_))
    # --- a torolt BATS / LS agak ujra (jelszintu agak az In2-n felfele)
    route("BATS", (18.05, 43.95, F_), (17.0, 47.9, F_))
    route("LS", (20.85, 43.95, I_), (21.6, 47.9, F_)); rm_via("LS", (20.85, 43.95))
    # --- MPPT atkotesek
    trk("PV", F_, 0.2, (6.6, 36.3), (6.1, 36.8), (6.1, 37.39)); trk("PV", F_, 0.2, (7.05, 36.3), (7.05, 37.39))
    rm_trk("RTCIN", F_, (8.5, 42.15), (8.1, 41.75), (8.1, 40.55), (4.6, 37.05), (3.95, 37.05)); rm_via("RTCIN", (8.5, 42.15)); rm_via("RTCIN", (3.95, 37.05))
    rm_via("GND", (5.713, 39.687))                                 # varrat-via (nem volt ra kotve semmi), az atkotes padja ala esne
    rm_trk("MPPSET", I_, (8.65, 35.15), (8.65, 35.7), (8.55, 35.8), (8.55, 37.7), (9.5, 38.65))
    trk("MPPSET", I_, 0.2, (8.65, 35.15), (8.65, 35.6), (8.95, 35.9), (8.95, 38.1), (9.5, 38.65))
    trk("MP6", F_, 0.2, (6.1, 38.41), (6.0, 38.7), (6.0, 39.15)); LR.via("MP6", (6.0, 39.15), 0.5); trk("MP6", B_, 0.3, (6.0, 39.15), (5.9, 38.6))
    trk("MP9", F_, 0.2, (7.05, 38.3), (7.9, 38.3), (8.2, 38.15)); LR.via("MP9", (8.2, 38.15), 0.5); trk("MP9", B_, 0.3, (8.2, 38.15), (8.5, 38.6))
    trk("MPPSET", B_, 0.3, (7.2, 38.3), (7.2, 36.6), (8.3, 35.5), (8.8, 35.2))
    route("RTCIN", (3.95, 37.05, B_), (8.5, 42.15, I_), margin=4.0)
# --- (2) WisBlock aljzatok: a RAK13302 adatlapja (VD) szerint a modul 3,3 V-ja a 6-os labon (3V3_S) jon, az 5-os NC; a kapcsolasi rajz szerint forditva.
#     Mindket lab a 3V3-ra kotve (az egyik a modulon ugyis NC). A mag aljzatan is: 6 = 3V3, 3 = GND (RAK: "don't leave it open").
if not LR.has_trk("3V3R", F_, (29.775, 92.0), (27.225, 92.0)):
    trk("3V3R", F_, 0.2, (29.775, 92.0), (27.225, 92.0)); trk("3V3C", F_, 0.2, (29.775, 75.0), (27.225, 75.0))
    trk("GND", F_, 0.2, (29.775, 74.6), (29.3, 74.6), (28.875, 74.076))
# --- (3) bevett gyakorlat szerinti kiegeszitesek (meshsolar_design.py, 2026-12-10 (6))
if not any(t["net"] == "CHGOFF" for t in LR.S["J"]["tracks"]):
    J = LR.S["J"]
    # R34 a PV-re: a PVD In2 ag (csak az R34-et taplalta) atnevezve, a felso vege a PV-re kotve
    rm_trk("PVD", I_, (7.45, 33.5), (7.45, 44.8)); rm_trk("PVD", F_, (7.15, 33.2), (7.45, 33.5)); rm_via("PVD", (7.45, 33.5))
    todo = [(7.45, 44.8)]; seen = []
    while todo:
        p = todo.pop()
        if any(LR.near(p, q) for q in seen): continue
        seen.append(p)
        for t in J["tracks"]:
            if t["net"] == "PVD" and (LR.near(t["a"], p) or LR.near(t["b"], p)): t["net"] = "PV"; todo += [tuple(t["a"]), tuple(t["b"])]
        for v in J["vias"]:
            if v["net"] == "PVD" and LR.near(v["p"], p): v["net"] = "PV"
    rm_trk("PVD", F_, (13.4, 13.7), (13.4, 13.85), (14.1, 14.55), (14.1, 15.8), (11.95, 17.95), (11.65, 17.95), (10.95, 18.65), (10.95, 22.05), (9.3, 23.7)); rm_trk("PVD", I_, (9.3, 23.7), (7.8, 25.2)); rm_trk("PVD", F_, (7.8, 25.2), (7.8, 28.7), (7.15, 29.35), (7.15, 33.2))
    rm_via("PVD", (9.3, 23.7)); rm_via("PVD", (7.8, 25.2))
    print("  R34 ag atnevezve PV-re,", len(seen), "csomopont")
    trk("PV", I_, 0.2, (6.15, 33.0), (7.45, 34.3), (7.45, 44.8)); LR.via("PV", (6.15, 33.0), 0.5)
    # C50 az MPPSET-en
    route("MPPSET", (10.57, 33.3, F_), (8.9, 33.3, F_)); route("GND", (11.53, 33.3, F_), None)
    # NTC kapocs: D9 + R52
    rm_trk("TSX", F_, (37.05, 60.9), (37.05, 51.85), (37.8, 51.1))
    route("TSXT", (32.5, 50.925, F_), (37.7, 51.3, F_)); route("TSXT", (32.4, 52.64, F_), (32.5, 50.925, F_))
    route("GND", (32.5, 51.575, F_), None); route("TSX", (32.4, 53.66, F_), (37.05, 60.9, F_))
    # mag aljzat 2-es lab
    rm_trk("GND", F_, (29.15, 73.6), (29.15, 73.53), (28.875, 74.076)); rm_trk("GND", F_, (29.775, 74.6), (29.3, 74.6), (28.875, 74.076)); rm_via("GND", (28.875, 74.076))
    trk("GND", F_, 0.3, (29.56, 73.2), (28.45, 73.2)); trk("GND", F_, 0.2, (29.775, 74.6), (27.225, 74.6)); trk("OUTF", F_, 0.2, (29.775, 74.2), (27.225, 74.2))
    # STAT tesztpontok
    route("STAT1", (12.3, 30.555, F_), (11.2, 31.2, B_)); 
    # a STAT2 (5-os lab) kivezetesehez a VREF ag atrakva: a 7-es labrol egyenesen le a viahoz, az R9 az In2-n at kapja
    rm_trk("VREF", F_, (13.75, 32.35), (13.75, 32.65), (11.9, 34.5)); rm_trk("VREF", F_, (13.15, 33.25), (14.1, 34.2))
    trk("VREF", F_, 0.2, (14.25, 32.35), (14.25, 34.05), (14.1, 34.2))
    route("STAT2", (13.25, 32.0, F_), (13.65, 32.5, B_))
    route("VREF", (11.575, 34.9, F_), (14.1, 34.2, I_))
    # Q10 / R49
    trk("CHGOFF", F_, 0.2, (22.975, 38.9), (22.91, 40.0))
    route("MPPSET", (21.825, 38.5, F_), (9.825, 39.2, F_))
    route("GND", (22.975, 38.1, F_), None); route("GND", (21.89, 40.0, F_), None)
    # kivezetes a mag aljzat 24-es labarol (IO7) a legyezo ket aga kozott, majd via
    trk("CHGOFF", F_, 0.2, (27.225, 78.6), (26.82, 78.6)); trk("CHGOFF", F_, 0.2, (26.82, 78.6), (26.02, 77.8)); trk("CHGOFF", F_, 0.2, (26.02, 77.8), (25.4, 77.8))
    LR.via("CHGOFF", (25.4, 77.8), 0.5)
    try: route("CHGOFF", (22.91, 40.0, F_), (25.4, 77.8, B_))
    except RuntimeError: route("CHGOFF", (22.91, 40.0, F_), (25.4, 77.8, I_))
LR.save()
