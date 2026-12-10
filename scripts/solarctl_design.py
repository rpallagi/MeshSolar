"""Napelemes vezerlo 1 cellas Li-ionhoz – a Waveshare Solar Power Manager (D) HELYETT (Roland, 2026-11-30): MPPT tolto + NTC + akkuvedelem
+ fogyaszto-lekapcsolas + INA3221 meres (napelem / akku / fogyaszto) + SHT40 (doboz hom./para) I2C-n (Qwiic) a RAK fele.
Koordinatak mm-ben, bal felso sarok (0,0), y lefele; a sorkapcsos (also, y = H) el a RAK fele nez. Futtatas: PCB_DESIGN=solarctl_design.
Napelem: Cellevia CL-SM10P (10 W, Vmp 18.2 V, Imp 0.55 A, Isc 0.59 A; Voc NINCS megadva, ~22 V feltetelezes).
Adatlapok: TI BQ24650 (SLUSA75B), AOS AO4882 (1 S2, 2 G2, 3 S1, 4 G1, 5-6 D1, 7-8 D2), TI INA3221 (SBOS576C; A0 -> SDA = 0x42 – a MeshCore ezt olvassa,
0.1 Ohm soentekkel), TI TL431 DBZ (1 K, 2 REF, 3 A), TI TLV3011 DBV (1 OUT, 2 V-, 3 IN+, 4 IN-, 5 REF, 6 V+), PUOLOP DW01A (1 OD, 2 VM, 3 OC, 4 TD,
5 VCC, 6 GND; 4.30 / 2.50 V, 150 mV), TECH PUBLIC FS8205A SOT-23-6 (1 S1, 2 D, 3 S2, 4 G2, 5 D, 6 G1), Sensirion SHT40 (1 SDA, 2 SCL, 3 VDD, 4 VSS).
Ertekek:
- bemenet: SMAJ30A (napelem oldalon, forditott napelemnel is vezet – Isc 0.59 A), SS36 (60 V, ejjel zar),
  tulfeszultseg-levalaszto: Q3 SI2309 (-60 V P-FET) kikapcsol, ha a napelem > 2.495 * (1 + 88.7k / 10k) = 24.6 V (TL431 + PNP);
  igy 30 V-on (es 60 V-ig) sem kap semmit a tolto es az INA3221 (26 V max). ZD1 12 V vedi a FET gate-jet.
- tolto: 1.48 A (RSR 27 mOhm: 40 mV / 27 mOhm) – az INA3221 0.1 Ohm-os csatornaja +-1.63 A-ig mer; akku 4.146 V; MPPT pont 16.55 V (R1/R2);
  NTC (Murata NXFT15WF104) 2.2..43 C (RT1 45.3k, RT2 210k)
- akkuvedelem: DW01A + FS8205A az akku minusz agaban (4.30 V / 2.50 V / ~3.5 A tularam / rovidzar), F1 5 A biztositek, SMF5.0A TVS
- fogyaszto: Q6 AO3401A, TLV3011 (sajat 1.242 V referencia): 3.20 V alatt lekapcsol, 3.54 V felett visszakapcsol
  (osztó 1.8M / 1.07M, hiszterezis REF-200k-IN+, OUT-4.7M-IN+, felhuzo 1M)
- INA3221: CH1 napelem (RS1 a tolto elott), CH2 akku (RS2; + = toltodik), CH3 fogyaszto (RS3) – mind 0.1 Ohm 1 W"""
NAME = "solarctl_v1"
BOARD = (42.0, 80.0)                            # Roland: lehet hosszabb (a doboz emelheto)
TY = BOARD[1] - 4.6
TB = ("TerminalBlock_Phoenix", "TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal")
HOLE = ("MountingHole", "MountingHole_2.7mm_M2.5", "M2.5", None)
R06 = ("Resistor_SMD", "R_0603_1608Metric"); C06 = ("Capacitor_SMD", "C_0603_1608Metric")
C08 = ("Capacitor_SMD", "C_0805_2012Metric"); C12 = ("Capacitor_SMD", "C_1206_3216Metric"); R12_ = ("Resistor_SMD", "R_1206_3216Metric")
SOT = ("Package_TO_SOT_SMD", "SOT-23"); SOT6 = ("Package_TO_SOT_SMD", "SOT-23-6")
SH = R12_ + ("100mR 1W 1%", "C2903496")
DX, DY = 1.0, 6.0                                 # az MPPT blokk (mppt_terv) eltolasa
def m(x, y): return (x + DX, y + DY)
# ref: (konyvtar, footprint, ertek, LCSC, x, y, forgatas)
PARTS = {
    # --- MPPT blokk (mppt_terv elhelyezese, eltolva) ---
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
    "R1": R06 + ("499k", "C26751", *m(5.0, 21.0), 90),
    "R2": R06 + ("39k", "C23153", *m(6.6, 21.0), 270),
    "C5": C06 + ("1uF", "C5673", *m(14.4, 20.2), 90),
    "C6": C06 + ("1uF", "C5673", *m(16.0, 13.2), 90),
    "C7": C06 + ("100nF 50V", "C14663", *m(7.6, 10.4), 0),
    "R9": R06 + ("45.3k", "C23058", *m(10.4, 20.6), 0),
    "R10": R06 + ("210k", "C22952", *m(10.4, 22.4), 0),
    "R11": R06 + ("301k", "C23026", *m(16.6, 20.4), 90),
    "R12": R06 + ("309k", "C23001", *m(18.4, 20.4), 90),
    "C8": C08 + ("10uF 25V", "C15850", *m(29.6, 5.0), 90),
    "C9": C08 + ("10uF 25V", "C15850", *m(31.6, 5.0), 90),
    "C10": C06 + ("100nF 50V", "C14663", *m(22.0, 10.0), 0),
    "C11": C06 + ("100nF 50V", "C14663", *m(22.0, 11.8), 0),
    "C12": C06 + ("100nF 50V", "C14663", *m(25.4, 8.0), 0),
    "LED1": ("LED_SMD", "LED_0603_1608Metric", "red", "C2286", *m(24.0, 22.6), 0),
    "R7": R06 + ("2k", "C22975", *m(24.0, 20.8), 0),
    "LED2": ("LED_SMD", "LED_0603_1608Metric", "red", "C2286", *m(28.0, 22.6), 0),
    "R8": R06 + ("2k", "C22975", *m(28.0, 20.8), 0),
    # --- bemenet + tulfeszultseg-levalaszto (bal also resz) ---
    "D4": ("Diode_SMD", "D_SMA", "SMAJ30A", "C113965", 2.6, 63.45, 90),
    "D1": ("Diode_SMD", "D_SMA", "SS36", "C16015", 6.6, 63.45, 270),
    "Q3": SOT + ("SI2309CDS", "C10493", 7.0, 54.35, 0),
    "ZD1": ("Diode_SMD", "D_SOD-123", "BZT52C12", "C43491", 11.4, 51.1, 0),
    "R17": R06 + ("100k", "C25803", 11.4, 48.24, 0),
    "Q4": SOT + ("MMBT3906", "C2143", 11.4, 57.08, 0),
    "R16": R06 + ("47k", "C25819", 14.2, 55.52, 90),
    "R15": R06 + ("10k", "C25804", 14.2, 59.68, 90),
    "U3": SOT + ("TL431AIDBZR", "C23892", 11.4, 62.8, 0),
    "R13": R06 + ("88.7k", "C23258", 10.0, 67.48, 0),
    "R14": R06 + ("10k", "C25804", 13.0, 67.48, 0),
    "RS1": SH + (3.4, 45.9, 90),
    # --- akku: CH2 soent, biztositek, TVS, DW01A + FS8205A ---
    "RS2": SH + (16.6, 37.84, 270),
    "F1": ("Fuse", "Fuse_1206_3216Metric", "5A 0466005.NRHF", "C57525", 16.6, 44.08, 270),
    "D5": ("Diode_SMD", "D_SOD-123F", "SMF5.0A", "C193402", 19.8, 41.48, 270),
    "R18": R06 + ("100R", "C22775", 19.8, 46.68, 0),
    "C13": C06 + ("100nF 50V", "C14663", 19.8, 49.02, 0),
    "U2": SOT6 + ("DW01A", "C351410", 19.6, 58.12, 0),
    "R19": R06 + ("1k", "C21190", 19.8, 51.36, 0),
    "Q5": SOT6 + ("FS8205A", "C2830320", 19.8, 67.48, 180),
    "LED3": ("LED_SMD", "LED_0603_1608Metric", "red (BAT REV)", "C2286", 20.8, 62.8, 270),   # forditva bekotott akkunal vilagit (Waveshare D / DFR0535 otlet)
    "R32": R06 + ("1k", "C21190", 18.6, 62.8, 90),
    # --- fogyaszto: CH3 soent + alacsony fesz. lekapcsolas ---
    "RS3": SH + (23.4, 37.84, 270),
    "Q6": SOT + ("AO3401A", "C15127", 23.4, 44.6, 270),
    "U5": SOT6 + ("TLV3011AIDBVR", "C2870632", 37.4, 41.22, 0),
    "R20": R06 + ("1.8M", "C13318", 37.4, 46.42, 0),
    "R21": R06 + ("1.07M", "C423006", 37.4, 48.76, 0),
    "R22": R06 + ("200k", "C25811", 40.4, 38.1, 90),
    "R23": R06 + ("4.7M", "C23163", 35.0, 47.72, 90),
    "R24": R06 + ("1M", "C22935", 34.2, 38.1, 90),
    "C16": C06 + ("100nF 50V", "C14663", 40.4, 44.08, 90),
    # --- meres: INA3221 + SHT40 + Qwiic ---
    "U4": ("Package_DFN_QFN", "QFN-16-1EP_4x4mm_P0.65mm_EP2.1x2.1mm", "INA3221AIRGVR", "C181255", 11.0, 41.22, 180),
    "C14": C06 + ("100nF 50V", "C14663", 14.6, 36.28, 90),
    "U6": ("Sensor_Humidity", "Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad", "SHT40-AD1B-R2", "C2909890", 38.4, 28.6, 0),
    "C15": C06 + ("100nF 50V", "C14663", 38.4, 31.86, 0),
    "J5": ("Connector_JST", "JST_SH_BM04B-SRSS-TB_1x04-1MP_P1.00mm_Vertical", "Qwiic JST-SH 4P", "C51940129", 6.6, 33.42, 0),
    "R25": R06 + ("4.7k", "C23162", 12.0, 31.08, 0),
    "R26": R06 + ("4.7k", "C23162", 12.0, 33.42, 0),
    # --- sorkapcsok egy sorban (KF350, egymashoz illesztve) a RAK feloli elen ---
    "J1": TB + ("KF350-3.5-2P", "C474892", 8.5, TY, 0),      # 1 = SOLAR +, 2 = SOLAR -
    "J2": TB + ("KF350-3.5-2P", "C474892", 15.5, TY, 0),     # 1 = BAT + (cella +), 2 = BAT - (cella -)
    "J4": TB + ("KF350-3.5-2P", "C474892", 22.5, TY, 0),     # 1 = OUT + (JP1: akku vagy 5 V), 2 = OUT -
    "J3": TB + ("KF350-3.5-2P", "C474892", 29.5, TY, 0),     # 1 = NTC (TS), 2 = NTC (GND)
    "JP1": ("Connector_PinHeader_2.54mm", "PinHeader_1x03_P2.54mm_Vertical", "OUT select 1x3", "C2937625", 25.4, 64.4, 0),   # 1-2: OUT = akku (3.7 V), 2-3: OUT = 5 V
    "D8": ("Diode_SMD", "D_SOD-123F", "SMF5.0A", "C193402", 38.4, 15.6, 90),          # USB VBUS ESD/TVS
    # --- USB-C 5 V tolto bemenet (a panel felso elen) ---
    "J7": ("Connector_USB", "USB_C_Receptacle_HRO_TYPE-C-31-M-12", "TYPE-C-31-M-12", "C165948", 30.0, 3.6, 180),
    "D6": ("Diode_SMD", "D_SMA", "SS34", "C8678", 20.5, 5.2, 0),
    "R30": R06 + ("5.1k", "C23186", 34.8, 11.6, 90),
    "R31": R06 + ("5.1k", "C23186", 36.4, 11.6, 90),
    "D7": ("Diode_SMD", "D_SOD-123", "1N4148W", "C81598", 39.6, 10.2, 90),
    "R29": R06 + ("47k", "C25819", 15.2, 31.08, 0),
    # --- 5 V boost (TPS61023) a fogyaszto-kapcsolo utan ---
    "U7": ("Package_TO_SOT_SMD", "SOT-563", "TPS61023DRLR", "C919459", 30.0, 56.95, 180),
    "L2": ("Inductor_SMD", "L_Sunlord_SWPA4030S", "1uH SWPA4030S1R0NT", "C42193", 30.0, 51.1, 0),
    "C17": C08 + ("10uF 25V", "C15850", 34.0, 55.78, 0),
    "C18": C08 + ("22uF 10V", "C29277", 30.4, 62.02, 180),
    "C19": C08 + ("22uF 10V", "C29277", 30.4, 64.88, 180),
    "R27": R06 + ("732k", "C23239", 34.2, 58.38, 0),
    "R28": R06 + ("100k", "C25803", 34.2, 60.72, 0),
    "H1": HOLE + (3.5, 3.5, 0), "H2": HOLE + (BOARD[0] - 3.5, 3.5, 0),
    "H3": HOLE + (3.5, BOARD[1] - 3.5, 0), "H4": HOLE + (BOARD[0] - 3.5, BOARD[1] - 3.5, 0),
}
NETS = {
    "PV":     [("J1", "1"), ("D4", "1"), ("D1", "2"), ("R1", "1")],
    "PVD":    [("D1", "1"), ("Q3", "2"), ("ZD1", "1"), ("Q4", "2"), ("R16", "1"), ("R13", "1")],
    "GATE":   [("Q3", "1"), ("ZD1", "2"), ("R17", "1"), ("Q4", "3")],
    "PNPB":   [("Q4", "1"), ("R16", "2"), ("R15", "1")],
    "TLK":    [("R15", "2"), ("U3", "1")],
    "TLREF":  [("U3", "2"), ("R13", "2"), ("R14", "1")],
    "VOVP":   [("Q3", "3"), ("RS1", "1"), ("U4", "12")],
    "VIN":    [("Q1", "7"), ("Q1", "8"), ("C1", "1"), ("C2", "1"), ("R5", "1"), ("R6", "1"), ("RS1", "2"), ("D6", "1"), ("U4", "11")],
    "VBUS":   [("D6", "2"), ("J7", "A4"), ("J7", "B9"), ("J7", "A9"), ("J7", "B4"), ("D7", "2"), ("D8", "1")],
    "UINJ":   [("D7", "1"), ("R29", "1")],
    "CC1":    [("J7", "A5"), ("R30", "1")],
    "CC2":    [("J7", "B5"), ("R31", "1")],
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
    "TS":     [("U1", "4"), ("R9", "2"), ("R10", "1"), ("J3", "1")],
    "STAT1":  [("U1", "3"), ("LED1", "1")],
    "STAT2":  [("U1", "5"), ("LED2", "1")],
    "LED1A":  [("R7", "2"), ("LED1", "2")],
    "LED2A":  [("R8", "2"), ("LED2", "2")],
    "BATS":   [("RS2", "2"), ("U4", "14"), ("F1", "1"), ("D5", "1"), ("R18", "1")],
    "BAT":    [("F1", "2"), ("J2", "1"), ("R32", "2")],
    "BMSV":   [("R18", "2"), ("U2", "5"), ("C13", "1")],
    "BN":     [("J2", "2"), ("Q5", "1"), ("U2", "6"), ("C13", "2"), ("LED3", "2")],
    "BREV":   [("LED3", "1"), ("R32", "1")],
    "OD":     [("U2", "1"), ("Q5", "6")],
    "OC":     [("U2", "3"), ("Q5", "4")],
    "VM":     [("U2", "2"), ("R19", "1")],
    "LS":     [("RS3", "2"), ("U4", "1"), ("Q6", "2"), ("U5", "6"), ("R20", "1"), ("R24", "1"), ("C16", "1")],
    "LOAD":   [("Q6", "3"), ("JP1", "1"), ("L2", "2"), ("C17", "1"), ("U7", "3"), ("U7", "2")],
    "BSW":    [("L2", "1"), ("U7", "5")],
    "V5":     [("C18", "1"), ("JP1", "3"), ("C19", "1"), ("C19", "1"), ("U7", "6"), ("R27", "1")],
    "OUT":    [("JP1", "2"), ("J4", "1")],
    "FB5":    [("U7", "1"), ("R27", "2"), ("R28", "1")],
    "LVDG":   [("Q6", "1"), ("U5", "1"), ("R24", "2"), ("R23", "1")],
    "LVDIN":  [("R20", "2"), ("R21", "1"), ("U5", "4")],
    "LVDH":   [("U5", "3"), ("R22", "2"), ("R23", "2")],
    "LVREF":  [("U5", "5"), ("R22", "1")],
    "3V3":    [("J5", "2"), ("U4", "4"), ("U4", "16"), ("C14", "1"), ("U6", "3"), ("C15", "1"), ("R25", "1"), ("R26", "1")],
    "SDA":    [("J5", "3"), ("U4", "7"), ("U4", "5"), ("U6", "1"), ("R25", "2")],
    "SCL":    [("J5", "4"), ("U4", "6"), ("U6", "2"), ("R26", "2")],
    "GND":    [("J1", "2"), ("J3", "2"), ("J4", "2"), ("D8", "2"), ("J5", "1"), ("J7", "A1"), ("J7", "B12"), ("J7", "A12"), ("J7", "B1"), ("J7", "SH"),
               ("R30", "2"), ("R31", "2"), ("U7", "4"), ("C17", "2"), ("C18", "2"), ("C19", "2"), ("R28", "2"), ("D4", "2"), ("D5", "2"), ("R14", "2"), ("R17", "2"), ("U3", "3"),
               ("Q1", "3"), ("U1", "11"), ("U1", "17"), ("C1", "2"), ("C2", "2"), ("C3", "2"), ("C4", "2"), ("C5", "2"), ("C6", "2"),
               ("C8", "2"), ("C9", "2"), ("C11", "2"), ("C12", "2"), ("R2", "2"), ("R10", "2"), ("R12", "2"),
               ("Q5", "3"), ("R19", "2"), ("U5", "2"), ("R21", "2"), ("C16", "2"), ("U4", "3"), ("C14", "2"), ("U6", "4"), ("C15", "2")],
}
P8 = 0.8
WIDTH = {n: P8 for n in ("PV", "PVD", "VOVP", "VIN", "PH", "SRP", "SYS", "BATS", "BAT", "BN", "LS", "LOAD", "BSW", "V5", "VBUS", "OUT")}
NECK_PADS = {("U7", "3"), ("U7", "5"), ("U7", "6"), ("J7", "A4"), ("J7", "B9"), ("J7", "A9"), ("J7", "B4")}
WIDTH.update({"HIDRV": 0.3, "LODRV": 0.3})
DEFAULT_W, CLR, VIA_D, VIA_DRILL = 0.2, 0.2, 0.6, 0.3
TERM = True
TB_NO_CRTYD = True
# aramot nem vivo labak a vastag halozatokon: ide vekony ag megy (viaval is)
THIN_PADS = {("R1", "1"), ("R6", "1"), ("R11", "1"), ("R18", "1"), ("R20", "1"), ("R24", "1"), ("C16", "1"), ("U5", "6"), ("U2", "6"),
             ("C13", "2"), ("ZD1", "1"), ("Q4", "2"), ("R16", "1"), ("R13", "1"), ("D5", "1"), ("R32", "2"), ("D8", "1")}
LABELS = [("J1", "1", "SOLAR", 1.75, -5.1, "C"), ("J1", "1", "+", 0, -3.8, "C"), ("J1", "2", "-", 0, -3.8, "C"),
          ("J2", "1", "BAT", 1.75, -5.1, "C"), ("J2", "1", "+", 0, -3.8, "C"), ("J2", "2", "-", 0, -3.8, "C"),
          ("J4", "1", "OUT", 0, -5.1, "C"), ("J4", "1", "+", 0, -3.8, "C"), ("J4", "2", "-", 0, -3.8, "C"),
          ("J3", "1", "NTC", 1.75, -5.1, "C"),
          ("JP1", "1", "3.7V", 0, -1.9, "C"), ("JP1", "3", "5V", 1.7, 0, "L"),
          ("LED1", "1", "CHG", 0, 1.3, "C"), ("LED2", "1", "FULL", 0, 1.3, "C"),
          ("J5", "1", "I2C", -2.2, 0, "R")]
CAPTIONS = [("J1", "1", "NAPELEM +"), ("J1", "2", "NAPELEM −"), ("J2", "1", "AKKU +"), ("J2", "2", "AKKU −"),
            ("J4", "1", "RAK +"), ("J4", "2", "RAK −"), ("J3", "1", "NTC"), ("J3", "2", "NTC")]
TITLE = f"Napelemes vezérlő v1 – bekötés ({BOARD[0]:.0f} × {BOARD[1]:.0f} mm, M2.5 a sarkokban)"
NOTE = "Jumper (OUT): felül = 3.7 V (akku), alul = 5 V · I2C Qwiic: GND 3V3 SDA SCL · USB-C 5 V töltés felül"
LOCAL_CLR = {"U7": 0.127, "J7": 0.15, "U4": 0.15}                         # SOT-563: a labak kozt 0.15 mm (JLC min. 0.1)
DRC_CLR = 0.127                                 # gyartasi minimum hezag (SOT-563 labai 0.15 mm-re vannak); az utvalaszto 0.2-vel dolgozik
GRID = 0.05
NO_GND_VIA = [("U1", "11"), ("U6", "4")]           # U6: a GND-t a felso kitoltes eri el (a szenzor alatt tiltott terulet)
FIXED_TRACKS = [("GND", tuple(a + b for a, b in zip((13.75, 15.75), (DX, DY))), tuple(a + b for a, b in zip((12.9, 15.75), (DX, DY))), 0.2)]
ZONE_FULL = True
ROUTE_FIRST = ["SDA", "SCL", "SYS", "BATS"]           # az INA3221 labai elobb
# az MPPT blokk belso bekotesei a bevalt mppt_bq24650 v1 panelrol (eltolva)
PREROUTE = ("../sources/mppt_bq24650_v1_routes.json", (DX, DY),
            ["PH", "HIDRV", "LODRV", "BTST", "REGN", "SRP", "VFB", "VREF", "STAT1", "STAT2", "LED1A", "LED2A", "DAMP", "VCC", "MPPSET"])
