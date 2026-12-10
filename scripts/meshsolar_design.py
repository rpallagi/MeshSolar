"""MeshSolarAllinOne (2026-12-02): a v3.5 masolata, 5 V boost blokk (U7 TPS61023, L2, C17-C20, R27, R28, R36) es JP1 kiveve (Roland).
Ok: a RAK13302 akkus (001) valtozata VBAT-rol sajat SGM66051 boosttal csinal 5 V-ot (RAK VD kapcsolasi rajz). LOAD -> FB1 kozvetlenul.
2026-12-02 (2. lepes): J5/J8 I2C, J4 OUT, LED1/2 + R7/R8 ki; RAK3401 + RAK13302 aljzat, 3V3 LDO, 5 V LDO (nRF VBUS), USB D+/D-, reset, zold LED, akku-oszto, NTC jumper, GND kerites (Roland jovahagyasa).
Napelemes vezerlo v3 (2026-12-01) – a v2.2 kisebb, 4 retegu valtozata (42 x 95 -> 42 x 64 mm), MeshCore RAK 1 W repeaterhez.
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
NAME = "meshsolar"
BOARD = (42.0, 128.0)
COPPER_LAYERS, ROUTE_LAYERS = 4, 3
SHIELD_LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sources", "Shield")
KF128_LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sources", "KF128")
HOLE = ("MountingHole", "MountingHole_2.7mm_M2.5", "M2.5", None)
TPF = ("TestPoint", "TestPoint_Pad_D1.0mm")
FID = ("Fiducial", "Fiducial_1mm_Mask2mm")
DX, DY = 2.0, 14.3                               # MPPT blokk eltolasa a v1 koordinatakhoz kepest (bevalt nyomvonalak)
def m(x, y): return (x + DX, y + DY)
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
    "R25": ('Resistor_SMD', 'R_0603_1608Metric', '4.7k', 'C23162', 13.0, 39.2, 0),
    "R26": ('Resistor_SMD', 'R_0603_1608Metric', '4.7k', 'C23162', 16.6, 39.2, 0),
    "J1": (KF128_LIB, 'KF128-2.54-2P', 'KF128-2.54-2P', 'C474920', 8.9, 3.45, 0),
    "J2": (KF128_LIB, 'KF128-2.54-2P', 'KF128-2.54-2P', 'C474920', 38.53, 44.0, 270),     # MeshSolar: jobb elen, kifele
    "RT1": ('Resistor_SMD', 'R_0603_1608Metric', 'NTC 100k B4250', 'C22682', 1.9, 53.2, 90),        # MeshSolar: belso NTC a leghidegebb helyen (SHT40 sarok, a maras mogott), JP2 jumperrel valaszthato
    # --- RTC (Roland 2026-12-01): RV-3028 az akkurol (XC6206 LDO, ~1 uA), tartalek 100 uF a VBACKUP-on akkucserehez.
    # A MeshCore / ZephCore DSM + csepptoltest ir a 0x37-be (kondenzatoros tartalek, mint a RAK12002) -> elem / akku NEM mehet a VBACKUP-ra.
    "U9": ('Package_SON', 'MicroCrystal_C7_SON-8_1.5x3.2mm_P0.9mm', 'RV-3028-C7 RTC', 'C3019759', 2.2, 40.6, 0),
    "U10": ('Package_TO_SOT_SMD', 'SOT-23', 'XC6206P332MR-G 3.3V LDO', 'C5446', 2.2, 33.55, 90),
    "R41": ('Resistor_SMD', 'R_0603_1608Metric', '1k', 'C21190', 12.3, 52.0, 90),
    "C26": ('Capacitor_SMD', 'C_0603_1608Metric', '1uF 50V', 'C15849', 2.2, 36.3, 0),
    "C27": ('Capacitor_SMD', 'C_0603_1608Metric', '1uF 50V', 'C15849', 2.2, 37.85, 0),
    "C29": ('Capacitor_SMD', 'C_0603_1608Metric', '100nF 50V', 'C14663', 2.2, 43.75, 0),   # 2026-12-10: 0.4 mm-rel lejjebb, hogy az U9.4 (SDA) via a pad ala ferjen
    "C30": ('Capacitor_SMD', 'C_1206_3216Metric', '100uF 6.3V', 'C15008', 2.2, 28.7, 90),
    "J3": (KF128_LIB, 'KF128-2.54-2P', 'KF128-2.54-2P', 'C474920', 38.53, 50.5, 270),     # MeshSolar: jobb elen, kifele
    "C22": ('Capacitor_SMD', 'C_0603_1608Metric', '100nF 50V', 'C14663', 27.6, 58.2, 90),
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

    # --- arnyekolo sapka a tolto teljesitmeny-resze folott (TE 2118708-2, 1 darabos, 26.21 x 26.21 x 5.08 mm, beforrasztva) ---
    "SH1": (SHIELD_LIB, "TE_2118708_Shield_26.21x26.21mm", "shield 2118708-2", "C4365392", 17.805, 28.205, 0),
    "H1": HOLE + (3.5, 3.5, 0), "H2": HOLE + (BOARD[0] - 3.5, 3.5, 0),
    "H3": HOLE + (BOARD[0] - 3.5, BOARD[1] - 3.5, 0),
    "H4": HOLE + (7.7, 119.5, 0), "H5": HOLE + (28.7, 119.5, 0),          # a RAK13302 2.8 mm-es furatai alatt: egy csavar fogja a modult es a lapot
}
# ===================== MeshSolarAllinOne: RAK resz (2026-12-02) =====================
# Aljzatok: sajat labnyom (../sources/WisBlock.pretty), 1-es lab = RAK19007 rajz + RAK IO-sablon + RAK19007 STEP szita-jel szerint.
# Mindket modul 270 fokban: a csatlakozo a jobb oldalon (X 28.5), a mag Y 68-88, a RAK13302 Y 89.5-124.5, antenna (IPEX) lent.
# Lekepezes (RAK19007 STEP, y fel): mag X = 0.3 + v, Y = 56 + u; RAK13302 modul-koord.: X = 5.7 + my, Y = 89.5 + mx.
WISB_LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sources", "WisBlock")
SOCK = (WISB_LIB, "RAK_WisBlock_Socket_40P_0.4mm")
STO = (WISB_LIB, "RAK_Standoff_Hole_2.13", "RAK standoff M1.2 (910114)", None)
R06 = ('Resistor_SMD', 'R_0603_1608Metric'); C06 = ('Capacitor_SMD', 'C_0603_1608Metric'); C08 = ('Capacitor_SMD', 'C_0805_2012Metric')
PARTS.update({
    "J4": SOCK + ("WisBlock core socket FBB04004-F40S1003K6M", "C691131", 28.5, 78.0, 270),
    "J5": SOCK + ("WisBlock IO socket FBB04004-F40S1003K6M", "C691131", 28.5, 95.0, 270),
    "ST1": STO + (2.3, 69.8, 0), "ST2": STO + (28.3, 69.8, 0), "ST3": STO + (2.3, 86.2, 0), "ST4": STO + (28.3, 86.2, 0),   # RAK3401
    "ST5": STO + (7.55, 96.5, 0), "ST6": STO + (24.8, 91.4, 0), "ST7": STO + (28.8, 102.5, 0),                            # RAK13302
    # 3.3 V: halk LDO az akkurol (OUTF), kulon ferrit a magnak es a radionak
    "U12": ('Package_TO_SOT_SMD', 'SOT-23-5', 'TPS7A2033PDBVR', 'C2862740', 37.6, 70.2, 0),
    "C39": C06 + ('1uF 50V', 'C15849', 37.6, 67.6, 0), "C40": C06 + ('1uF 50V', 'C15849', 37.6, 72.8, 0),
    "FB3": ('Inductor_SMD', 'L_0603_1608Metric', 'ferrite 120R@100MHz 2A BLM18PG121SN1D', 'C14709', 34.3, 70.2, 90),
    "FB4": ('Inductor_SMD', 'L_0603_1608Metric', 'ferrite 120R@100MHz 2A BLM18PG121SN1D', 'C14709', 35.2, 90.0, 90),
    # mag aljzat: VBAT 10u/100n/47p, 3V3 10u/100n/47p
    "C17": C08 + ('10uF 25V', 'C15850', 32.0, 67.4, 0), "C18": C06 + ('100nF 50V', 'C14663', 32.0, 69.3, 0), "C19": C06 + ('47pF C0G', 'C1671', 32.0, 70.9, 0),
    "C20": C08 + ('10uF 25V', 'C15850', 37.0, 75.7, 0), "C31": C06 + ('100nF 50V', 'C14663', 34.35, 73.6, 90), "C32": C06 + ('47pF C0G', 'C1671', 32.0, 72.5, 0),
    # radio aljzat: VBAT 10u/100n/47p, 3V3 10u/100n/47p
    "C33": C08 + ('10uF 25V', 'C15850', 32.0, 86.0, 0), "C34": C06 + ('100nF 50V', 'C14663', 32.0, 88.0, 0), "C35": C06 + ('47pF C0G', 'C1671', 32.0, 89.7, 0),
    "C36": C08 + ('10uF 25V', 'C15850', 34.5, 95.6, 90), "C37": C06 + ('100nF 50V', 'C14663', 35.4, 92.4, 0), "C38": C06 + ('47pF C0G', 'C1671', 32.0, 92.9, 0),
    # akku-oszto az AIN0-ra (RAK19007: 1M / 1.5M) + 100 nF (az nRF ADC mintavevo kondijahoz)
    "R36": R06 + ('1M', 'C22935', 37.8, 77.6, 0), "R37": R06 + ('1.5M', 'C211695', 37.8, 79.2, 0), "C44": C06 + ('100nF 50V', 'C14663', 37.8, 80.8, 0),
    # zold LED (a firmware villantja, LED1 = P1.03, magas = eg): kozvetlenul a GPIO hajtja 1k-n at (~0.6 mA), tranzisztor nem kell
    "LED1": ('LED_SMD', 'LED_0603_1608Metric', 'green 19-217/GHC-YR1S2/6T', 'C2986059', 40.9, 70.0, 90),
    "R7": R06 + ('1k', 'C21190', 40.9, 73.6, 90),
    # reset gomb (a 100 nF a RAK3401 modulon van)
    "SW1": ('Button_Switch_SMD', 'SW_Push_1P1T_XKB_TS-1187A', 'TS-1187A-B-A-B', 'C318884', 37.6, 85.6, 0),
    # (C43 kiveve: a RAK3401 modulon mar van 10k + 100 nF a RST-n)
    # nRF VBUS (max 5.5 V!): 5 V LDO a 9 V-os USB-rol; R28 csak hogy a vekony ag kulon halozat legyen (nem a 0.8 mm-es VBUS)
    "R28": R06 + ('10R', 'C22859', 36.7, 21.0, 90),
    "U13": ('Package_TO_SOT_SMD', 'SOT-89-3', 'HT7550-1', 'C16106', 38.6, 96.6, 0),
    "C41": C06 + ('1uF 50V', 'C15849', 39.8, 90.2, 0), "C42": C08 + ('10uF 25V', 'C15850', 39.6, 92.6, 0),
    # USB D+/D- ESD a csatlakozo mellett
    "U11": ('Package_TO_SOT_SMD', 'SOT-23-6', 'USBLC6-2SC6', 'C2687116', 39.7, 21.3, 90),
    # USB VBUS polyfuse (Roland 2026-12-02: 1.5 A, hogy meleg dobozban 9 V-on se oldjon ki)
    "F2": ('Fuse', 'Fuse_1812_4532Metric', 'PPTC 1.5A 16V mSMD150-16V', 'C70122', 37.6, 11.8, 0),
    # NTC valaszto: 1-2 = belso (RT1), 2-3 = kulso (J3)
    "JP2": ('Connector_PinHeader_2.54mm', 'PinHeader_1x03_P2.54mm_Vertical', 'NTC select 1x3 + jumper', 'C49257', 38.3, 57.4, 0),
})
# tesztpontok az also oldalon (nincs beultetes): halozat -> hely
TP = {"PV": (14.0, 6.0), "VIN": (4.0, 14.0), "SYS": (30.0, 36.0), "BATS": (12.0, 51.8), "LS": (24.0, 46.2), "LOAD": (27.0, 53.2),
      "3V3": (10.4, 46.65), "MPPSET": (9.0, 35.0), "TS": (29.0, 59.2), "SDA": (6.0, 50.2), "SCL": (9.5, 50.2)}
TP_GND = [(35.0, 64.6), (2.0, 30.0)]
for i, (n, (x, y)) in enumerate(TP.items()): PARTS[f"TP{i + 1}"] = TPF + (n, None, x, y, 0)
for i, (x, y) in enumerate(TP_GND): PARTS[f"TP{len(TP) + i + 1}"] = TPF + ("GND", None, x, y, 0)
BOTTOM = {k for k in PARTS if k.startswith("TP")}
FIDS = [(1.2, 13.4), (40.6, 33.2), (40.6, 110.0)]
for i, (x, y) in enumerate(FIDS): PARTS[f"FID{i + 1}"] = FID + ("fiducial", None, x, y, 0)
SLOTS = [(3.3, 45.2, 4.3, 55.0)]                    # maras az SHT40 mellett (1.0 mm, JLC min.)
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
    "VBUSC":  [("J7", "A4"), ("J7", "B9"), ("J7", "A9"), ("J7", "B4"), ("F2", "1")],             # MeshSolar: USB-C VBUS a polyfuse elott
    "VBUS":   [("D6", "2"), ("F2", "2"), ("D7", "2"), ("D8", "1"), ("U8", "1"), ("U8", "8"), ("C23", "1"), ("R28", "1")],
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
    "VREF":   [("U1", "6"), ("U1", "7"), ("C5", "1"), ("R9", "1")],
    "TS":     [("U1", "4"), ("R9", "2"), ("R10", "1"), ("C22", "1"), ("JP2", "2")],
    "TSI":    [("JP2", "1"), ("RT1", "1")],
    "TSX":    [("JP2", "3"), ("J3", "1")],
    "RTCIN":  [("R41", "2"), ("U10", "3"), ("C26", "1")],
    "RTCV":   [("U10", "2"), ("C27", "1"), ("U9", "7")],
    "RTCB":   [("U9", "6"), ("C29", "1"), ("C30", "1")],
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
    "LOAD":   [("Q6", "3"), ("FB1", "1")],
    "OUTF":   [("FB1", "2"), ("C24", "1")],
    "LVDG":   [("Q6", "1"), ("U5", "1"), ("R24", "2"), ("R23", "1")],
    "LVDIN":  [("R20", "2"), ("R21", "1"), ("U5", "4"), ("C21", "1")],
    "LVDH":   [("U5", "3"), ("R22", "2"), ("R23", "2")],
    "LVREF":  [("U5", "5"), ("R22", "1")],
    "3V3":    [("U4", "4"), ("U4", "16"), ("C14", "1"), ("U6", "3"), ("C15", "1"), ("R25", "1"), ("R26", "1")],
    "SDA":    [("U9", "4"), ("U4", "7"), ("U4", "5"), ("U6", "1"), ("R25", "2")],
    "SCL":    [("U9", "3"), ("U4", "6"), ("U6", "2"), ("R26", "2")],
    "GND":    [("U10", "1"), ("C26", "2"), ("C27", "2"), ("C29", "2"), ("C30", "2"), ("U9", "5"), ("U9", "8"), ("SH1", "1"),   # U9.8 EVI: nem hasznalt bemenet, nem lebeghet -> GND (az R40 nem fert el a maras mellett)
               ("RT1", "2"), ("J1", "1"), ("J3", "2"), ("D8", "2"), ("J7", "A1"), ("J7", "B12"), ("J7", "A12"), ("J7", "B1"), ("J7", "SH"),
               ("U8", "11"), ("C23", "2"), ("R30", "2"),
               ("D4", "2"), ("D5", "2"), ("R14", "2"), ("R17", "2"), ("U3", "3"), ("R35", "2"), ("C21", "2"), ("C22", "2"), ("C24", "2"), ("C25", "2"),
               ("Q1", "3"), ("U1", "11"), ("U1", "17"), ("C1", "2"), ("C2", "2"), ("C3", "2"), ("C4", "2"), ("C5", "2"), ("C6", "2"),
               ("C8", "2"), ("C9", "2"), ("C11", "2"), ("C12", "2"), ("R2", "2"), ("R10", "2"), ("R12", "2"),
               ("Q5", "3"), ("Q8", "3"), ("R19", "2"), ("U5", "2"), ("R21", "2"), ("C16", "2"), ("U4", "3"), ("C14", "2"), ("U6", "4"), ("C15", "2")],
}
# ===================== MeshSolarAllinOne: RAK halozatok =====================
NETS["OUTF"] += [("J4", "1"), ("J5", "1"), ("J5", "2"), ("U12", "1"), ("U12", "3"), ("C39", "1"),
                 ("C17", "1"), ("C18", "1"), ("C19", "1"), ("C33", "1"), ("C34", "1"), ("C35", "1"), ("R36", "1")]
NETS["3V3"] += [("U12", "5"), ("C40", "1"), ("FB3", "1"), ("FB4", "1")]
NETS["SDA"] += [("J4", "19")]
NETS["SCL"] += [("J4", "20")]
NETS.update({
    "3V3C":  [("FB3", "2"), ("J4", "5"), ("C20", "1"), ("C31", "1"), ("C32", "1")],
    "3V3R":  [("FB4", "2"), ("J5", "5"), ("C36", "1"), ("C37", "1"), ("C38", "1")],
    "AIN0":  [("J4", "21"), ("R36", "2"), ("R37", "1"), ("C44", "1")],
    "LED1":  [("J4", "14"), ("R7", "1")],
    "LEDA":  [("R7", "2"), ("LED1", "2")],
    "RESET": [("J4", "13"), ("SW1", "1")],
    "VBL":   [("R28", "2"), ("U13", "2"), ("C41", "1")],
    "V5":    [("U13", "3"), ("C42", "1"), ("J4", "9")],
    "USBDP": [("J7", "A6"), ("J7", "B6"), ("U11", "1"), ("J4", "7")],
    "USBDM": [("J7", "A7"), ("J7", "B7"), ("U11", "3"), ("J4", "8")],
    "SPI_CS":   [("J4", "25"), ("J5", "25")], "SPI_CLK":  [("J4", "26"), ("J5", "26")],
    "SPI_MISO": [("J4", "27"), ("J5", "27")], "SPI_MOSI": [("J4", "28"), ("J5", "28")],
    "IO1": [("J4", "29"), ("J5", "29")], "IO2": [("J4", "30"), ("J5", "30")], "IO3": [("J4", "31"), ("J5", "31")],
    "IO4": [("J4", "32"), ("J5", "32")], "IO5": [("J4", "37"), ("J5", "37")], "IO6": [("J4", "38"), ("J5", "38")],
})
NETS["GND"] += ([("J4", n) for n in ("4", "39", "40", "MP1", "MP2", "MP3", "MP4")] + [("J5", n) for n in ("3", "4", "39", "40", "MP2", "MP4")] + [(f"ST{i}", "1") for i in range(1, 8)]
                + [("U12", "2"), ("U11", "2"), ("U13", "1"), ("LED1", "1"), ("R37", "2"), ("SW1", "2")]
                + [(c, "2") for c in ("C17", "C18", "C19", "C20", "C31", "C32", "C33", "C34", "C35", "C36", "C37", "C38",
                                      "C39", "C40", "C41", "C42", "C44")])
for i, n in enumerate(TP): NETS[n].append((f"TP{i + 1}", "1"))
for i in range(len(TP_GND)): NETS["GND"].append((f"TP{len(TP) + i + 1}", "1"))
W8, W10 = 0.8, 1.0
WIDTH = {n: W8 for n in ("PVIN", "PV", "PVD", "VIN", "PH", "SRP", "VBUS", "VBUSC")}
WIDTH.update({n: W8 for n in ("SYS", "BATS", "BAT", "BNEG", "BN", "LS")})      # rovid akku-agak (a BMS oszlopban 1.0 mm nem fer el)
WIDTH.update({n: W10 for n in ("LOAD", "OUTF")})
WIDTH.update({"HIDRV": 0.3, "LODRV": 0.3})
NECK_PADS = {("J7", "A4"), ("J7", "B9"), ("J7", "A9"), ("J7", "B4")}
DEFAULT_W, CLR, VIA_D, VIA_DRILL = 0.2, 0.2, 0.6, 0.3
POWER_VIA = (0.9, 0.5)                          # vastag ag retegvaltasa: 0.9 / 0.5 mm via (~2-3 A), csak ha kell (drago a keresoben)
TERM = True
TB_NO_CRTYD = True
SILK_KEEP = True                                  # alkatresz-kontur es 1-es lab jel a szitan (a v1 a Fab retegre tette)
SILK_SKIP = ("TerminalBlock", "USB_C", "KF128")            # ezek szitaja a panel szelen tul lognak / egymasba ernek: v1 szerint Fab, a feliratok maradnak
THIN_PADS = {("R1", "1"), ("R6", "1"), ("R11", "1"), ("R18", "1"), ("R20", "1"), ("R24", "1"), ("C16", "1"), ("U5", "6"), ("U2", "6"),
             ("C13", "2"), ("ZD1", "1"), ("Q4", "2"), ("R16", "1"), ("R13", "1"), ("D5", "1"), ("R32", "2"), ("R34", "1"),
             ("R33", "1"), ("U8", "1"), ("U8", "8"), ("C23", "1"), ("LED3", "2"), ("C22", "1"), ("C25", "1"), ("C24", "1"), ("R38", "1"), ("Q9", "2"), ("R39", "2")}
THIN_PADS |= {(k, "1") for k in BOTTOM}
LABELS = []                                       # v3: a feliratok a SILK_TEXT-ben, abszolut helyen (kis panel, egyedi elhelyezes)
def _tl(n, x0, x1, y, nx, ny, h=0.8):             # sorkapocs-felirat: "-" a bal (GND / BNEG), "+" a jobb lab folott; nev a szabad helyen
    return [("-", x0, y, h, 0), ("+", x1, y, h, 0), (n, nx, ny, h, 0)]
SILK_TEXT = (_tl("BAT", 11.46, 14.0, 63.0, 13.3, 62.0) + _tl("OUT", 17.46, 20.0, 63.0, 18.73, 61.9) + [("NTC", 27.4, 61.5, 0.8, 90)]   # NTC: nincs polaritas, -/+ jel nem kell
    + [("-", 6.85, 6.0, 0.8, 0), ("+", 13.6, 5.2, 0.8, 0), ("SOLAR", 6.7, 2.9, 0.8, 90),   # a sorkapocs teste takarja az ala irt jelet: - balra, + jobbra mellette
       ("USB-C 9V", 34.6, 14.6, 0.8, 0), ("SOLAR MPPT", 33.0, 29.0, 0.9, 90), ("OVP", 22.6, 13.75, 0.8, 0),
       ("INA3221", 9.0, 43.2, 0.8, 0), ("SHT40", 5.3, 48.0, 0.8, 90), ("BMS", 18.45, 53.65, 0.8, 0),
       ("CHG", 39.7, 35.2, 0.8, 0), ("FULL", 40.0, 37.8, 0.8, 0), ("REV", 6.9, 65.2, 0.8, 90),
       ("INT", 26.95, 51.1, 0.8, 0), ("NTC", 26.95, 52.1, 0.8, 0),
       ("3V3", 37.0, 40.4, 0.8, 0), ("GND", 37.0, 42.94, 0.8, 0), ("SCL", 37.0, 45.48, 0.8, 0), ("SDA", 37.0, 48.02, 0.8, 0),
       ("NOT QWIIC", 6.0, 56.6, 0.8, 90)])
SILK_BACK = [("SOLAR MPPT CHARGER v3  (BQ24650)\n"
              "SOLAR: 12V panel, Vmp > 17V, Voc < 29V\n"
              "MPPT 16.9V   OVP cut-off 29.6V\n"
              "BAT: Li-ion 1S  4.15V  1.5A\n"
              "NTC 100k B4250: charge 2.5..42C\n"
              "LOW-VOLT CUTOFF 3.2V off / 3.65V on\n"
              "OUT = BAT (LVD-switched, ferrite filtered)\n"
              "I2C = RAK J12 order: 3V3 GND SCL SDA\n"
              "INA3221 0x42 (20mR)  SHT40 0x44  RTC 0x52\n"
              "INT NTC jumper: close ONLY w/o ext. NTC", 21.0, 27.0, 0.8)]
CAPTIONS = [("J1", "1", "NAPELEM −"), ("J1", "2", "NAPELEM +"), ("J2", "2", "AKKU −"), ("J2", "1", "AKKU +"),
            ("J4", "2", "RAK −"), ("J4", "1", "RAK +"), ("J3", "1", "NTC"), ("J3", "2", "NTC")]
TITLE = f"Napelemes vezérlő v3 – bekötés ({BOARD[0]:.0f} × {BOARD[1]:.0f} mm, M2.5 a sarkokban)"
NOTE = "OUT = akku (LVD után, ferrittel szűrve); 5 V nincs: a RAK13302 akkus változata maga csinálja\nI2C (J5 / J8) = RAK J12 sorrend: 3V3 GND SCL SDA (nem szabványos Qwiic!)\nUSB-C (PD 9 V) töltés felül · belső NTC jumper (INT NTC) csak külső NTC nélkül"
LOCAL_CLR = {"J7": 0.15, "U4": 0.15}
DRC_CLR = 0.2
GRID = 0.05
NO_GND_VIA = [("U1", "11"), ("U6", "4"), ("J7", "A1"), ("J7", "B12")]   # J7 jobb GND lab: kozvetlenul a rogzitofulre (a via furata 0.15 mm-re volt a ful resetol, JLCDFM)
FIXED_TRACKS = [("GND", tuple(a + b for a, b in zip((13.75, 15.75), (DX, DY))), tuple(a + b for a, b in zip((12.9, 15.75), (DX, DY))), 0.2),
    ("GND", (2.3, 48.12), (2.1, 49.1), 0.25),
    ("SCL", (10.825, 45.75), (10.825, 44.3), 0.2),
    ("SDA", (10.17, 45.75), (10.17, 45.2), 0.2), ("SDA", (10.17, 45.2), (9.85, 44.88), 0.2), ("SDA", (9.85, 44.88), (9.85, 43.3), 0.2),
    ("SDA", (9.85, 43.3), (11.8, 43.3), 0.2), ("SDA", (11.8, 43.3), (11.8, 44.87), 0.2), ("SDA", (11.8, 44.87), (11.47, 45.2), 0.2), ("SDA", (11.47, 45.2), (11.47, 45.75), 0.2)]   # SDA hid a SCL via folott (A0 = SDA: 5 es 7 lab)
# SHT40 GND -> C15; INA3221: az SCL (6) a ket SDA lab (5 = A0, 7) kozott van -> egyenesen ki, via a belso retegre
# SYS (tolto kimenet, 0.8 mm) a sapka alatt a jobb szelen le, az also jobb resen ki, a perem alatt a ket soentig (a jobb oldali savot az USB tolti ki)
FIXED_TRACKS += [("SYS", (29.0, 19.9), (29.6, 20.5), 0.8), ("SYS", (29.6, 20.5), (29.6, 39.6), 0.8), ("SYS", (29.6, 39.6), (26.8, 39.6), 0.8),
    ("SYS", (26.8, 39.6), (26.8, 42.95), 0.8), ("SYS", (26.8, 42.95), (16.4, 42.95), 0.8),
    ("SYS", (22.2, 42.95), (22.2, 44.4), 0.8), ("SYS", (16.4, 42.95), (16.4, 44.4), 0.8)]
# BAT (akku +): a biztosito (F1.2) melletti viaparon at az also retegen a sorkapocsig (a BMS FET-ek elzarjak a felso utat); 2 via ~ 2-3 A
FIXED_TRACKS += [("BAT", (16.4, 52.4), (14.4, 52.4), 0.8)]
# v3.5: USB VBUS fo aramut rogzitve, a J7 femhaza (GND) MELLETT, nem alatta: D8 TVS <- J7 labak (0.5 mm) -> D6, 0.8 mm
# MeshSolar: a J7 alatti VBUS vizszintes reszet kivettem (a D+/D- itt jon ki), a ket felet az also retegen kotom ossze (2 nagy via)
# MeshSolar: polyfuse (F2) a J7 jobb oldalan: J7 -> VBUSC -> F2 -> VBUS (D8 TVS, D6 tolto, CH224A, 5 V LDO mind utana)
_VBC = [(32.45, 10.0), (34.6, 10.0), (35.46, 10.86), (35.46, 12.0)]
_VB = [(36.75, 8.1), (36.75, 9.4), (39.74, 9.4), (39.74, 12.0)]
_VB2 = [(25.0, 10.0), (24.58, 9.58), (24.58, 6.0), (23.6, 5.02), (22.5, 5.02)]
FIXED_TRACKS += [("VBUSC", a, c, 0.8) for a, c in zip(_VBC, _VBC[1:])] + [("VBUSC", (27.55, 10.0), (26.2, 10.0), 0.8)] + [
    ("VBUS", a, c, 0.8) for a, c in zip(_VB, _VB[1:])] + [("VBUS", a, c, 0.8) for a, c in zip(_VB2, _VB2[1:])] + [
    ("VBUSC", (32.45, 7.64), (32.45, 10.0), 0.5), ("VBUSC", (27.55, 7.64), (27.55, 10.0), 0.5),
    ("GND", (33.25, 7.64), (34.2, 7.4), 0.3), ("CC1", (31.25, 7.64), (31.25, 8.75), 0.2), ("CC1", (31.25, 8.75), (31.55, 9.05), 0.2), ("CC1", (31.55, 9.05), (31.55, 9.25), 0.2), ("CC2", (28.25, 7.64), (28.25, 8.8), 0.2), ("CC2", (28.25, 8.8), (28.4, 8.95), 0.2)]
FIXED_VIAS = [("SCL", (10.825, 44.3)), ("CC1", (31.55, 9.25)), ("CC2", (28.4, 8.95))]       # (a BAT via-par a v3 vegleges huzalozasaban mar nem kellett, csak logott)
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
ROUTE_KEEPOUTS += [(25.3, 0.0, 34.7, 6.9, [0])]     # v3.5: a J7 femhaza alatt a felso retegen csak GND lehet
ZONE_FULL = False                                 # thermal relief a kitoltesben (sirkoves ellen)
THERMAL_GAP, SPOKE_W = 0.25, 0.35
# teljes kotes: hutofelulet / arnyekolas, es nehany kis pad, ahol a szomszedos utak miatt nem fer el 2 kullo (ezeknek sajat GND viajuk is van)
FULL_PADS = [("U1", "17"), ("U8", "11"), ("J7", "SH"), ("J7", "A12"), ("J7", "B1"), ("C3", "2"), ("C5", "2"), ("C11", "2"), ("C12", "2"), ("U6", "4"), ("U5", "2"), ("Q5", "3"), ("Q8", "3"), ("C22", "2"), ("SH1", "1"), ("C14", "2")]
ROUTE_FIRST = ["SDA", "SCL", "SYS", "BATS", "LS", "BAT", "BNEG", "BN"]
STITCH = (3.0, 1.3, 4.0)                          # GND varrat-viak: a szel menten 3 mm-enkent (1.3 mm-re a szeltol), belul ~4 mm-es racs ahol szabad
PREROUTE = ("../sources/mppt_bq24650_v1_routes.json", (DX, DY),
            ["PH", "HIDRV", "LODRV", "BTST", "REGN", "SRP", "VFB", "VCC", "MPPSET"])   # v3: a VREF / LED / DAMP agak elhelyezese mas, azokat a router viszi

# ===================== MeshSolarAllinOne: fix utak, tiltasok, feliratok =====================
_PV = (0.9, 0.5)
FIXED_TRACKS += [("VBUSC", (26.2, 10.0), (26.2, 13.0), 0.8, 1), ("VBUSC", (26.2, 13.0), (33.6, 13.0), 0.8, 1), ("VBUSC", (33.6, 13.0), (33.6, 10.0), 0.8, 1)]
FIXED_VIAS += [("VBUSC", (26.2, 10.0), _PV), ("VBUSC", (33.6, 10.0), _PV)]
# USB D+/D- a J7 labairol (A6/B6 = D+, A7/B7 = D-, valtakozva): mind lefele, lepcsozetes viak; D+ az In2-n, D- az also retegen koti ossze a ket labat
FIXED_TRACKS += [("USBDP", (29.25, 7.64), (29.25, 9.6), 0.2), ("USBDP", (29.25, 9.6), (28.6, 10.25), 0.2), ("USBDP", (28.6, 10.25), (28.6, 10.6), 0.2),
    ("USBDP", (30.25, 7.64), (30.25, 10.5), 0.2), ("USBDP", (30.25, 10.5), (30.55, 10.8), 0.2), ("USBDP", (30.55, 10.8), (30.55, 11.4), 0.2),
    ("USBDM", (29.75, 7.64), (29.75, 11.4), 0.2),
    ("USBDM", (30.75, 7.64), (30.75, 9.6), 0.2), ("USBDM", (30.75, 9.6), (31.4, 10.25), 0.2), ("USBDM", (31.4, 10.25), (31.4, 10.6), 0.2),
    ("USBDP", (28.6, 10.6), (28.6, 12.2), 0.2, 2), ("USBDP", (28.6, 12.2), (30.55, 12.2), 0.2, 2), ("USBDP", (30.55, 12.2), (30.55, 11.4), 0.2, 2),
    ("USBDM", (29.75, 11.4), (29.75, 10.6), 0.2, 1), ("USBDM", (29.75, 10.6), (31.4, 10.6), 0.2, 1)]
FIXED_VIAS += [("USBDP", (28.6, 10.6)), ("USBDP", (30.55, 11.4)), ("USBDM", (29.75, 11.4)), ("USBDM", (31.4, 10.6))]
# GND via-kerites a zajos (tolto) es a radios resz kozott; a 1 mm-es OUTF ag helyen res
FENCE_Y = 65.8
FIXED_VIAS += [("GND", (round(x, 2), FENCE_Y)) for x in [1.4 + 1.4 * i for i in range(29)] if not 22.6 < x < 29.4 and not 7.0 < x < 9.6]      # 7-9.6: a REV LED / R32 helye
# radio (RAK13302) alatt es mellett nincs jel-ut / jel-via (csak GND); a csatlakozo kornyeke szabad
ROUTE_KEEPOUTS += [(5.2, 100.8, 31.2, BOARD[1], [0, 1, 2]), (5.2, 89.0, 23.6, 100.8, [0, 1, 2]),
                   (0.0, 88.6, 5.2, BOARD[1], [0, 1, 2]), (31.2, 100.8, BOARD[0], BOARD[1], [0, 1, 2])]
LOCAL_CLR.update({"J4": 0.15, "J5": 0.15})
CAPTIONS = [("J1", "1", "NAPELEM −"), ("J1", "2", "NAPELEM +"), ("J2", "2", "AKKU −"), ("J2", "1", "AKKU +"), ("J3", "1", "NTC"), ("J3", "2", "NTC")]
SILK_TEXT = [t_ for t_ in SILK_TEXT if t_[0] not in ("BAT", "OUT", "NTC", "CHG", "FULL", "INT", "3V3", "GND", "SCL", "SDA", "NOT QWIIC")
             and not (t_[0] in ("-", "+") and t_[2] > 60)]
SILK_TEXT += [("+", 33.4, 44.0, 0.8, 0), ("-", 33.4, 46.54, 0.8, 0), ("BAT", 32.2, 45.27, 0.8, 90), ("NTC", 32.2, 51.77, 0.8, 90),
              ("INT", 35.4, 57.4, 0.8, 0), ("EXT", 35.4, 62.48, 0.8, 0),
              ("LED", 40.9, 67.6, 0.8, 0), ("RESET", 38.6, 82.3, 0.8, 0)]
SILK_BACK = [("MeshSolarAllinOne  (BQ24650 MPPT + RAK3401 + RAK13302)\n"
              "SOLAR: 18V panel (Vmp > 17V), Voc < 29V\n"
              "MPPT 16.9V   OVP cut-off 29.6V   USB-C PD 9V\n"
              "BAT: Li-ion 1S  4.15V  1.5A   rev A 2026-12\n"
              "NTC 100k B4250: charge 2.5..42C\n"
              "NTC jumper: 1-2 = onboard, 2-3 = external\n"
              "LOW-VOLT CUTOFF 3.2V off / 3.65V on\n"
              "RAK = BAT (LVD-switched, ferrite filtered)\n"
              "INA3221 0x42 (20mR)  SHT40 0x44  RTC 0x52\n"
              "VBAT divider 1M/1.5M -> AIN0   LED = P1.03", 21.0, 27.0, 0.8)]
TITLE = f"MeshSolarAllinOne – bekötés ({BOARD[0]:.0f} × {BOARD[1]:.0f} mm)"
NOTE = "RAK3401 + RAK13302 (akkus változat) közvetlenül a lapon · USB-C: PD 9 V töltés + nRF USB\nNTC jumper: 1-2 belső (RT1), 2-3 külső (NTC sorkapocs)"

# --- aljzat-kivezetes kezzel (0.4 mm-es osztas: a viak nem ferenek a labak koze) ---
# mag (J4, Y = 74.2 + 0.4*((n-1)//2)): VBAT az 1-es, 3V3 az 5-os labon (a 2 / 6 a modulon belul ugyanaz, a mag keveset fogyaszt); GND: 4, 39, 40 + 4 rogzito pad (RAK: F1-F4 = GND)
FIXED_TRACKS += [("OUTF", (29.775, 74.2), (30.4, 74.2), 0.2), ("OUTF", (30.4, 74.2), (30.4, 70.9), 0.2), ("OUTF", (30.4, 70.9), (31.225, 70.9), 0.2),
    ("3V3C", (29.775, 75.0), (30.9, 75.0), 0.2), ("3V3C", (30.9, 75.0), (31.225, 74.675), 0.2), ("3V3C", (31.225, 74.675), (31.225, 72.5), 0.2),
    ("GND", (27.225, 74.6), (25.9, 74.6), 0.2), ("GND", (29.9, 81.8), (29.9, 82.5), 0.2), ("GND", (27.1, 81.8), (27.1, 82.5), 0.2)]
FIXED_VIAS += [("GND", (25.6, 74.6))]
# radio (J5, Y = 91.2 + ...): VBAT mindket laba (adaskor ~2 A), a bal (2) az aljzat teteje korul a jobbhoz; GND 3 -> via, 4 -> ST6 tartolyuk padja
FIXED_TRACKS += [("OUTF", (29.775, 91.2), (30.5, 91.2), 0.2), ("OUTF", (30.5, 91.2), (30.5, 90.6), 0.2), ("OUTF", (30.5, 90.6), (30.5, 88.6), 0.3),
    ("OUTF", (30.5, 89.7), (31.225, 89.7), 0.3),
    ("OUTF", (27.225, 91.2), (26.9, 91.2), 0.2), ("OUTF", (26.9, 91.2), (26.55, 90.85), 0.2), ("OUTF", (26.55, 90.85), (26.55, 88.6), 0.3),
    ("OUTF", (26.55, 88.6), (30.5, 88.6), 0.5),
    ("GND", (29.775, 91.6), (31.0, 91.6), 0.2), ("GND", (31.0, 91.6), (31.5, 91.1), 0.2), ("GND", (27.225, 91.6), (26.0, 91.6), 0.2),
    ("3V3R", (29.775, 92.0), (31.0, 92.0), 0.2), ("3V3R", (31.0, 92.0), (31.225, 92.225), 0.2), ("3V3R", (31.225, 92.225), (31.225, 92.9), 0.2),
    ("GND", (29.9, 98.8), (29.9, 99.5), 0.2), ("GND", (27.1, 98.8), (27.1, 99.5), 0.2)]
FIXED_VIAS += [("GND", (31.5, 91.1))]
NO_GND_VIA += [("J4", n) for n in ("4", "39", "40")] + [("J5", n) for n in ("3", "4", "39", "40")]
ROUTE_FIRST = ["SPI_CS", "SPI_CLK", "SPI_MISO", "SPI_MOSI", "IO1", "IO2", "IO3", "IO4", "IO5", "IO6", "USBDP", "USBDM", "LED1", "RESET", "AIN0", "V5"] + ROUTE_FIRST
# --- jel-legyezo a ket aljzatbol (socket_fanout.py): 0.4 -> 0.8 mm, via-oszlop mindket oldalon; a viak kozti osszekotest a router csinalja ---
import socket_fanout as _LG
_EXTRA = [(f[0], (f[1], f[2], f[3])) for f in FIXED_TRACKS if len(f) < 5 or f[4] == 0] + [(v[0], (v[1], v[1], VIA_D)) for v in FIXED_VIAS]
FAN_GAP = []
for _args in [(+1, 28.5, 78.0, [("USBDP", 7), ("V5", 9), ("RESET", 13), ("SDA", 19), ("AIN0", 21), ("SPI_CS", 25), ("SPI_MISO", 27), ("IO1", 29), ("IO3", 31), ("IO5", 37)], 32.6),
              (-1, 28.5, 78.0, [("USBDM", 8), ("LED1", 14), ("SCL", 20), ("SPI_CLK", 26), ("SPI_MOSI", 28), ("IO2", 30), ("IO4", 32), ("IO6", 38)], 24.4),
              (+1, 28.5, 95.0, [("SPI_CS", 25), ("SPI_MISO", 27), ("IO1", 29), ("IO3", 31), ("IO5", 37)], 32.4),
              (-1, 28.5, 95.0, [("SPI_CLK", 26), ("SPI_MOSI", 28), ("IO2", 30), ("IO4", 32), ("IO6", 38)], 24.6)]:
    _t, _v, _g = _LG.fan(*_args, extra=_EXTRA)
    FIXED_TRACKS += _t; FIXED_VIAS += _v; FAN_GAP.append(_g)

# a legyezok teruleten a felso retegen a router ne kossen be (kulonben a legyezo kozepebe csatlakozik, a viakat nem hasznalja)
ROUTE_KEEPOUTS += [(30.1, 73.6, 33.0, 82.3, [0]), (24.0, 73.6, 26.9, 82.0, [0]), (30.1, 94.9, 32.8, 99.0, [0]), (24.2, 94.9, 26.9, 99.0, [0])]
# --- mag <-> radio SPI/IO osszekotes kezzel, "Z" alakban (egy reteg, keresztezes nelkul; a "C" alak mindig keresztezne) ---
# jobb (paratlan) jelek: In2; bal (paros) jelek: B.Cu. Fent a jel a via-oszloptol kifele indul (az also belul), lent fordul at (a felso jel a legalacsonyabban),
# a radio oszlopahoz a masik oldalrol er be (az also jel kivul). Kerulve: ST4 (28.3, 86.2), ST6 (24.8, 91.4), J5 GND via (31.5, 91.1).
_VP = {}
for _n, _p, *_ in FIXED_VIAS: _VP.setdefault(_n, []).append(_p)
def _zpath(net, layer, xc, xz, xi, z, w=0.2):
    (a, b) = sorted(_VP[net], key=lambda p: p[1])          # a = mag oldali, b = radio oldali via
    pts = [a, (xc, a[1]), (xc, z), (xi, z), (xi, b[1]), b]
    return [(net, pts[i], pts[i + 1], w, layer) for i in range(5)]
for _k, _net in enumerate(["SPI_CS", "SPI_MISO", "IO1", "IO3", "IO5"]):
    FIXED_TRACKS += _zpath(_net, 2, 35.6 - 0.6 * _k, None, 30.8 - 0.6 * _k, 90.4 - 0.6 * _k)
for _k, _net in enumerate(["SPI_CLK", "SPI_MOSI", "IO2", "IO4", "IO6"]):
    FIXED_TRACKS += _zpath(_net, 1, 21.2 + 0.6 * _k, None, 26.6 + 0.6 * _k, 89.6 - 0.4 * _k)
# V5 (5 V LDO -> nRF VBUS): In2-n az SPI-koteg mellett (X 36.2) le, a C42 melletti viaval fel
_v5 = [p for n, p, *_ in FIXED_VIAS if n == "V5"][0]
FIXED_TRACKS += [("V5", _v5, (36.2, _v5[1]), 0.2, 2), ("V5", (36.2, _v5[1]), (36.2, 92.6), 0.2, 2), ("V5", (36.2, 92.6), (37.6, 92.6), 0.2, 2),
                 ("V5", (37.6, 92.6), (38.65, 92.6), 0.3)]
FIXED_VIAS += [("V5", (37.6, 92.6))]
# az aljzat ket labsora kozott (a test alatt) ne legyen jel-via / ut: a jelek a legyezo viain mennek
ROUTE_KEEPOUTS += [(27.6, 73.0, 29.4, 83.0, [0, 1, 2]), (27.6, 90.0, 29.4, 100.0, [0, 1, 2])]
# SW1: a ket "1" pad a kapcsoloban ossze van kotve, a DRC miatt a lapon is
FIXED_TRACKS += [("RESET", (34.6, 83.725), (40.6, 83.725), 0.25)]
FAN_REFS = ("J4", "J5")

# ===================== 2026-12-10: EMC kiegeszitesek (Roland jovahagyasa: mindharom) =====================
# 1. kozos modusu fojto a napelem bemeneten (L3, TAI-TECH ACM3225F2SF-102T15, C356828: 1 kOhm @ 100 MHz, ~1 kOhm 868 MHz-en, 1.5 A, 60 V) az FB2 helyett:
#    a napelemkabel mindket ere atmegy rajta (J1.1 mar nem kozvetlen GND, hanem PVN). Tekercsek: 1-2 es 4-3 (adatlap); 90 fokkal forgatva a bal oszlop = 1-2, a jobb = 4-3.
# 2. RC csillapitotag helye a kapcsoloponton (PH - R42 - SNB - C47 - GND), 0402, NINCS beultetve (LCSC nelkul): csak ha a meres csengest mutat.
# 3. 47 pF C0G az akku-sorkapocs mindket laban a GND fele (C45: BAT, C46: BNEG), kozvetlenul a sorkapocs folott.
FILTER_LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sources", "Filter")
PARTS.pop("FB2")
PARTS["L3"] = (FILTER_LIB, 'CMC_TAITECH_ACM3225F2SF', 'CMC 1k@100MHz 1.5A ACM3225F2SF-102T15', 'C356828', 14.9, 3.0, 90)
PARTS["C25"] = PARTS["C25"][:4] + (14.75, 6.05, 0)
PARTS["R42"] = ('Resistor_SMD', 'R_0402_1005Metric', 'DNP snubber R (2.2-10R)', None, 17.45, 19.9, 270)
PARTS["C47"] = ('Capacitor_SMD', 'C_0402_1005Metric', 'DNP snubber C (220p-1n 50V C0G)', None, 17.45, 21.9, 270)
PARTS["C45"] = C06 + ('47pF C0G', 'C1671', 39.5, 41.45, 0)
PARTS["C46"] = C06 + ('47pF C0G', 'C1671', 39.5, 39.85, 0)
NETS["GND"].remove(("J1", "1"))
NETS["PVIN"] = [("J1", "2"), ("L3", "2")]
NETS["PV"] = [("L3", "1") if p == ("FB2", "1") else p for p in NETS["PV"]]
NETS["PVN"] = [("J1", "1"), ("L3", "3")]
NETS["PH"].append(("R42", "1")); NETS["SNB"] = [("R42", "2"), ("C47", "1")]
NETS["BAT"].append(("C45", "2")); NETS["BNEG"].append(("C46", "2"))
NETS["GND"] += [("L3", "4"), ("C47", "2"), ("C45", "1"), ("C46", "1")]
WIDTH["PVN"] = W8
# kezi utak (az routes.json-ba az emc_changes.py teszi at; teljes ujrahuzalozasnal a router rogzitett utkent kezeli)
EMC_TRACKS = [
    ("PVIN", (12.25, 3.0), (13.25, 2.0), 0.8), ("PVIN", (13.25, 2.0), (13.9, 1.5), 0.8),
    ("PVN", (8.9, 3.45), (8.9, 1.9), 0.8, 1), ("PVN", (8.9, 1.9), (9.8, 1.0), 0.8, 1), ("PVN", (9.8, 1.0), (16.85, 1.0), 0.8, 1), ("PVN", (16.85, 1.0), (17.25, 1.4), 0.8, 1),
    ("PVN", (15.9, 1.4), (17.25, 1.4), 0.8),
    ("PV", (13.9, 4.6), (13.15, 4.8), 0.8), ("PV", (13.9, 4.6), (13.975, 6.05), 0.4), ("PV", (12.9, 5.5), (14.0, 6.0), 0.3, 1),
    ("GND", (15.9, 4.6), (15.525, 6.05), 0.4), ("GND", (15.525, 6.05), (15.2, 6.9), 0.3),
    ("PH", (17.45, 18.4), (17.45, 19.42), 0.4), ("SNB", (17.45, 20.38), (17.45, 21.42), 0.3), ("GND", (17.45, 22.38), (17.45, 23.3), 0.3),
    ("BAT", (38.53, 43.2), (39.3, 43.0), 0.4), ("BAT", (39.3, 43.0), (40.275, 42.0), 0.4), ("BAT", (40.275, 42.0), (40.275, 41.45), 0.4),
    ("BNEG", (38.53, 46.54), (40.3, 46.54), 0.3), ("BNEG", (40.3, 46.54), (41.1, 45.74), 0.3), ("BNEG", (41.1, 45.74), (41.1, 40.7), 0.3),
    ("BNEG", (41.1, 40.7), (40.5, 40.1), 0.3), ("BNEG", (40.5, 40.1), (40.275, 39.85), 0.3),
    ("GND", (38.725, 41.45), (38.725, 39.85), 0.3), ("GND", (38.725, 39.85), (38.725, 38.9), 0.3)]
EMC_VIAS = [("PVN", (17.25, 1.4), _PV), ("PV", (12.9, 5.5)), ("GND", (15.2, 6.9)), ("GND", (17.45, 23.3)), ("GND", (38.725, 38.9))]
# a regi huzalozasbol torlendo: (halozat, vegpont) -> minden ut, aminek barmelyik vege itt van; es viak
EMC_DEL_TRACK_ENDS = [("PVIN", (13.6, 2.0)), ("PVIN", (12.25, 3.0)), ("PV", (13.6, 3.55)), ("PV", (13.15, 4.0)), ("PV", (13.75, 5.7)), ("PV", (14.4, 2.8)), ("GND", (16.6, 1.6))]
EMC_KEEP_TRACKS = [("PV", (13.15, 4.8), (10.75, 7.2))]
EMC_DEL_VIAS = [("GND", (16.6, 1.6)), ("PV", (13.75, 5.7)), ("GND", (10.3, 1.3)), ("GND", (17.3, 21.3)), ("GND", (40.7, 40.3)), ("GND", (40.7, 43.3)), ("GND", (40.7, 46.3))]
FIXED_TRACKS += EMC_TRACKS; FIXED_VIAS += EMC_VIAS
SILK_TEXT = [(("+", 12.3, 7.3, 0.8, 0) if t_[:3] == ("+", 13.6, 5.2) else t_) for t_ in SILK_TEXT]      # a "+" jel az L3 / C25 padjaira esett

# ===================== 2026-12-10 (2): zajvedelmi utomunka a tolto korul (Roland: "legjobb belatasod szerint") =====================
# a) 3V3 tesztpont (TP7) ki a tolto arnyekolasa alol: az INA3221 melletti 3V3 viahoz, az also oldalon; a regi 7 mm-es ag torolve.
# b) BQ24650 arammeres Kelvin-bekotese (adatlap 11.1): az SRP/SRN erzekelo ar eddig az L1 padjarol, ill. a SYS gerincrol indult ~8 mm-rel az RSR utan
#    (kb. 5 mOhm rez a 27 mOhm-os soronttel sorban -> ~15 % toltoaram-hiba, homersekletfuggo). Most kozvetlenul az RSR padjainak belso szeletol indul,
#    parban fut, a C12 / C10 / C11 szurokondenzatorok mar csak az erzekelo erre ulnek. Ehhez a CC2 jel az RSR padjai kozul atkerult az In2 retegre (2 via megszunt).
K_TRACKS = [
    ("3V3", (12.15, 46.65), (10.4, 46.65), 0.2, 1),
    ("CC2", (27.5, 14.25), (27.5, 20.05), 0.2, 2), ("CC2", (27.5, 20.05), (28.6, 21.15), 0.2, 2),
    ("SRP", (26.2, 19.6), (26.85, 20.25), 0.2), ("SRP", (26.85, 20.25), (26.85, 22.0), 0.2),
    ("SRP", (26.3, 22.6), (25.6, 23.3), 0.2), ("SRP", (25.6, 23.3), (23.9, 23.3), 0.2), ("SRP", (23.9, 23.3), (23.3, 23.9), 0.2), ("SRP", (23.3, 23.9), (23.3, 24.2), 0.2),
    ("SYS", (28.6, 19.6), (27.405, 20.795), 0.2), ("SYS", (27.405, 20.795), (27.405, 23.2), 0.2), ("SYS", (27.405, 23.2), (26.305, 24.3), 0.2), ("SYS", (26.305, 24.3), (25.0, 24.3), 0.2),
    ("SYS", (24.6, 24.6), (23.4, 25.8), 0.2)]
K_DEL_TRACK_ENDS = [("3V3", (9.95, 36.9)), ("3V3", (5.55, 36.6)), ("CC2", (27.5, 20.05)),
                    ("SYS", (24.05, 27.25)), ("SYS", (23.6, 26.5)), ("SYS", (26.35, 25.65)), ("SYS", (25.15, 24.7)), ("SRP", (23.05, 23.9)), ("SRP", (26.25, 21.9))]
K_DEL_VIAS = [("3V3", (5.55, 36.6)), ("CC2", (27.5, 14.25)), ("CC2", (28.6, 21.15))]
EMC_TRACKS += K_TRACKS; EMC_DEL_TRACK_ENDS += K_DEL_TRACK_ENDS; EMC_DEL_VIAS += K_DEL_VIAS
FIXED_TRACKS += K_TRACKS

# ===================== 2026-12-10 (3): via nem kerulhet forrasztott padra =====================
# A router (pcb_router.py NOVIA) a furat szelet legalabb ennyire tartja minden felso SMD padtol: a via igy a forrasztasgatlo maszk ala kerul (maszknyilas = pad + 0.05).
NOVIA_MARGIN = 0.15
NOVIA_SKIP = [("U1", "17"), ("U8", "11")]         # hutopad (EP): a labnyom sajat hovezeto furatai / szandekos

# ===================== 2026-12-10 (4): rev A kiegeszitesek (Roland: "csinald") =====================
# a) INA3221 arammero csatornak (CH2 = akku, CH3 = terheles): Kelvin-bekotes a sontok (RS2, RS3) padjainak BELSO szeletol (eddig a SYS a pad sarkarol,
#    a BATS / LS tavoli pontrol jott -> tobb % hiba), es bemeneti szuro az adatlap szerint: 2 x 10 ohm sorosan + 1 uF a ket bemenet kozott
#    (fc = 1 / (2 pi * 20 ohm * 1 uF) ~ 8 kHz; a 10 ohm a bemeneti arammal ~0.1 % erositeshibat okoz, adatlap 8.4.2: <= 10 ohm ajanlott).
# b) MPPT munkapont mas panelhez: forraszthato atkotes az also oldalon, az R1-gyel parhuzamos ellenallasokkal (nyitva: 16.9 V, a "12 V-os" panelekhez):
#    JP3 (3 pados): kozep = MPPSET; "6V" oldal zarva: 200k -> R1' = 143.7k -> 5.62 V;  "9V" oldal zarva: 510k -> R1' = 255k -> 9.05 V. (Mindketto zarva: 4.6 V: ne.)
R04 = ('Resistor_SMD', 'R_0402_1005Metric'); C04 = ('Capacitor_SMD', 'C_0402_1005Metric')
SJ = ('Jumper', 'SolderJumper-3_P1.3mm_Open_Pad1.0x1.5mm')
PARTS["R44"] = R04 + ('10R 1%', 'C25077', 14.3, 45.7, 0);  PARTS["R45"] = R04 + ('10R 1%', 'C25077', 14.3, 46.7, 0)
PARTS["R46"] = R04 + ('10R 1%', 'C25077', 19.9, 45.7, 0);  PARTS["R47"] = R04 + ('10R 1%', 'C25077', 19.9, 46.7, 0)
PARTS["C48"] = C04 + ('1uF 25V X5R', 'C52923', 10.65, 50.9, 0)
PARTS["C49"] = C04 + ('1uF 25V X5R', 'C52923', 13.6, 48.35, 270)
PARTS["R43"] = R04 + ('200k 1%', 'C25764', 6.1, 37.9, 270)
PARTS["R48"] = R04 + ('510k 1%', 'C11616', 7.05, 37.9, 270)
PARTS["JP3"] = SJ + ('MPPT select: 1-2 = 6V panel, 2-3 = 9V panel (solder to close)', None, 7.2, 38.6, 0)
BOTTOM |= {"JP3"}
for _n, _old, _new in (("SYS", ("U4", "15"), None), ("SYS", ("U4", "2"), None), ("BATS", ("U4", "14"), None), ("LS", ("U4", "1"), None)): NETS[_n].remove(_old)
NETS["SYS"] += [("R44", "2"), ("R46", "2")]; NETS["BATS"].append(("R45", "2")); NETS["LS"].append(("R47", "2"))
# FIGYELEM: a csatornak helyet csereltek (a huzalozas igy fer el): CH2 (14 / 15 lab) = TERHELES (RS3), CH3 (1 / 2 lab) = AKKU (RS2). A firmware-ben igy kell cimkezni.
NETS["I3P"] = [("R44", "1"), ("C49", "1"), ("U4", "2")];  NETS["I3N"] = [("R45", "1"), ("C49", "2"), ("U4", "1")]
NETS["I2P"] = [("R46", "1"), ("C48", "2"), ("U4", "15")]; NETS["I2N"] = [("R47", "1"), ("C48", "1"), ("U4", "14")]
NETS["GND"].append(("U4", "17")); NOVIA_SKIP.append(("U4", "17"))       # a hutopad GND-re (adatlap: GND vagy lebego); a 3-as lab ezen at kap GND-t
NETS["PV"] += [("R43", "1"), ("R48", "1")]
NETS["MP6"] = [("R43", "2"), ("JP3", "1")]; NETS["MP9"] = [("R48", "2"), ("JP3", "3")]
NETS["MPPSET"].append(("JP3", "2"))
SILK_BACK = [(SILK_BACK[0][0].replace("MPPT 16.9V   OVP", "MPPT 16.9V (JP3: 9V / 5.6V)  OVP"),) + SILK_BACK[0][1:], ("6V", 5.9, 40.5, 0.8), ("9V", 8.5, 40.5, 0.8)]

# ===================== 2026-12-10 (5): gyartas elotti atnezes (valos hibatapasztalatok alapjan) =====================
# a) RAK13302 (VD) adatlap labkiosztas: WisIO 5 = NC, 6 = 3V3_S (a modul 3,3 V tapja). Eddig csak az 5-os volt bekotve -> a radio tap nelkul maradhatott volna.
#    Mindketto a 3V3R-re (allando 3,3 V). A mag aljzatan a 6-os (3V3) es a 3-as (GND) is bekotve.
NETS["3V3R"].append(("J5", "6")); NETS["3V3C"].append(("J4", "6")); NETS["GND"].append(("J4", "3"))
# b) 6 V / 9 V-os panelmod: a bemeneti soros elemek feszultsegesese tul nagy volt (Q3 SI2309CDS 450 mOhm @ 4,5 V; D1 SS210 0,85 V @ 2 A).
#    Q3 -> WST03P06 (60 V, 110 mOhm @ 10 V), D1 -> SS34 (40 V, 0,55 V @ 3 A; zaroiranyban legfeljebb az USB 9 V-ja jut ra). Labkiosztas / tok azonos.
PARTS["Q3"] = PARTS["Q3"][:2] + ("WST03P06", "C105166") + PARTS["Q3"][4:]
PARTS["D1"] = PARTS["D1"][:2] + ("SS34", "C8678") + PARTS["D1"][4:]

# ===================== 2026-12-10 (6): bevett gyakorlat szerinti kiegeszitesek (Roland: "mindet") =====================
# 1. Tolto tiltasa a firmware-bol: Q10 N-FET az MPPSET-et a GND-re huzza (< 75 mV = toltes tiltva, a BQ24650 alvo aramra all: TI SLVA829).
#    Kapu: WisBlock IO7 (mag aljzat 24), R49 100k lehuzassal -> ha a lab lebeg vagy az MCU nem kap tapot, a toltes ENGEDELYEZVE van.
# 2. STAT1 / STAT2 (nyitott kollektoros) tesztpont az also oldalon (TP14, TP15): aktiv = GND-re zar.
# 3. Napelemfeszultseg-oszto (R34 / R35) a D1 ELE (PV): ejjel nem fogyaszt az akkubol (eddig ~0,4 mA a PVD-n at).
# 4. C50 100 nF az MPPSET-en (zajszures, TI E2E ajanlas).
# 5. Kulso NTC kapocs vedelme: R52 1k sorosan + D9 ESD dioda (5 nA szivargas) a kapocsnal.
# 6. NTC ablak: R9 47k -> 39k, R10 220k -> 160k: hideg 1,7 C, meleg leallas 45,6 C (ujraindulas 42,6 C). Li-ion toltes: 0..45 C.
# 7. Mag aljzat 2-es lab (VBAT) bekotve.
PARTS["Q10"] = ('Package_TO_SOT_SMD', 'SOT-723', 'RUM002N02 N-FET', 'C250130', 22.4, 38.5, 180)
PARTS["R49"] = R04 + ('100k 1%', 'C25741', 22.4, 40.0, 180)
PARTS["C50"] = C04 + ('100nF 16V', 'C1525', 11.05, 33.3, 0)
PARTS["R52"] = R04 + ('1k 1%', 'C11702', 32.4, 53.15, 270)
PARTS["D9"] = ('Diode_SMD', 'D_SOD-882', 'PESD5V0S1BL', 'C84374', 32.5, 51.25, 270)
PARTS["TP14"] = TPF + ("STAT1", None, 11.2, 31.2, 0); PARTS["TP15"] = TPF + ("STAT2", None, 13.65, 32.5, 0); BOTTOM |= {"TP14", "TP15"}
PARTS["R9"] = PARTS["R9"][:2] + ('39k', 'C23153') + PARTS["R9"][4:]
PARTS["R10"] = PARTS["R10"][:2] + ('160k', 'C22813') + PARTS["R10"][4:]
NETS["MPPSET"] += [("C50", "1"), ("Q10", "3")]
NETS["CHGOFF"] = [("J4", "24"), ("Q10", "1"), ("R49", "1")]
NETS["GND"] += [("C50", "2"), ("Q10", "2"), ("R49", "2"), ("D9", "2")]
NETS["STAT1"] = [("U1", "3"), ("TP14", "1")]; NETS["STAT2"] = [("U1", "5"), ("TP15", "1")]
NETS["TSX"].remove(("J3", "1")); NETS["TSX"].append(("R52", "2")); NETS["TSXT"] = [("J3", "1"), ("D9", "1"), ("R52", "1")]
NETS["PVD"].remove(("R34", "1")); NETS["PV"].append(("R34", "1"))
NETS["OUTF"].append(("J4", "2"))
SILK_BACK = [(SILK_BACK[0][0].replace("charge 2.5..42C", "charge 2..45C"), 21.0, 24.4, 0.8)] + SILK_BACK[1:] + [("ST1", 9.1, 31.2, 0.8), ("ST2", 15.7, 32.5, 0.8)]
SILK_BACK = [(SILK_BACK[0][0].replace("MPPT 16.9V (JP3: 9V / 5.6V)  OVP cut-off 29.6V   USB-C PD 9V", "MPPT 16.9V (JP3: 9V / 5.6V)  OVP 29.6V  USB-C 9V"),) + SILK_BACK[0][1:]] + SILK_BACK[1:]
SILK_TEXT = [(("NTC", 33.9, 52.3, 0.8, 90) if t_[0] == "NTC" else t_) for t_ in SILK_TEXT]
