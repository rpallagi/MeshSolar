"""Napelemes vezerlo v2 (2026-11-30) – a v1 (solarctl_design.py) javitasa a kulso review alapjan, MeshCore RAK 1 W repeaterhez.
Ugyanaz a koordinata-rendszer (mm, bal felso sarok, y lefele, sorkapcsok alul). Futtatas: PCB_DESIGN=solarctl_v2_design.
Valtozasok a v1-hez kepest (adatlapok: TI BQ24650 SLUSA75B, TI INA3221 SBOS576C, TI TPS61023 SLVSF14B, WCH CH224 V2.0,
TECH PUBLIC FS8205A, AOS AO3416, Diodes DMP2035U):
- napelem OVP 24.6 V -> 29.6 V (R13 51k / R14 4.7k; tureskkel 29.0..30.2 V): a Cellevia Voc 22.6 V, -0.40 %/C -> -20 C-on 26.7 V; a BQ24650 VCC 5..28 V (abs. max 33 V).
  Kioldaskor a panel uresjaratba megy (Voc), ez magaban tartja a kioldast – ezert a kuszob a hideg Voc folott van, nem kell kulon hiszterezis.
- INA3221 CH1: nincs napelem-soent (a 26 V-os bemenet 27 V-nal mar serulne); 4.7k/4.7k oszto a dioda utan (PVD/2 -> IN+1 = IN-1):
  CH1 feszultseg x2 = napelem fesz., arama 0. CH2 akku, CH3 fogyaszto: 20 mOhm soent (+-8.2 A, 2 mA felbontas).
  MeshCore build flag: -D TELEM_INA3221_SHUNT_VALUE=0.020
- LVD (TLV3011) az akkut meri a soentek elott (BATS) + 1 uF szuro (~0.7 s): adaskori feszultsegeses nem kapcsol le.
- Q6 AO3401A -> DMP2035U (max 45 mOhm @ -2.5 V).
- forditott akku ellen: Q7 AO3416 N-FET az akku minusz agaban (D = sorkapocs, S = BN, G = BATS 10k-n at; max 26 mOhm @ 2.5 V).
- BMS: 2 db FS8205A parhuzamosan -> 20..31 mOhm, a DW01A 150 mV-os tularama 4.8..7.5 A (v1: 2.4..3.8 A).
- USB-C: CH224A PD-kero 9 V-ot ker (CFG1 6.8k); nem-PD toltonel 5 V marad (mint v1). VBUS TVS SMF5.0A -> SMF12A.
- 5 V boost: TI layout-pelda szerint (tekercs az IC alatt, SW az IC teste alatt, kimeneti C a VOUT es GND laba mellett) + 470 uF puffer.
- TS szurokondenzator a NTC sorkapocsnal; 43 C-os felso hatar marad (Roland: a gyari 45 C-on belul jo).
- SHT40 a bal szelen, maras valasztja el a panel tobbi reszetol; tesztpontok az also oldalon; fiducial jelek; 0.2 mm alap hezag;
  GND kitoltes hoszigetelo kotessel (thermal relief); szitan az alkatresz-kontur es 1-es lab jelek."""
NAME = "solarctl_v2"
BOARD = (42.0, 95.0)
TY = BOARD[1] - 4.6
TB = ("TerminalBlock_Phoenix", "TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal")
HOLE = ("MountingHole", "MountingHole_2.7mm_M2.5", "M2.5", None)
R06 = ("Resistor_SMD", "R_0603_1608Metric"); C06 = ("Capacitor_SMD", "C_0603_1608Metric")
C08 = ("Capacitor_SMD", "C_0805_2012Metric"); C12 = ("Capacitor_SMD", "C_1206_3216Metric"); R12_ = ("Resistor_SMD", "R_1206_3216Metric")
SOT = ("Package_TO_SOT_SMD", "SOT-23"); SOT6 = ("Package_TO_SOT_SMD", "SOT-23-6")
SH = R12_ + ("20mR 1W 1%", "C2924508")
# koltsegcsokkentes (2026-11-30): ahol lehet, JLC basic alkatresz (nincs 3 $/fajta betoltesi dij); a kuszobok ujraszamolva:
#  akku 2.1*(1+49.9k/51k) = 4.155 V; MPPT 1.2*(1+510k/39k) = 16.9 V; 5 V: 0.595*(1+510k/68k) = 5.06 V;
#  LVD (TLV3011 REF 1.242 V, open-drain kimenet; 510k/300k, hiszterezis R22 100k + R23 2M, felhuzo R24 100k): 3.19 V alatt ki, 3.65 V felett vissza;
#   (10M helyett 2M: kevesbe erzekeny a parara / feluleti szivargasra; ara ~37 uA, amikor a fogyaszto be van kapcsolva)
#   kikapcsolt Q6 kapu-forras feszultseg -0.11 V (DMP2035U kuszob -0.4..-1.0 V) – a R23/R24 oszto miatt R24 << R23 kell (ChatGPT review, 2026-11-30)
#  NTC (Murata 100k B4250, 47k/220k, BQ24650 73.5/47.5/45 %): 2.5 C alatt nem tolt, 39 C felett nem indul, 42 C-on leall
TPF = ("TestPoint", "TestPoint_Pad_D1.0mm")
FID = ("Fiducial", "Fiducial_1mm_Mask2mm")
DX, DY = 1.0, 6.0
def m(x, y): return (x + DX, y + DY)
S = 12.0                                         # a v1 also resze (y > 45) ennyivel lejjebb kerult (hosszabb panel)
PARTS = {
    # --- MPPT blokk (valtozatlan, a bevalt nyomvonalakkal) ---
    "U1": ("Package_DFN_QFN", "Texas_RVA_VQFN-16-1EP_3.5x3.5mm_P0.5mm_EP2.14x2.14mm_ThermalVias", "BQ24650RVAR", "C53712", *m(12.0, 16.0), 0),
    "Q1": ("Package_SO", "SOIC-8_3.9x4.9mm_P1.27mm", "AO4882", "C477943", *m(12.0, 7.5), 90),
    "L1": ("Inductor_SMD", "L_Sunlord_SWPA6045S", "10uH SWPA6045S100MT", "C79272", *m(19.6, 5.0), 0),
    "RSR": R12_ + ("27mR 1%", "C246688", *m(25.4, 5.0), 0),
    "D2": ("Diode_SMD", "D_SOD-323", "1N5819WS", "C191023", *m(7.6, 12.4), 180),
    "C1": C12 + ("10uF 50V", "C13585", *m(7.2, 4.6), 90),
    "C2": C12 + ("10uF 50V", "C13585", *m(4.8, 4.6), 90),
    "C3": C12 + ("2.2uF 50V", "C50254", *m(2.0, 9.4), 90),
    "R5": R12_ + ("2.2R", "C17947", *m(2.0, 4.6), 90),
    "R6": R06 + ("10R", "C22859", *m(6.0, 16.4), 90),
    "C4": C08 + ("1uF 50V", "C28323", *m(8.0, 16.4), 90),
    "R1": R06 + ("510k", "C23192", *m(5.0, 21.0), 90),
    "R2": R06 + ("39k", "C23153", *m(6.6, 21.0), 270),
    "C5": C06 + ("1uF 50V", "C15849", *m(14.4, 20.2), 90),
    "C6": C06 + ("1uF 50V", "C15849", *m(16.0, 13.2), 90),
    "C7": C06 + ("100nF 50V", "C14663", *m(7.6, 10.4), 0),
    "R9": R06 + ("47k", "C25819", *m(10.4, 20.6), 0),
    "R10": R06 + ("220k", "C22961", *m(10.4, 22.4), 0),
    "R11": R06 + ("49.9k", "C23184", *m(16.6, 20.4), 90),
    "R12": R06 + ("51k", "C23196", *m(18.4, 20.4), 90),
    "C8": C08 + ("10uF 25V", "C15850", *m(29.6, 5.0), 90),
    "C9": C08 + ("10uF 25V", "C15850", *m(31.6, 5.0), 90),
    "C10": C06 + ("100nF 50V", "C14663", *m(22.0, 10.0), 0),
    "C11": C06 + ("100nF 50V", "C14663", *m(22.0, 11.8), 0),
    "C12": C06 + ("100nF 50V", "C14663", *m(25.4, 8.0), 0),
    "LED1": ("LED_SMD", "LED_0603_1608Metric", "red", "C2286", *m(24.0, 22.6), 0),
    "R7": R06 + ("2k", "C22975", *m(24.0, 20.8), 0),
    "LED2": ("LED_SMD", "LED_0603_1608Metric", "red", "C2286", *m(28.0, 22.6), 0),
    "R8": R06 + ("2k", "C22975", *m(28.0, 20.8), 0),
    # --- bemenet + tulfeszultseg-levalaszto (v1 helyen, S-sel lejjebb) ---
    "D4": ("Diode_SMD", "D_SMA", "SMAJ30A", "C113965", 2.6, 63.45 + S, 90),
    "D1": ("Diode_SMD", "D_SMA", "SS210", "C14996", 6.6, 63.45 + S, 270),
    "Q3": SOT + ("SI2309CDS", "C10493", 7.0, 54.35 + S, 0),
    "ZD1": ("Diode_SMD", "D_SOD-123", "BZT52C12", "C43491", 11.4, 51.1 + S, 0),
    "R17": R06 + ("100k", "C25803", 11.4, 48.24 + S, 0),
    "Q4": SOT + ("MMBT5401", "C8326", 11.4, 57.08 + S, 0),
    "R16": R06 + ("47k", "C25819", 14.2, 55.52 + S, 90),
    "R15": R06 + ("10k", "C25804", 14.2, 59.68 + S, 90),
    "U3": SOT + ("CJ431", "C3113", 11.4, 62.8 + S, 0),
    "R13": R06 + ("51k", "C23196", 10.0, 67.48 + S, 0),              # 2.5 * (1 + 51k / 4.7k) = 29.6 V (tureskkel 29.0..30.2 V)
    "R14": R06 + ("4.7k", "C23162", 13.0, 67.48 + S, 0),
    "R34": R06 + ("4.7k", "C23162", 3.4, 47.4, 90),                   # napelem-oszto az INA3221 CH1-hez (PVD / 2)
    "R35": R06 + ("4.7k", "C23162", 5.0, 47.4, 90),
    # --- akku: CH2 soent, biztositek, TVS, forditott-akku FET, DW01A + 2x FS8205A ---
    "RS2": SH + (16.6, 37.84, 270),
    "F1": ("Fuse", "Fuse_1206_3216Metric", "5A 0466005.NRHF", "C57525", 16.6, 44.08, 270),
    "D5": ("Diode_SMD", "D_SOD-123F", "SMF5.0A", "C193402", 19.8, 41.48, 270),
    "R18": R06 + ("100R", "C22775", 19.8, 46.68 + S, 0),
    "C13": C06 + ("100nF 50V", "C14663", 19.8, 49.02 + S, 0),
    "R19": R06 + ("1k", "C21190", 19.8, 51.36 + S, 0),
    "U2": SOT6 + ("DW01A", "C351410", 19.6, 66.6, 0),
    "Q5": SOT6 + ("FS8205A", "C2830320", 19.8, 70.2, 180),
    "Q8": SOT6 + ("FS8205A", "C2830320", 19.8, 73.6, 180),
    "LED3": ("LED_SMD", "LED_0603_1608Metric", "red (BAT REV)", "C2286", 20.8, 77.5, 270),
    "R32": R06 + ("1k", "C21190", 18.6, 77.5, 90),
    "Q7": SOT + ("AO3416", "C43307", 19.0, 81.2, 270),
    "R33": R06 + ("10k", "C25804", 16.0, 77.5, 90),
    "Q9": SOT + ("MMBT3904", "C20526", 14.6, 82.6, 0),               # forditott akku + bekapcsolt tolto: ha a Q7 drainje (akku -) a forras fole emelkedik, lezarja a Q7-et
    "R38": R06 + ("10k", "C25804", 17.9, 84.8, 0),
    "R39": R06 + ("100k", "C25803", 11.5, 82.6, 90),
    # --- fogyaszto: CH3 soent + alacsony fesz. lekapcsolas ---
    "RS3": SH + (23.4, 37.84, 270),
    "Q6": SOT + ("DMP2035U", "C110499", 23.4, 44.6, 270),
    "U5": SOT6 + ("TLV3011AIDBVR", "C2870632", 37.4, 41.22, 0),
    "R20": R06 + ("510k", "C23192", 37.4, 46.42, 0),
    "R21": R06 + ("300k", "C23024", 37.4, 48.76, 0),
    "C21": C06 + ("4.7uF 16V", "C19666", 40.2, 48.76, 90),
    "R22": R06 + ("100k", "C25803", 40.4, 38.1, 90),
    "R23": R06 + ("2M", "C22976", 35.0, 47.72, 90),
    "R24": R06 + ("100k", "C25803", 34.2, 38.1, 90),
    "C16": C06 + ("100nF 50V", "C14663", 40.4, 44.08, 90),
    # --- meres: INA3221 + SHT40 (bal szelen, maras mogott) + Qwiic ---
    "U4": ("Package_DFN_QFN", "QFN-16-1EP_4x4mm_P0.65mm_EP2.1x2.1mm", "INA3221AIRGVR", "C181255", 11.0, 41.22, 180),
    "C14": C06 + ("100nF 50V", "C14663", 14.6, 36.28, 90),
    "U6": ("Sensor_Humidity", "Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad", "SHT40-AD1B-R2", "C2909890", 1.9, 40.0, 270),
    "C15": C06 + ("100nF 50V", "C14663", 1.9, 42.9, 90),
    "J5": ("Connector_JST", "JST_SH_BM04B-SRSS-TB_1x04-1MP_P1.00mm_Vertical", "Qwiic JST-SH 4P", "C51940129", 6.6, 33.42, 0),
    "R25": R06 + ("4.7k", "C23162", 12.0, 31.08, 0),
    "R26": R06 + ("4.7k", "C23162", 12.0, 33.42, 0),
    # --- sorkapcsok ---
    "J1": TB + ("KF350-3.5-2P", "C474892", 8.5, TY, 0),
    "J2": TB + ("KF350-3.5-2P", "C474892", 15.5, TY, 0),
    "J4": TB + ("KF350-3.5-2P", "C474892", 22.5, TY, 0),
    "J3": TB + ("KF350-3.5-2P", "C474892", 29.5, TY, 0),
    "C22": C06 + ("100nF 50V", "C14663", 34.6, 81.4, 0),             # TS szuro a NTC sorkapocsnal
    "JP1": ("Connector_PinHeader_2.54mm", "PinHeader_1x04_P2.54mm_Vertical", "OUT select 1x4", "C2691448", 25.4, 72.6, 0),   # 2-3: akku (3.7 V); 1-2 + 3-4: 5 V (a boost csak ekkor megy)
    "R36": R06 + ("1M", "C22935", 29.2, 58.0, 180),                   # EN lehuzo: 3.7 V-os allasban a boost ki van kapcsolva (nem zavar, nem fogyaszt)
    "FB1": ("Inductor_SMD", "L_1206_3216Metric", "ferrite 30R@100MHz 6A PZ3216U300-6R0TF", "C316417", 22.4, 81.6, 270),   # OUT zavarszuro
    "C24": C08 + ("10uF 25V", "C15850", 25.6, 84.0, 270),
    "FB2": ("Inductor_SMD", "L_0603_1608Metric", "ferrite 120R@100MHz 2A BLM18PG121SN1D", "C14709", 4.6, 82.7, 270),   # napelem-bemenet zavarszuro
    "C25": C06 + ("100nF 50V", "C14663", 4.6, 80.0, 0),
    # --- USB-C: PD 9 V keres (CH224A) ---
    "J7": ("Connector_USB", "USB_C_Receptacle_HRO_TYPE-C-31-M-12", "TYPE-C-31-M-12", "C165948", 30.0, 3.6, 180),
    "D6": ("Diode_SMD", "D_SMA", "SS34", "C8678", 20.5, 5.2, 0),
    "D8": ("Diode_SMD", "D_SOD-123F", "SMF12A", "C123800", 38.4, 15.6, 90),
    "U8": ("Package_SO", "SSOP-10-1EP_3.9x4.9mm_P1mm_EP2.1x3.3mm", "CH224A", "C42459160", 37.6, 21.6, 0),
    "C23": C08 + ("1uF 50V", "C28323", 34.6, 17.2, 90),
    "R30": R06 + ("6.8k", "C23212", 37.6, 25.8, 0),                  # CFG1 -> GND: 9 V keres
    "D7": ("Diode_SMD", "D_SOD-123", "1N4148W", "C81598", 39.6, 10.2, 90),
    "R29": R06 + ("47k", "C25819", 15.2, 31.08, 0),
    # --- 5 V boost (TPS61023), TI layout-pelda szerint ---
    "U7": ("Package_TO_SOT_SMD", "SOT-563", "TPS61023DRLR", "C919459", 31.5, 63.0, 0),
    "L2": ("Inductor_SMD", "L_Sunlord_SWPA4030S", "1uH SWPA4030S1R0NT", "C42193", 30.0, 66.45, 180),
    "C17": C08 + ("10uF 25V", "C15850", 28.1, 63.0, 180),
    "C18": C08 + ("22uF 25V", "C45783", 33.9, 63.0, 270),
    "C19": C08 + ("22uF 25V", "C45783", 36.0, 63.0, 270),
    "C20": ("Capacitor_SMD", "CP_Elec_6.3x7.7", "470uF 10V", "C46550459", 35.6, 57.2, 0),
    "R27": R06 + ("510k", "C23192", 30.0, 59.6, 0),
    "R28": R06 + ("68k", "C23231", 30.0, 61.1, 180),
    "H1": HOLE + (3.5, 3.5, 0), "H2": HOLE + (BOARD[0] - 3.5, 3.5, 0),
    "H3": HOLE + (3.5, BOARD[1] - 3.5, 0), "H4": HOLE + (BOARD[0] - 3.5, BOARD[1] - 3.5, 0),
}
# tesztpontok az also oldalon (nincs beultetes): halozat -> hely
TP = {"PV": (2.6, 70.0), "VIN": (3.0, 24.0), "SYS": (20.0, 34.0), "BATS": (14.0, 46.0), "LS": (26.0, 41.0), "LOAD": (26.0, 58.0),
      "V5": (38.5, 66.5), "3V3": (4.0, 30.0), "MPPSET": (9.0, 30.0), "TS": (32.5, 80.0), "SDA": (14.6, 29.0), "SCL": (16.6, 29.0)}
TP_GND = [(39.0, 74.0), (8.0, 52.0)]
for i, (n, (x, y)) in enumerate(TP.items()): PARTS[f"TP{i + 1}"] = TPF + (n, None, x, y, 0)
for i, (x, y) in enumerate(TP_GND): PARTS[f"TP{len(TP) + i + 1}"] = TPF + ("GND", None, x, y, 0)
BOTTOM = {k for k in PARTS if k.startswith("TP")}
FIDS = [(10.0, 1.6), (40.6, 32.0), (1.6, 87.0)]
for i, (x, y) in enumerate(FIDS): PARTS[f"FID{i + 1}"] = FID + ("fiducial", None, x, y, 0)
SLOTS = [(3.3, 38.0, 4.3, 43.4)]                    # 1.0 mm szeles (JLC min. maras)                    # maras az SHT40 mellett (Edge.Cuts kivagas)
NETS = {
    "PVIN":   [("J1", "1"), ("FB2", "2")],
    "PV":     [("FB2", "1"), ("D4", "1"), ("D1", "2"), ("R1", "1"), ("C25", "1")],
    "PVD":    [("D1", "1"), ("Q3", "2"), ("ZD1", "1"), ("Q4", "2"), ("R16", "1"), ("R13", "1"), ("R34", "1")],
    "PVM":    [("R34", "2"), ("R35", "1"), ("U4", "12"), ("U4", "11")],
    "GATE":   [("Q3", "1"), ("ZD1", "2"), ("R17", "1"), ("Q4", "3")],
    "PNPB":   [("Q4", "1"), ("R16", "2"), ("R15", "1")],
    "TLK":    [("R15", "2"), ("U3", "2")],                         # CJ431 SOT-23: 1 REF, 2 K, 3 A (NEM a TI DBZ kiosztasa!)
    "TLREF":  [("U3", "1"), ("R13", "2"), ("R14", "1")],
    "VIN":    [("Q3", "3"), ("Q1", "7"), ("Q1", "8"), ("C1", "1"), ("C2", "1"), ("R5", "1"), ("R6", "1"), ("D6", "1")],
    "VBUS":   [("D6", "2"), ("J7", "A4"), ("J7", "B9"), ("J7", "A9"), ("J7", "B4"), ("D7", "2"), ("D8", "1"), ("U8", "1"), ("U8", "8"), ("C23", "1")],
    "UINJ":   [("D7", "1"), ("R29", "1")],
    "CC1":    [("J7", "A5"), ("U8", "7")],
    "CC2":    [("J7", "B5"), ("U8", "6")],
    "CFG1":   [("U8", "9"), ("R30", "1")],
    "DAMP":   [("R5", "2"), ("C3", "1")],
    "VCC":    [("R6", "2"), ("U1", "1"), ("C4", "1")],
    "MPPSET": [("R1", "2"), ("R2", "1"), ("U1", "2"), ("R29", "2")],
    "PH":     [("Q1", "1"), ("Q1", "5"), ("Q1", "6"), ("U1", "14"), ("L1", "1"), ("C7", "2")],
    "HIDRV":  [("U1", "15"), ("Q1", "2")],
    "LODRV":  [("U1", "13"), ("Q1", "4")],
    "BTST":   [("U1", "16"), ("D2", "1"), ("C7", "1")],
    "REGN":   [("U1", "12"), ("D2", "2"), ("C6", "1")],
    "SRP":    [("L1", "2"), ("RSR", "1"), ("U1", "10"), ("C10", "1"), ("C12", "1")],
    "SYS":    [("RSR", "2"), ("U1", "9"), ("C8", "1"), ("C9", "1"), ("C10", "2"), ("C11", "1"), ("R11", "1"),
               ("RS2", "1"), ("RS3", "1"), ("U4", "15"), ("U4", "2")],
    "VFB":    [("R11", "2"), ("R12", "1"), ("U1", "8")],
    "VREF":   [("U1", "6"), ("U1", "7"), ("C5", "1"), ("R9", "1"), ("R7", "1"), ("R8", "1")],
    "TS":     [("U1", "4"), ("R9", "2"), ("R10", "1"), ("J3", "1"), ("C22", "1")],
    "STAT1":  [("U1", "3"), ("LED1", "1")],
    "STAT2":  [("U1", "5"), ("LED2", "1")],
    "LED1A":  [("R7", "2"), ("LED1", "2")],
    "LED2A":  [("R8", "2"), ("LED2", "2")],
    "BATS":   [("RS2", "2"), ("U4", "14"), ("F1", "1"), ("D5", "1"), ("R18", "1"), ("R20", "1"), ("R33", "1")],
    "BAT":    [("F1", "2"), ("J2", "1"), ("R32", "2")],
    "BMSV":   [("R18", "2"), ("U2", "5"), ("C13", "1")],
    "BNEG":   [("J2", "2"), ("Q7", "3"), ("LED3", "2"), ("R38", "1")],
    "QRB":    [("R38", "2"), ("Q9", "1"), ("R39", "1")],                 # akku minusz a sorkapcson
    "QRG":    [("Q7", "1"), ("R33", "2"), ("Q9", "3")],
    "BN":     [("Q7", "2"), ("Q5", "1"), ("Q8", "1"), ("U2", "6"), ("C13", "2"), ("Q9", "2"), ("R39", "2")],
    "BREV":   [("LED3", "1"), ("R32", "1")],
    "OD":     [("U2", "1"), ("Q5", "6"), ("Q8", "6")],
    "OC":     [("U2", "3"), ("Q5", "4"), ("Q8", "4")],
    "VM":     [("U2", "2"), ("R19", "1")],
    "LS":     [("RS3", "2"), ("U4", "1"), ("Q6", "2"), ("U5", "6"), ("R24", "1"), ("C16", "1")],
    "LOAD":   [("Q6", "3"), ("JP1", "2"), ("L2", "2"), ("C17", "1"), ("U7", "3")],
    "EN5":    [("U7", "2"), ("R36", "1"), ("JP1", "1")],
    "BSW":    [("L2", "1"), ("U7", "5")],
    "V5":     [("C18", "1"), ("C19", "1"), ("C20", "1"), ("JP1", "4"), ("U7", "6"), ("R27", "1")],
    "OUT":    [("JP1", "3"), ("FB1", "1")],
    "OUTF":   [("FB1", "2"), ("J4", "1"), ("C24", "1")],
    "FB5":    [("U7", "1"), ("R27", "2"), ("R28", "1")],
    "LVDG":   [("Q6", "1"), ("U5", "1"), ("R24", "2"), ("R23", "1")],
    "LVDIN":  [("R20", "2"), ("R21", "1"), ("U5", "4"), ("C21", "1")],
    "LVDH":   [("U5", "3"), ("R22", "2"), ("R23", "2")],
    "LVREF":  [("U5", "5"), ("R22", "1")],
    "3V3":    [("J5", "2"), ("U4", "4"), ("U4", "16"), ("C14", "1"), ("U6", "3"), ("C15", "1"), ("R25", "1"), ("R26", "1")],
    "SDA":    [("J5", "3"), ("U4", "7"), ("U4", "5"), ("U6", "1"), ("R25", "2")],
    "SCL":    [("J5", "4"), ("U4", "6"), ("U6", "2"), ("R26", "2")],
    "GND":    [("J1", "2"), ("J3", "2"), ("J4", "2"), ("D8", "2"), ("J5", "1"), ("J7", "A1"), ("J7", "B12"), ("J7", "A12"), ("J7", "B1"), ("J7", "SH"),
               ("U8", "11"), ("C23", "2"), ("R30", "2"), ("U7", "4"), ("C17", "2"), ("C18", "2"), ("C19", "2"), ("C20", "2"), ("R28", "2"),
               ("D4", "2"), ("D5", "2"), ("R14", "2"), ("R17", "2"), ("U3", "3"), ("R35", "2"), ("C21", "2"), ("C22", "2"), ("R36", "2"), ("C24", "2"), ("C25", "2"),
               ("Q1", "3"), ("U1", "11"), ("U1", "17"), ("C1", "2"), ("C2", "2"), ("C3", "2"), ("C4", "2"), ("C5", "2"), ("C6", "2"),
               ("C8", "2"), ("C9", "2"), ("C11", "2"), ("C12", "2"), ("R2", "2"), ("R10", "2"), ("R12", "2"),
               ("Q5", "3"), ("Q8", "3"), ("R19", "2"), ("U5", "2"), ("R21", "2"), ("C16", "2"), ("U4", "3"), ("C14", "2"), ("U6", "4"), ("C15", "2")],
}
for i, n in enumerate(TP): NETS[n].append((f"TP{i + 1}", "1"))
for i in range(len(TP_GND)): NETS["GND"].append((f"TP{len(TP) + i + 1}", "1"))
W8, W10 = 0.8, 1.0
WIDTH = {n: W8 for n in ("PVIN", "PV", "PVD", "VIN", "PH", "SRP", "VBUS")}
WIDTH.update({n: W8 for n in ("SYS", "BATS", "BAT", "BNEG", "BN", "LS")})      # rovid akku-agak (a BMS oszlopban 1.0 mm nem fer el)
WIDTH.update({n: W10 for n in ("LOAD", "V5", "OUT", "OUTF")})
WIDTH.update({"HIDRV": 0.3, "LODRV": 0.3})
NECK_PADS = {("U7", "3"), ("U7", "6"), ("J7", "A4"), ("J7", "B9"), ("J7", "A9"), ("J7", "B4")}
DEFAULT_W, CLR, VIA_D, VIA_DRILL = 0.2, 0.2, 0.6, 0.3
TERM = True
TB_NO_CRTYD = True
SILK_KEEP = True                                  # alkatresz-kontur es 1-es lab jel a szitan (a v1 a Fab retegre tette)
SILK_SKIP = ("TerminalBlock", "USB_C")            # ezek szitaja a panel szelen tul lognak / egymasba ernek: v1 szerint Fab, a feliratok maradnak
THIN_PADS = {("R1", "1"), ("R6", "1"), ("R11", "1"), ("R18", "1"), ("R20", "1"), ("R24", "1"), ("C16", "1"), ("U5", "6"), ("U2", "6"),
             ("C13", "2"), ("ZD1", "1"), ("Q4", "2"), ("R16", "1"), ("R13", "1"), ("D5", "1"), ("R32", "2"), ("D8", "1"), ("R34", "1"),
             ("R33", "1"), ("U8", "1"), ("U8", "8"), ("C23", "1"), ("LED3", "2"), ("R27", "1"), ("C22", "1"), ("C25", "1"), ("C24", "1"), ("R38", "1"), ("Q9", "2"), ("R39", "2")}
THIN_PADS |= {(k, "1") for k in BOTTOM}
LABELS = [("J1", "1", "SOLAR", 1.75, -5.1, "C"), ("J1", "1", "+", 0, -3.8, "C"), ("J1", "2", "-", 0, -3.8, "C"),
          ("J2", "1", "BAT", 0, -5.1, "C"), ("J2", "1", "+", 0, -3.8, "C"), ("J2", "2", "-", 0, -3.8, "C"),
          ("J4", "1", "OUT", 0, -5.1, "C"), ("J4", "1", "+", 0, -3.8, "C"), ("J4", "2", "-", 0, -3.8, "C"),
          ("J3", "1", "NTC", 1.75, -5.1, "C"),
          ("JP1", "1", "5V", 1.7, 1.27, "L"), ("JP1", "2", "3.7V", 1.7, 1.27, "L"), ("JP1", "3", "5V", 1.7, 1.27, "L"),
          ("LED1", "1", "CHG", 0.8, 1.7, "C"), ("LED2", "1", "FULL", 0.8, 1.7, "C"),
          ("J5", "1", "I2C", -2.2, 0, "R")]
CAPTIONS = [("J1", "1", "NAPELEM +"), ("J1", "2", "NAPELEM −"), ("J2", "1", "AKKU +"), ("J2", "2", "AKKU −"),
            ("J4", "1", "RAK +"), ("J4", "2", "RAK −"), ("J3", "1", "NTC"), ("J3", "2", "NTC")]
TITLE = f"Napelemes vezérlő v2.2 – bekötés ({BOARD[0]:.0f} × {BOARD[1]:.0f} mm, M2.5 a sarkokban)"
NOTE = "Jumper: 2–3 = 3.7 V (akku) · 1–2 + 3–4 = 5 V · I2C Qwiic: GND 3V3 SDA SCL · USB-C (PD 9 V) töltés felül"
LOCAL_CLR = {"U7": 0.127, "J7": 0.15, "U4": 0.15}
DRC_CLR = 0.2
GRID = 0.05
NO_GND_VIA = [("U1", "11"), ("U6", "4")]
FIXED_TRACKS = [("GND", tuple(a + b for a, b in zip((13.75, 15.75), (DX, DY))), tuple(a + b for a, b in zip((12.9, 15.75), (DX, DY))), 0.2),
    # 5 V boost: TI pelda szerint kezzel (U7 @ 31.5, 63.0)
    ("BSW", (32.213, 63.0), (31.5, 63.0), 0.3), ("BSW", (31.5, 63.0), (31.5, 64.3), 0.3), ("BSW", (31.5, 64.3), (31.5, 66.0), 0.8),
    ("V5", (32.213, 62.45), (33.9, 62.45), 0.35), ("V5", (33.9, 62.05), (36.0, 62.05), 1.0), ("V5", (33.9, 62.05), (33.9, 57.6), 1.0),
    ("GND", (32.213, 63.6), (33.9, 63.6), 0.35), ("GND", (33.9, 63.95), (36.0, 63.95), 1.0),
    ("LOAD", (30.787, 63.5), (29.05, 63.5), 0.3), ("LOAD", (29.05, 63.3), (28.7, 64.4), 0.6), ("LOAD", (28.7, 64.4), (28.7, 65.0), 0.6),
    ("GND", (2.3, 40.92), (2.1, 41.9), 0.25),          # SHT40 GND -> C15 (a szenzor alatti tiltott teruleten kivul)
    ("LOAD", (23.4, 45.54), (23.4, 65.5), 1.0), ("LOAD", (23.4, 65.5), (24.35, 66.45), 1.0), ("LOAD", (24.35, 66.45), (28.5, 66.45), 1.0),   # gerinc: Q6 -> L2
    ("EN5", (30.787, 63.0), (30.0, 63.0), 0.2), ("EN5", (30.0, 63.0), (30.0, 58.2), 0.2),
    ("FB5", (30.787, 62.5), (30.8, 61.1), 0.2), ("FB5", (30.8, 61.1), (30.8, 59.6), 0.2)]
ZONE_FULL = False                                 # thermal relief a kitoltesben (sirkoves ellen)
THERMAL_GAP, SPOKE_W = 0.25, 0.35
# teljes kotes: hutofelulet / arnyekolas, es nehany kis pad, ahol a szomszedos utak miatt nem fer el 2 kullo (ezeknek sajat GND viajuk is van)
FULL_PADS = [("U1", "17"), ("U8", "11"), ("J7", "SH"), ("J7", "A12"), ("J7", "B1"), ("J5", "1"), ("C3", "2"), ("C5", "2"), ("C11", "2"), ("C12", "2"), ("R28", "2"), ("U6", "4")]
ROUTE_FIRST = ["SDA", "SCL", "SYS", "BATS", "LS", "BAT", "BNEG", "BN"]
STITCH = (3.0, 1.3, 4.0)                          # GND varrat-viak: a szel menten 3 mm-enkent (1.3 mm-re a szeltol), belul ~4 mm-es racs ahol szabad
PREROUTE = ("../sources/mppt_bq24650_v1_routes.json", (DX, DY),
            ["PH", "HIDRV", "LODRV", "BTST", "REGN", "SRP", "VFB", "VREF", "STAT1", "STAT2", "LED1A", "LED2A", "DAMP", "VCC", "MPPSET"])
