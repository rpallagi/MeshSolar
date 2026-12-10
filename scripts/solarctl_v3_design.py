"""Napelemes vezerlo v3 (2026-12-01) – a v2.2 kisebb, 4 retegu valtozata (42 x 95 -> 42 x 64 mm), MeshCore RAK 1 W repeaterhez.
Roland kerese / megbeszelt pontok (2026-12-01):
- 4 reteg: F.Cu alkatresz + ut, In1 tiszta GND sik (a kapcsolo hurkok visszaarama kozvetlenul alattuk), In2 ut + GND kitoltes, B.Cu ut + GND;
  minden alkatresz felul (olcso egyoldalas JLC beultetes), alul csak tesztpontok. A teljesitmenyag csak kulso (1 oz) retegen fut.
- kisebb csavaros sorkapocs: Cixi Kefa KF128-2.54-2P (C474920, 6 A, 18..26 AWG), sajat labnyom: ../sources/KF128.pretty
- a napelem sorkapocs a felso elen (az USB-C mellett): bemenetek felul, kimenetek (akku, RAK, NTC) alul – a zajos napelem-kabel nem fut a RAK kabel mellett,
  es a bemenet -> tulfeszultseg-levalaszto -> tolto ut rovid.
- kimenet-valaszto: 2x3 tuskesor, mindig 2 jumper: mindketto BALRA = 3.7 V (akku), mindketto JOBBRA = 5 V (boost bekapcsolva).
  felso sor (2, 4, 6) = nc, EN5, LOAD; also sor (1, 3, 5) = LOAD, OUT, V5 (az 1 mm-es OUT ut igy lefele szabadon kijut a szurohoz).
- INA3221 (0x42) es SHT40 marad; ZephCore beallitas: ../firmware/zephcore/ina3221_solar_mppt.overlay
- minden mas alkatresz es ertek a v2.2 szerint (solarctl_v2_design.py, ott a reszletes indoklas)."""
import os
NAME = "solarctl_v3"
BOARD = (42.0, 70.2)
COPPER_LAYERS, ROUTE_LAYERS = 4, 3
SHIELD_LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sources", "Shield")
KF128_LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sources", "KF128")
HOLE = ("MountingHole", "MountingHole_2.7mm_M2.5", "M2.5", None)
TPF = ("TestPoint", "TestPoint_Pad_D1.0mm")
FID = ("Fiducial", "Fiducial_1mm_Mask2mm")
DX, DY = 2.0, 14.3                               # MPPT blokk eltolasa a v1 koordinatakhoz kepest (bevalt nyomvonalak)
def m(x, y): return (x + DX, y + DY)
BX, BY = 35.0, 53.95                              # 5 V boost blokk: U7 helye (a v2 TI-pelda szerinti csoport egyben athelyezve)
def b(x, y): return (round(x + BX, 3), round(y + BY, 3))
PARTS = {
    "U1": ('Package_DFN_QFN', 'Texas_RVA_VQFN-16-1EP_3.5x3.5mm_P0.5mm_EP2.14x2.14mm_ThermalVias', 'BQ24650RVAR', 'C53712', *m(12.0, 16.0), 0),
    "Q1": ('Package_SO', 'SOIC-8_3.9x4.9mm_P1.27mm', 'AO4882', 'C477943', *m(12.0, 7.5), 90),
    "L1": ('Inductor_SMD', 'L_Sunlord_SWPA6045S', '10uH SWPA6045S100MT', 'C79272', *m(19.6, 5.0), 0),
    "RSR": ('Resistor_SMD', 'R_1206_3216Metric', '27mR 1%', 'C246688', *m(25.4, 5.0), 0),
    "D2": ('Diode_SMD', 'D_SOD-323', '1N5819WS', 'C191023', *m(7.6, 12.4), 180),
    "C1": ('Capacitor_SMD', 'C_1206_3216Metric', '10uF 50V', 'C13585', *m(7.2, 4.6), 90),
    "C2": ('Capacitor_SMD', 'C_1206_3216Metric', '10uF 50V', 'C13585', *m(4.8, 4.6), 90),
    "C3": ('Capacitor_SMD', 'C_1206_3216Metric', '2.2uF 50V', 'C50254', 1.9, 23.6, 90),
    "R5": ('Resistor_SMD', 'R_1206_3216Metric', '2.2R', 'C17947', 1.9, 18.6, 90),
    "R6": ('Resistor_SMD', 'R_0603_1608Metric', '10R', 'C22859', *m(6.0, 16.4), 90),
    "C4": ('Capacitor_SMD', 'C_0805_2012Metric', '1uF 50V', 'C28323', *m(8.0, 16.4), 90),
    "R1": ('Resistor_SMD', 'R_0603_1608Metric', '510k', 'C23192', *m(5.0, 21.0), 90),
    "R2": ('Resistor_SMD', 'R_0603_1608Metric', '39k', 'C23153', *m(6.6, 21.0), 270),
    "C5": ('Capacitor_SMD', 'C_0603_1608Metric', '1uF 50V', 'C15849', *m(14.4, 20.2), 90),
    "C6": ('Capacitor_SMD', 'C_0603_1608Metric', '1uF 50V', 'C15849', *m(16.0, 13.2), 90),
    "C7": ('Capacitor_SMD', 'C_0603_1608Metric', '100nF 50V', 'C14663', *m(7.6, 10.4), 0),
    "R9": ('Resistor_SMD', 'R_0603_1608Metric', '47k', 'C25819', *m(10.4, 20.6), 0),
    "R10": ('Resistor_SMD', 'R_0603_1608Metric', '220k', 'C22961', *m(10.4, 22.4), 0),
    "R11": ('Resistor_SMD', 'R_0603_1608Metric', '49.9k', 'C23184', *m(16.6, 20.4), 90),
    "R12": ('Resistor_SMD', 'R_0603_1608Metric', '51k', 'C23196', *m(18.4, 20.4), 90),
    "C8": ('Capacitor_SMD', 'C_0805_2012Metric', '10uF 25V', 'C15850', 33.0, 16.8, 90),
    "C9": ('Capacitor_SMD', 'C_0805_2012Metric', '10uF 25V', 'C15850', 35.2, 16.8, 90),
    "C10": ('Capacitor_SMD', 'C_0603_1608Metric', '100nF 50V', 'C14663', *m(22.0, 10.0), 0),
    "C11": ('Capacitor_SMD', 'C_0603_1608Metric', '100nF 50V', 'C14663', *m(22.0, 11.8), 0),
    "C12": ('Capacitor_SMD', 'C_0603_1608Metric', '100nF 50V', 'C14663', *m(25.4, 8.0), 0),
    "LED1": ('LED_SMD', 'LED_0603_1608Metric', 'red', 'C2286', 36.6, 35.2, 0),
    "R7": ('Resistor_SMD', 'R_0603_1608Metric', '2k', 'C22975', 33.4, 35.2, 0),
    "LED2": ('LED_SMD', 'LED_0603_1608Metric', 'red', 'C2286', 36.6, 37.8, 0),
    "R8": ('Resistor_SMD', 'R_0603_1608Metric', '2k', 'C22975', 33.4, 37.8, 0),
    "D4": ('Diode_SMD', 'D_SMA', 'SMAJ30A', 'C113965', 10.0, 8.8, 0),
    "D1": ('Diode_SMD', 'D_SMA', 'SS210', 'C14996', 10.0, 12.42, 0),
    "Q3": ('Package_TO_SOT_SMD', 'SOT-23', 'SI2309CDS', 'C10493', 3.6, 10.0, 0),
    "ZD1": ('Diode_SMD', 'D_SOD-123', 'BZT52C12', 'C43491', 16.6, 8.2, 0),
    "R17": ('Resistor_SMD', 'R_0603_1608Metric', '100k', 'C25803', 22.7, 8.0, 0),
    "Q4": ('Package_TO_SOT_SMD', 'SOT-23', 'MMBT5401', 'C8326', 15.58, 11.6, 0),
    "R16": ('Resistor_SMD', 'R_0603_1608Metric', '47k', 'C25819', 22.7, 9.6, 0),
    "R15": ('Resistor_SMD', 'R_0603_1608Metric', '10k', 'C25804', 23.07, 11.2, 0),
    "U3": ('Package_TO_SOT_SMD', 'SOT-23', 'CJ431', 'C3113', 19.53, 11.6, 0),
    "R13": ('Resistor_SMD', 'R_0603_1608Metric', '51k', 'C23196', 19.4, 1.9, 0),
    "R14": ('Resistor_SMD', 'R_0603_1608Metric', '4.7k', 'C23162', 22.6, 1.9, 0),
    "R34": ('Resistor_SMD', 'R_0603_1608Metric', '4.7k', 'C23162', 7.8, 51.6, 0),
    "R35": ('Resistor_SMD', 'R_0603_1608Metric', '4.7k', 'C23162', 7.8, 53.4, 0),
    "RS2": ('Resistor_SMD', 'R_1206_3216Metric', '20mR 1W 1%', 'C2924508', 16.4, 46.2, 270),
    "F1": ('Fuse', 'Fuse_1206_3216Metric', '5A 0466005.NRHF', 'C57525', 16.4, 51.0, 270),
    "D5": ('Diode_SMD', 'D_SOD-123F', 'SMF5.0A', 'C193402', 18.9, 51.0, 270),
    "R18": ('Resistor_SMD', 'R_0603_1608Metric', '100R', 'C22775', 12.0, 54.4, 0),
    "C13": ('Capacitor_SMD', 'C_0603_1608Metric', '100nF 50V', 'C14663', 12.0, 56.2, 0),
    "R19": ('Resistor_SMD', 'R_0603_1608Metric', '1k', 'C21190', 11.8, 58.0, 0),
    "U2": ('Package_TO_SOT_SMD', 'SOT-23-6', 'DW01A', 'C351410', 17.6, 55.8, 0),
    "Q5": ('Package_TO_SOT_SMD', 'SOT-23-6', 'FS8205A', 'C2830320', 15.6, 59.6, 180),
    "Q8": ('Package_TO_SOT_SMD', 'SOT-23-6', 'FS8205A', 'C2830320', 19.8, 59.6, 180),
    "LED3": ('LED_SMD', 'LED_0603_1608Metric', 'red (BAT REV)', 'C2286', 8.2, 65.2, 90),
    "R32": ('Resistor_SMD', 'R_0603_1608Metric', '1k', 'C21190', 8.15, 68.0, 0),
    "Q7": ('Package_TO_SOT_SMD', 'SOT-23', 'AO3416', 'C43307', 10.4, 61.5, 270),
    "R33": ('Resistor_SMD', 'R_0603_1608Metric', '10k', 'C25804', 8.2, 55.2, 0),
    "Q9": ('Package_TO_SOT_SMD', 'SOT-23', 'MMBT3904', 'C20526', 5.6, 61.8, 0),
    "R38": ('Resistor_SMD', 'R_0603_1608Metric', '10k', 'C25804', 8.2, 58.7, 0),
    "R39": ('Resistor_SMD', 'R_0603_1608Metric', '100k', 'C25803', 8.2, 57.0, 0),
    "RS3": ('Resistor_SMD', 'R_1206_3216Metric', '20mR 1W 1%', 'C2924508', 22.2, 46.2, 270),
    "Q6": ('Package_TO_SOT_SMD', 'SOT-23', 'DMP2035U', 'C110499', 22.2, 51.0, 270),
    "U5": ('Package_TO_SOT_SMD', 'SOT-23-6', 'TLV3011AIDBVR', 'C2870632', 25.8, 31.6, 0),
    "R20": ('Resistor_SMD', 'R_0603_1608Metric', '510k', 'C23192', 23.4, 28.6, 0),
    "R21": ('Resistor_SMD', 'R_0603_1608Metric', '300k', 'C23024', 27.4, 28.6, 0),
    "C21": ('Capacitor_SMD', 'C_0603_1608Metric', '4.7uF 16V', 'C19666', 23.4, 34.8, 0),
    "R22": ('Resistor_SMD', 'R_0603_1608Metric', '100k', 'C25803', 27.4, 34.8, 0),
    "R23": ('Resistor_SMD', 'R_0603_1608Metric', '2M', 'C22976', 23.4, 36.6, 0),
    "R24": ('Resistor_SMD', 'R_0603_1608Metric', '100k', 'C25803', 24.6, 54.6, 90),
    "C16": ('Capacitor_SMD', 'C_0603_1608Metric', '100nF 50V', 'C14663', 22.6, 31.6, 90),
    "U4": ('Package_DFN_QFN', 'QFN-16-1EP_4x4mm_P0.65mm_EP2.1x2.1mm', 'INA3221AIRGVR', 'C181255', 10.5, 47.7, 180),
    "C14": ('Capacitor_SMD', 'C_0603_1608Metric', '100nF 50V', 'C14663', 14.0, 43.6, 90),
    "U6": ('Sensor_Humidity', 'Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad', 'SHT40-AD1B-R2', 'C2909890', 1.9, 47.2, 270),
    "C15": ('Capacitor_SMD', 'C_0603_1608Metric', '100nF 50V', 'C14663', 1.9, 50.1, 90),
    "J5": ('Connector_JST', 'JST_SH_BM04B-SRSS-TB_1x04-1MP_P1.00mm_Vertical', 'I2C JST-SH 4P (RAK J12 order, NOT Qwiic)', 'C51940129', 3.2, 55.7, 90),
    "R25": ('Resistor_SMD', 'R_0603_1608Metric', '4.7k', 'C23162', 13.0, 39.2, 0),
    "R26": ('Resistor_SMD', 'R_0603_1608Metric', '4.7k', 'C23162', 16.6, 39.2, 0),
    "J1": (KF128_LIB, 'KF128-2.54-2P', 'KF128-2.54-2P', 'C474920', 8.9, 3.45, 0),
    "J2": (KF128_LIB, 'KF128-2.54-2P', 'KF128-2.54-2P', 'C474920', 14.0, 66.75, 180),
    "J4": (KF128_LIB, 'KF128-2.54-2P', 'KF128-2.54-2P', 'C474920', 20.0, 66.75, 180),
    "J8": ('Connector_PinHeader_2.54mm', 'PinHeader_1x04_P2.54mm_Vertical', 'I2C to RAK J12 (solder pads)', None, 40.0, 40.4, 0),   # Inhero-otlet: forrpontsor a RAK19007 J12 sorrendjeben (3V3 GND SCL SDA), nem ultetett
    "RT1": ('Resistor_SMD', 'R_0603_1608Metric', 'NTC 100k B4250', 'C22682', 28.6, 55.1, 90),       # belso NTC (NCP18WF104J03RB), csak JP2 zarasaval
    "JP2": ('Jumper', 'SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm', 'onboard NTC (close)', None, 29.6, 51.6, 0),
    # --- RTC (Roland 2026-12-01): RV-3028 az akkurol (XC6206 LDO, ~1 uA), tartalek 100 uF a VBACKUP-on akkucserehez.
    # A MeshCore / ZephCore DSM + csepptoltest ir a 0x37-be (kondenzatoros tartalek, mint a RAK12002) -> elem / akku NEM mehet a VBACKUP-ra.
    "U9": ('Package_SON', 'MicroCrystal_C7_SON-8_1.5x3.2mm_P0.9mm', 'RV-3028-C7 RTC', 'C3019759', 2.2, 40.6, 0),
    "U10": ('Package_TO_SOT_SMD', 'SOT-23', 'XC6206P332MR-G 3.3V LDO', 'C5446', 2.2, 33.55, 90),
    "R41": ('Resistor_SMD', 'R_0603_1608Metric', '1k', 'C21190', 12.3, 52.0, 90),
    "C26": ('Capacitor_SMD', 'C_0603_1608Metric', '1uF 50V', 'C15849', 2.2, 36.3, 0),
    "C27": ('Capacitor_SMD', 'C_0603_1608Metric', '1uF 50V', 'C15849', 2.2, 37.85, 0),
    "C29": ('Capacitor_SMD', 'C_0603_1608Metric', '100nF 50V', 'C14663', 2.2, 43.35, 0),
    "C30": ('Capacitor_SMD', 'C_1206_3216Metric', '100uF 6.3V', 'C15008', 2.2, 28.7, 90),
    "J3": (KF128_LIB, 'KF128-2.54-2P', 'KF128-2.54-2P', 'C474920', 26.0, 66.75, 180),
    "C22": ('Capacitor_SMD', 'C_0603_1608Metric', '100nF 50V', 'C14663', 27.6, 58.2, 90),
    "JP1": ('Connector_PinHeader_2.54mm', 'PinHeader_2x03_P2.54mm_Vertical', 'OUT select 2x3', 'C65114', 25.86, 47.17, 90),
    "R36": ('Resistor_SMD', 'R_0603_1608Metric', '1M', 'C22935', 33.6, 48.1, 90),
    "FB1": ('Inductor_SMD', 'L_1206_3216Metric', 'ferrite 30R@100MHz 6A PZ3216U300-6R0TF', 'C316417', 23.16, 60.8, 270),
    "C24": ('Capacitor_SMD', 'C_1206_3216Metric', '100uF 6.3V', 'C15008', 25.6, 61.0, 90),     # v3.1 (Gemini review): 10 -> 100 uF a RAK fele (adaskori tuskek); 5 V-on is 6.3 V alatt
    "FB2": ('Inductor_SMD', 'L_0603_1608Metric', 'ferrite 120R@100MHz 2A BLM18PG121SN1D', 'C14709', 14.0, 2.4, 90),
    "C25": ('Capacitor_SMD', 'C_0603_1608Metric', '100nF 50V', 'C14663', 16.0, 2.4, 90),
    "J7": ('Connector_USB', 'USB_C_Receptacle_HRO_TYPE-C-31-M-12', 'TYPE-C-31-M-12', 'C165948', 30.0, 3.6, 180),
    "D6": ('Diode_SMD', 'D_SMA', 'SS34', 'C8678', 20.5, 5.2, 0),
    "D8": ('Diode_SMD', 'D_SOD-123F', 'SMF12A', 'C123800', 38.15, 8.1, 0),
    "U8": ('Package_SO', 'SSOP-10-1EP_3.9x4.9mm_P1mm_EP2.1x3.3mm', 'CH224A', 'C42459160', 37.6, 27.6, 0),
    "C23": ('Capacitor_SMD', 'C_0805_2012Metric', '1uF 50V', 'C28323', 34.6, 23.2, 90),
    "R30": ('Resistor_SMD', 'R_0603_1608Metric', '6.8k', 'C23212', 37.6, 31.8, 0),
    "D7": ('Diode_SMD', 'D_SOD-123', '1N4148W', 'C81598', 39.6, 16.2, 90),
    "R29": ('Resistor_SMD', 'R_0603_1608Metric', '47k', 'C25819', 9.0, 39.2, 0),
    "U7": ('Package_TO_SOT_SMD', 'SOT-563', 'TPS61023DRLR', 'C919459', *b(0.0, 0.0), 0),
    "L2": ('Inductor_SMD', 'L_Sunlord_SWPA4030S', '1uH SWPA4030S1R0NT', 'C42193', *b(-1.5, 3.45), 180),
    "C17": ('Capacitor_SMD', 'C_0805_2012Metric', '10uF 25V', 'C15850', *b(-3.4, 0.0), 180),
    "C18": ('Capacitor_SMD', 'C_0805_2012Metric', '22uF 25V', 'C45783', *b(2.4, 0.0), 270),
    "C19": ('Capacitor_SMD', 'C_0805_2012Metric', '22uF 25V', 'C45783', *b(4.5, 0.0), 270),
    "C20": ('Capacitor_SMD', 'CP_Elec_6.3x7.7', '470uF 10V', 'C46550459', 31.6, 64.45, 90),
    "R27": ('Resistor_SMD', 'R_0603_1608Metric', '510k', 'C23192', *b(-1.5, -3.4), 0),
    "R28": ('Resistor_SMD', 'R_0603_1608Metric', '68k', 'C23231', *b(-1.5, -1.9), 180),

    # --- arnyekolo sapka a tolto teljesitmeny-resze folott (TE 2118708-2, 1 darabos, 26.21 x 26.21 x 5.08 mm, beforrasztva) ---
    "SH1": (SHIELD_LIB, "TE_2118708_Shield_26.21x26.21mm", "shield 2118708-2", "C4365392", 17.805, 28.205, 0),
    "H1": HOLE + (3.5, 3.5, 0), "H2": HOLE + (BOARD[0] - 3.5, 3.5, 0),
    "H3": HOLE + (3.5, BOARD[1] - 3.5, 0), "H4": HOLE + (BOARD[0] - 3.5, BOARD[1] - 3.5, 0),
}
# tesztpontok az also oldalon (nincs beultetes): halozat -> hely
TP = {"PV": (14.0, 6.0), "VIN": (4.0, 14.0), "SYS": (30.0, 36.0), "BATS": (12.0, 51.8), "LS": (24.0, 46.2), "LOAD": (27.0, 53.2),
      "V5": (39.0, 50.2), "3V3": (5.0, 36.0), "MPPSET": (9.0, 35.0), "TS": (29.0, 59.2), "SDA": (6.0, 50.2), "SCL": (9.5, 50.2)}
TP_GND = [(39.0, 62.2), (2.0, 30.0)]
for i, (n, (x, y)) in enumerate(TP.items()): PARTS[f"TP{i + 1}"] = TPF + (n, None, x, y, 0)
for i, (x, y) in enumerate(TP_GND): PARTS[f"TP{len(TP) + i + 1}"] = TPF + ("GND", None, x, y, 0)
BOTTOM = {k for k in PARTS if k.startswith("TP")}
FIDS = [(1.2, 13.4), (40.6, 33.2), (1.3, 62.2)]
for i, (x, y) in enumerate(FIDS): PARTS[f"FID{i + 1}"] = FID + ("fiducial", None, x, y, 0)
SLOTS = [(3.3, 45.2, 4.3, 50.6)]                    # maras az SHT40 mellett (1.0 mm, JLC min.)
NETS = {
    "PVIN":   [("J1", "2"), ("FB2", "2")],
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
    "TS":     [("U1", "4"), ("R9", "2"), ("R10", "1"), ("J3", "1"), ("C22", "1"), ("JP2", "1")],
    "TSI":    [("JP2", "2"), ("RT1", "1")],
    "RTCIN":  [("R41", "2"), ("U10", "3"), ("C26", "1")],
    "RTCV":   [("U10", "2"), ("C27", "1"), ("U9", "7")],
    "RTCB":   [("U9", "6"), ("C29", "1"), ("C30", "1")],
    "STAT1":  [("U1", "3"), ("LED1", "1")],
    "STAT2":  [("U1", "5"), ("LED2", "1")],
    "LED1A":  [("R7", "2"), ("LED1", "2")],
    "LED2A":  [("R8", "2"), ("LED2", "2")],
    "BATS":   [("R41", "1"), ("RS2", "2"), ("U4", "14"), ("F1", "1"), ("D5", "1"), ("R18", "1"), ("R20", "1"), ("R33", "1")],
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
    "LOAD":   [("Q6", "3"), ("JP1", "1"), ("JP1", "6"), ("L2", "2"), ("C17", "1"), ("U7", "3")],
    "EN5":    [("U7", "2"), ("R36", "1"), ("JP1", "4")],
    "BSW":    [("L2", "1"), ("U7", "5")],
    "V5":     [("C18", "1"), ("C19", "1"), ("C20", "1"), ("JP1", "5"), ("U7", "6"), ("R27", "1")],
    "OUT":    [("JP1", "3"), ("FB1", "1")],
    "OUTF":   [("FB1", "2"), ("J4", "1"), ("C24", "1")],
    "FB5":    [("U7", "1"), ("R27", "2"), ("R28", "1")],
    "LVDG":   [("Q6", "1"), ("U5", "1"), ("R24", "2"), ("R23", "1")],
    "LVDIN":  [("R20", "2"), ("R21", "1"), ("U5", "4"), ("C21", "1")],
    "LVDH":   [("U5", "3"), ("R22", "2"), ("R23", "2")],
    "LVREF":  [("U5", "5"), ("R22", "1")],
    "3V3":    [("J8", "1"), ("J5", "1"), ("U4", "4"), ("U4", "16"), ("C14", "1"), ("U6", "3"), ("C15", "1"), ("R25", "1"), ("R26", "1")],
    "SDA":    [("U9", "4"), ("J8", "4"), ("J5", "4"), ("U4", "7"), ("U4", "5"), ("U6", "1"), ("R25", "2")],
    "SCL":    [("U9", "3"), ("J8", "3"), ("J5", "3"), ("U4", "6"), ("U6", "2"), ("R26", "2")],
    "GND":    [("U10", "1"), ("C26", "2"), ("C27", "2"), ("C29", "2"), ("C30", "2"), ("U9", "5"), ("U9", "8"), ("SH1", "1"),   # U9.8 EVI: nem hasznalt bemenet, nem lebeghet -> GND (az R40 nem fert el a maras mellett)
               ("RT1", "2"), ("J8", "2"), ("J1", "1"), ("J3", "2"), ("J4", "2"), ("D8", "2"), ("J5", "2"), ("J7", "A1"), ("J7", "B12"), ("J7", "A12"), ("J7", "B1"), ("J7", "SH"),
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
POWER_VIA = (0.9, 0.5)                          # vastag ag retegvaltasa: 0.9 / 0.5 mm via (~2-3 A), csak ha kell (drago a keresoben)
TERM = True
TB_NO_CRTYD = True
SILK_KEEP = True                                  # alkatresz-kontur es 1-es lab jel a szitan (a v1 a Fab retegre tette)
SILK_SKIP = ("TerminalBlock", "USB_C", "KF128")            # ezek szitaja a panel szelen tul lognak / egymasba ernek: v1 szerint Fab, a feliratok maradnak
THIN_PADS = {("R1", "1"), ("R6", "1"), ("R11", "1"), ("R18", "1"), ("R20", "1"), ("R24", "1"), ("C16", "1"), ("U5", "6"), ("U2", "6"),
             ("C13", "2"), ("ZD1", "1"), ("Q4", "2"), ("R16", "1"), ("R13", "1"), ("D5", "1"), ("R32", "2"), ("R34", "1"),
             ("R33", "1"), ("U8", "1"), ("U8", "8"), ("C23", "1"), ("LED3", "2"), ("R27", "1"), ("C22", "1"), ("C25", "1"), ("C24", "1"), ("R38", "1"), ("Q9", "2"), ("R39", "2")}
THIN_PADS |= {(k, "1") for k in BOTTOM}
LABELS = []                                       # v3: a feliratok a SILK_TEXT-ben, abszolut helyen (kis panel, egyedi elhelyezes)
def _tl(n, x0, x1, y, nx, ny, h=0.8):             # sorkapocs-felirat: "-" a bal (GND / BNEG), "+" a jobb lab folott; nev a szabad helyen
    return [("-", x0, y, h, 0), ("+", x1, y, h, 0), (n, nx, ny, h, 0)]
SILK_TEXT = (_tl("BAT", 11.46, 14.0, 63.0, 13.3, 62.0) + _tl("OUT", 17.46, 20.0, 63.0, 18.73, 61.9) + [("NTC", 27.4, 61.5, 0.8, 90)]   # NTC: nincs polaritas, -/+ jel nem kell
    + [("-", 6.85, 6.0, 0.8, 0), ("+", 13.6, 5.2, 0.8, 0), ("SOLAR", 6.7, 2.9, 0.8, 90),   # a sorkapocs teste takarja az ala irt jelet: - balra, + jobbra mellette
       ("USB-C 9V", 37.6, 10.4, 0.8, 0), ("SOLAR MPPT", 33.0, 29.0, 0.9, 90), ("OVP", 22.6, 13.75, 0.8, 0),
       ("INA3221", 9.0, 43.2, 0.8, 0), ("SHT40", 5.3, 48.0, 0.8, 90), ("BMS", 18.45, 53.65, 0.8, 0),
       ("5V", 39.3, 58.6, 0.8, 0), ("BOOST", 39.3, 59.8, 0.8, 0),
       ("CHG", 39.7, 35.2, 0.8, 0), ("FULL", 40.0, 37.8, 0.8, 0), ("REV", 6.9, 65.2, 0.8, 90),
       ("<3.7V", 25.9, 49.4, 0.8, 0), ("5V>", 30.0, 49.4, 0.8, 0), ("2 JUMPERS", 28.4, 42.75, 0.8, 0), ("INT", 26.95, 51.1, 0.8, 0), ("NTC", 26.95, 52.1, 0.8, 0),
       ("3V3", 37.0, 40.4, 0.8, 0), ("GND", 37.0, 42.94, 0.8, 0), ("SCL", 37.0, 45.48, 0.8, 0), ("SDA", 37.0, 48.02, 0.8, 0),
       ("NOT QWIIC", 6.0, 56.6, 0.8, 90)])
SILK_BACK = [("SOLAR MPPT CHARGER v3  (BQ24650)\n"
              "SOLAR: 12V panel, Vmp > 17V, Voc < 29V\n"
              "MPPT 16.9V   OVP cut-off 29.6V\n"
              "BAT: Li-ion 1S  4.15V  1.5A\n"
              "NTC 100k B4250: charge 2.5..42C\n"
              "LOW-VOLT CUTOFF 3.2V off / 3.65V on\n"
              "OUT: 3.7V (=BAT) or 5V  (JP1, 2 jumpers)\n"
              "I2C = RAK J12 order: 3V3 GND SCL SDA\n"
              "INA3221 0x42 (20mR)  SHT40 0x44  RTC 0x52\n"
              "INT NTC jumper: close ONLY w/o ext. NTC", 21.0, 27.0, 0.8)]
CAPTIONS = [("J1", "1", "NAPELEM −"), ("J1", "2", "NAPELEM +"), ("J2", "2", "AKKU −"), ("J2", "1", "AKKU +"),
            ("J4", "2", "RAK −"), ("J4", "1", "RAK +"), ("J3", "1", "NTC"), ("J3", "2", "NTC")]
TITLE = f"Napelemes vezérlő v3 – bekötés ({BOARD[0]:.0f} × {BOARD[1]:.0f} mm, M2.5 a sarkokban)"
NOTE = "JP1: mindkét jumper BALRA = 3.7 V (akku) · mindkét jumper JOBBRA = 5 V\nI2C (J5 / J8) = RAK J12 sorrend: 3V3 GND SCL SDA (nem szabványos Qwiic!)\nUSB-C (PD 9 V) töltés felül · belső NTC jumper (INT NTC) csak külső NTC nélkül"
LOCAL_CLR = {"U7": 0.127, "J7": 0.15, "U4": 0.15}
DRC_CLR = 0.2
GRID = 0.05
NO_GND_VIA = [("U1", "11"), ("U6", "4"), ("J7", "A1"), ("J7", "B12")]   # J7 jobb GND lab: kozvetlenul a rogzitofulre (a via furata 0.15 mm-re volt a ful resetol, JLCDFM)
def _bt(a): return (round(a[0] - 31.5 + BX, 3), round(a[1] - 63.0 + BY, 3))
_BOOST_FIXED = [   # TI pelda szerint kezzel (v2 koordinatak, U7 @ 31.5, 63.0), a csoporttal egyutt eltolva
    ("BSW", (32.213, 63.0), (31.5, 63.0), 0.3), ("BSW", (31.5, 63.0), (31.5, 64.3), 0.3), ("BSW", (31.5, 64.3), (31.5, 66.0), 0.8),
    ("V5", (32.213, 62.45), (33.9, 62.45), 0.35), ("V5", (33.9, 62.05), (36.0, 62.05), 1.0),
    ("GND", (32.213, 63.6), (33.9, 63.6), 0.35), ("GND", (33.9, 63.95), (36.0, 63.95), 1.0),
    ("LOAD", (30.787, 63.5), (29.05, 63.5), 0.3), ("LOAD", (29.05, 63.3), (28.7, 64.4), 0.6), ("LOAD", (28.7, 64.4), (28.7, 65.0), 0.6),
    ("EN5", (30.787, 63.0), (30.0, 63.0), 0.2), ("EN5", (30.0, 63.0), (30.0, 58.2), 0.2),
    ("FB5", (30.787, 62.5), (30.8, 61.1), 0.2), ("FB5", (30.8, 61.1), (30.8, 59.6), 0.2)]
FIXED_TRACKS = [("GND", tuple(a + b for a, b in zip((13.75, 15.75), (DX, DY))), tuple(a + b for a, b in zip((12.9, 15.75), (DX, DY))), 0.2),
    ("GND", (2.3, 48.12), (2.1, 49.1), 0.25),
    ("SCL", (10.825, 45.75), (10.825, 44.3), 0.2),
    ("SDA", (10.17, 45.75), (10.17, 45.2), 0.2), ("SDA", (10.17, 45.2), (9.85, 44.88), 0.2), ("SDA", (9.85, 44.88), (9.85, 43.3), 0.2),
    ("SDA", (9.85, 43.3), (11.8, 43.3), 0.2), ("SDA", (11.8, 43.3), (11.8, 44.87), 0.2), ("SDA", (11.8, 44.87), (11.47, 45.2), 0.2), ("SDA", (11.47, 45.2), (11.47, 45.75), 0.2)] + [(n, _bt(a), _bt(c), w) for n, a, c, w in _BOOST_FIXED]   # SDA hid a SCL via folott (A0 = SDA: 5 es 7 lab)
# SHT40 GND -> C15; INA3221: az SCL (6) a ket SDA lab (5 = A0, 7) kozott van -> egyenesen ki, via a belso retegre
# SYS (tolto kimenet, 0.8 mm) a sapka alatt a jobb szelen le, az also jobb resen ki, a perem alatt a ket soentig (a jobb oldali savot az USB tolti ki)
FIXED_TRACKS += [("SYS", (29.0, 19.9), (29.6, 20.5), 0.8), ("SYS", (29.6, 20.5), (29.6, 39.6), 0.8), ("SYS", (29.6, 39.6), (26.8, 39.6), 0.8),
    ("SYS", (26.8, 39.6), (26.8, 42.95), 0.8), ("SYS", (26.8, 42.95), (16.4, 42.95), 0.8),
    ("SYS", (22.2, 42.95), (22.2, 44.4), 0.8), ("SYS", (16.4, 42.95), (16.4, 44.4), 0.8)]
# BAT (akku +): a biztosito (F1.2) melletti viaparon at az also retegen a sorkapocsig (a BMS FET-ek elzarjak a felso utat); 2 via ~ 2-3 A
FIXED_TRACKS += [("BAT", (16.4, 52.4), (14.4, 52.4), 0.8)]
# v3.5: USB VBUS fo aramut rogzitve, a J7 femhaza (GND) MELLETT, nem alatta: D8 TVS <- J7 labak (0.5 mm) -> D6, 0.8 mm
_VB = [(36.75, 8.1), (35.5, 8.05), (35.5, 9.05), (34.55, 10.0), (25.0, 10.0), (24.58, 9.58), (24.58, 6.0), (23.6, 5.02), (22.5, 5.02)]
FIXED_TRACKS += [("VBUS", a, c, 0.8) for a, c in zip(_VB, _VB[1:])] + [
    ("VBUS", (32.45, 7.64), (32.45, 10.0), 0.5), ("VBUS", (27.55, 7.64), (27.55, 10.0), 0.5),
    ("GND", (33.25, 7.64), (34.2, 7.4), 0.3), ("CC1", (31.3, 7.64), (31.3, 8.95), 0.2), ("CC2", (28.25, 7.64), (28.25, 8.8), 0.2), ("CC2", (28.25, 8.8), (28.4, 8.95), 0.2)]
FIXED_VIAS = [("SCL", (10.825, 44.3)), ("CC1", (31.3, 8.95)), ("CC2", (28.4, 8.95))]       # (a BAT via-par a v3 vegleges huzalozasaban mar nem kellett, csak logott)
# arnyekolo sapka pereme: GND viak kozvetlenul a forrasztasi csikok kulso elenel (a furat a padon kivul -> nem szivja el a forraszt), a belso GND sikra
SH_X0, SH_Y0, SH_S = 17.805 - 13.505, 28.205 - 13.505, 27.01
def _shield_vias():
    out = []
    for a, b in [(0.9, 2.5), (6.6, 8.4), (12.6, 14.4), (18.6, 20.4), (24.5, 26.1)]:
        for t in (a, b):
            out += [(SH_X0 + t, SH_Y0 - 0.2), (SH_X0 + t, SH_Y0 + SH_S + 0.2), (SH_X0 - 0.2, SH_Y0 + t), (SH_X0 + SH_S + 0.2, SH_Y0 + t)]
    return [("GND", (round(x, 3), round(y, 3))) for x, y in out]
FIXED_VIAS += _shield_vias()
# no signal tracks/vias under the inductor and switch node on inner/bottom layers (TI SLYT682, SLYT614); GND vias may go there
ROUTE_KEEPOUTS = [(10.9, 16.1, 24.8, 25.3, [1, 2])] + [(max(0.0, x - 1.5), y - 1.5, x + 1.5, y + 1.5, [0]) for x, y in FIDS]   # fiducial: 0.6 mm hezag (DRC)
ROUTE_KEEPOUTS += [(*_bt((29.4, 63.25)), *_bt((30.55, 64.25)), [0])]   # U7 LOAD lab: oda csak a kezzel huzott 0.3 mm-es ag (a vastag LOAD ne surlodjon az EN5-hoz)
ROUTE_KEEPOUTS += [(25.3, 0.0, 34.7, 6.9, [0])]     # v3.5: a J7 femhaza alatt a felso retegen csak GND lehet
ZONE_FULL = False                                 # thermal relief a kitoltesben (sirkoves ellen)
THERMAL_GAP, SPOKE_W = 0.25, 0.35
# teljes kotes: hutofelulet / arnyekolas, es nehany kis pad, ahol a szomszedos utak miatt nem fer el 2 kullo (ezeknek sajat GND viajuk is van)
FULL_PADS = [("U1", "17"), ("U8", "11"), ("J7", "SH"), ("J7", "A12"), ("J7", "B1"), ("J5", "2"), ("C3", "2"), ("C5", "2"), ("C11", "2"), ("C12", "2"), ("R28", "2"), ("U6", "4"), ("U5", "2"), ("Q5", "3"), ("Q8", "3"), ("C22", "2"), ("SH1", "1"), ("C14", "2")]
ROUTE_FIRST = ["SDA", "SCL", "SYS", "BATS", "LS", "BAT", "BNEG", "BN"]
STITCH = (3.0, 1.3, 4.0)                          # GND varrat-viak: a szel menten 3 mm-enkent (1.3 mm-re a szeltol), belul ~4 mm-es racs ahol szabad
PREROUTE = ("../sources/mppt_bq24650_v1_routes.json", (DX, DY),
            ["PH", "HIDRV", "LODRV", "BTST", "REGN", "SRP", "VFB", "VCC", "MPPSET"])   # v3: a VREF / LED / DAMP agak elhelyezese mas, azokat a router viszi
