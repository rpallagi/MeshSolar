# TODO

Magyarul: lent, a fájl második felében.

Sources for the "lessons from another project" items: the WashTastic node by valzzu
(https://github.com/valzzu/meshtastic-pcbs, CC BY-NC-ND 4.0). Only the lessons from its
issue tracker and changelog were used. No part of that design was copied.

## Checked on 2026-12-10 against problems that project found after manufacturing

| Their problem | Our board | Result |
|---|---|---|
| Battery protection IC: filter capacitor placed before the resistor (their v0.3.5.6 fix) | BATS → R18 (100 Ω) → U2.5, C13 from U2.5 to BN | order is right |
| Protection IC exposed pad on the wrong net, FETs bypassed (issue 5) | DW01A has no exposed pad. BQ24650 and CH224A pads are on GND, INA3221 pad on GND | ok |
| Through-hole and SMD battery connector had opposite polarity (issue 10) | one screw terminal, "+" silk at J2 pin 1 = BAT net | ok |
| Pick-and-place rotation wrong for the charger IC and others (issues 11, 13) | `scripts/jlc_rotation_check.py`, 128 rows pass, shield has no library footprint | ok, shield by eye |
| BOM rows with wrong or missing part numbers, 0603 part on 0402 footprint (issues 11, 16) | all 71 BOM lines compared with the LCSC description (value, voltage, package) | match |
| Board revision on the PCB did not tell which fix was in (issue 9) | "rev A 2026-12" added to the back silkscreen | done |
| Bulk capacitance added later against battery ripple | 100 µF (C24) after the ferrite at the RAK supply, 100 µF (C30) at the RTC backup | present |
| JLC silently replaced an inductor with a non-equivalent one | note added to README "Before ordering" | done |

## Open: design

- [ ] C13 (DW01A supply filter) sits 5.6 mm from U2. Electrically correct, but closer is better. No free space now; revisit if the BMS area is re-routed.
- [x] INA3221 input filter added (2 × 10 Ω + 1 µF per current channel) together with Kelvin sense taps at the shunt pads. Note: channels swapped, CH2 = load, CH3 = battery.
- [x] Solder jumper JP3 (bottom side) for other panels: open = 16.9 V, "6V" side = about 5.6 V, "9V" side = about 9.0 V.
- [ ] Firmware: label INA3221 channels as CH2 = load, CH3 = battery.
- [x] Interactive BOM: `previews/meshsolar_ibom.html` (download and open in a browser). Regenerate after board changes.
- [ ] Translate comments and console messages in `scripts/` to English.
- [ ] Energy budget for winter at 12 dBm.
- [ ] Mounting holes: confirm spacing against the aluminium bracket before ordering.

## Open: ordering

- [ ] WisBlock socket C691131 (2 pcs) was out of stock at JLCPCB and LCSC on 2026-12-10.
- [ ] Do not accept automatic part substitutions from the assembler; compare every replaced line with the BOM.
- [ ] Check the placement preview at JLC by eye, especially SH1 (shield), U1, U4, U8, J4, J5.

## Open: first boards (bench, before a battery is connected)

- [ ] Multimeter: J2 "+" / "−" against the silk, socket pin 1, VBAT, 3V3, GND.
- [ ] Reverse battery with a current-limited supply (100 mA): red LED on, nothing gets warm. In that project a part near the connector got very hot.
- [ ] Deep discharge: let the low-voltage cut-off open (3.19 V), then let the panel recharge. The node must restart by itself at 3.65 V. That project's node did not recover.
- [ ] Battery voltage drop during transmit at 12 dBm and at full power. That project measured about 3.6 W during a 1 W transmit and resets on a weak supply.
- [ ] USB-C: with a PD charger (9 V) and with a plain 5 V port. Expectation: 9 V charges, a 5 V-only port does not charge a nearly full battery. Running from USB without a battery is not supported.
- [ ] Battery voltage reading against a multimeter (1 M / 1.5 M divider), correct the ADC multiplier if needed.
- [ ] Sleep current and one-hour average current with the INA3221.
- [ ] INA3221 current readings against a multimeter on both channels (Kelvin taps and input filter are new in rev A, not measured).
- [ ] MPPT jumper JP3: with the "6V" or "9V" side bridged, the panel voltage under charge should settle near 5.6 V or 9.0 V.
- [ ] Charging stops below 2.5 °C and above 42 °C (NTC), D5 leakage, night leakage through R34/R35.

---

# Teendők (magyarul)

A „másik projekt tanulságai” forrása: valzzu WashTastic nevű eszköze (fenti link, CC BY-NC-ND 4.0).
Csak a hibajegyeik és a változástörténetük tanulságait vettük át, a tervükből semmit.

## 2026-12-10-én ellenőrizve (amit ők gyártás után találtak)

- Akkuvédő chip szűrője: nálunk jó a sorrend (akku → R18 → chip, C13 a chip tápján).
- Hűtőfelület rossz hálózaton: nálunk a töltő és az USB-vezérlő hűtőfelülete GND-n van, az árammérőé szabadon (az adatlap megengedi).
- Fordított akkucsatlakozó: nálunk egy csavaros sorkapocs van, a „+” jel a pozitív lábnál.
- Elforgatott alkatrész a beültetési listában: a 128 sor ellenőrizve; az árnyékolót szemmel kell megnézni.
- Hibás vagy hiányzó cikkszám: mind a 71 sor értéke, feszültsége és tokja egyezik az LCSC leírásával.
- Változatjelölés a lapon: felkerült a hátoldalra („rev A 2026-12”).
- Pufferkondenzátor az akkuágon: megvan (100 µF a RAK tápjánál).

## Nyitott: terv

- C13 közelebb az akkuvédő chiphez (most 5,6 mm), ha a környéket újra kell huzalozni.
- Kész: szűrő az árammérő bemenetein (2 × 10 Ω + 1 µF) és pontos (Kelvin) bekötés a söntöknél. Figyelem: CH2 = terhelés, CH3 = akku.
- Kész: JP3 átkötés az alsó oldalon más panelhez (nyitva 16,9 V; „6V” oldal kb. 5,6 V; „9V” oldal kb. 9,0 V).
- Firmware: az árammérő csatornáit így kell címkézni: CH2 = terhelés, CH3 = akku.
- Kész: interaktív alkatrészlista, `previews/meshsolar_ibom.html` (letöltve, böngészőben nyílik). A lap módosítása után újra kell generálni.
- A scriptek megjegyzéseinek és üzeneteinek angolra fordítása.
- Téli energiamérleg 12 dBm-en.
- Rögzítőfuratok távolsága az alumínium tartóhoz.

## Nyitott: rendelés

- A RAK-foglalat (C691131, 2 db) 2026-12-10-én nem volt raktáron.
- Ne fogadj el automatikus alkatrészcserét; minden cserélt sort vess össze a listával.
- A JLC beültetési előnézetét nézd át szemmel (árnyékoló, U1, U4, U8, J4, J5).

## Nyitott: első lapok (asztalon, akku nélkül kezdve)

- Multiméter: a sorkapocs „+” / „−” jele, a foglalat 1-es lába, VBAT, 3V3, GND.
- Fordított akku áramkorlátos tápról (100 mA): a piros LED világít, semmi nem melegszik.
- Mélykisülés: a lekapcsolás (3,19 V) után napról magától induljon újra 3,65 V-nál.
- Akkufeszültség-esés adás közben 12 dBm-en és teljes teljesítményen.
- USB-C: gyorstöltővel (9 V) tölt; sima 5 V-os portról majdnem teli akkut nem tölt; akku nélkül USB-ről nem üzemel.
- Akkufeszültség-kijelzés összevetése multiméterrel.
- Alvó áram és egyórás átlagáram az árammérővel.
- Töltéstiltás 2,5 °C alatt és 42 °C fölött; D5 és az R34/R35 éjszakai szivárgása.
