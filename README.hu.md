# MeshSolarAllinOne

English description: [README.md](README.md). A mappák és fájlok neve angol (2026-12-10 óta: `pcb/`, `scripts/`, `sources/`, `previews/`; a környezeti változó `PCB_DESIGN`); a scriptek belső megjegyzései és üzenetei magyarok maradtak.

Teendők és az első lapok bemérési listája: [TODO.md](TODO.md) (angolul és magyarul).

> A RAK13302-t a beépített LNA-ja és SAW szűrője miatt használom, nem a teljesítménye miatt: a tervezett adási teljesítmény jóval az 1 W alatt, a jogi határon belül lesz (nálam kb. 12 dBm). Angol leírás: [README.md](README.md)

Egy lapos napelemes MeshCore/Meshtastic node: a Solar MPPT controller PCB v3.5 utódja, amely a RAK19007 alaplapot is kiváltja.
A RAK modulok (RAK3401 core + RAK13302 1 W rádió) a JLC által beültetett WisBlock-aljzatokba dugva, forrasztás nélkül.

## Eldöntve (Roland, 2026-12-02)
- Csak RAK modulok, a RAK13302 saját LNA-ját + SAW szűrőjét használjuk (nincs külön LNA / szűrő).
- RAK13302 **akkumulátoros** változat (Battery Powered, „800MHz for EU868”) – kevesebb zaj, nem kell neki 5 V boost.
- Projekt neve MeshSolarAllinOne (nem „v4”).

## Mappák
| mappa | mi van benne |
|---|---|
| `sources/v3.5_baseline/` | a Solar MPPT controller PCB v3.5 változatlan másolata (commit f3403ae) – ebből indulunk |
| `sources/suntastic_wisblock_socket/` | WisBlock-aljzat KiCad rajzjel + lábnyom + STEP (Apache-2.0, lásd NOTICE.md) |
| `scripts/` | a v3.5 generáló/router/gyártási scriptjei másolatban |
| `previews/`, `korabbi_verziok/` | később |

## Tények (ellenőrizve 2026-12-02)
- RAK bolt: RAK13302 15 $ (800MHz for EU868; Battery Powered / External 5V), RAK3401 9,90 $.
- Aljzat: TXGA FBB04004-F40S1003K6M, C691131, Extended, Economic PCBA-ban is mehet; JLC készlet 0 → előrendelés/consign, min. 19 db.
- RAK13302: SKY66122-11 (RX LNA ~16 dB, NF ~2.5 dB az adatlap szerint), SAW szűrő (Meshtastic leírás).
- RAK19007: nincs rajta 5 V-os boost; 3.3 V-ot step-down konverter csinál az akkuból/töltőből (max 750 mA). Core 40 tűs aljzat: VBAT 1–2, GND 3–4/39–40, 3V3 5–6, VBUS 9.

## Lépések
- **2026-12-02, 5 V kivéve** (`scripts/meshsolar_design.py`, `pcb/`): U7 TPS61023, L2, C17, C18, C19, C20 (470 µF), R27, R28, R36, JP1, az 5 V tesztpont és a feliratok.
  LOAD (LVD kapcsoló után) → FB1 ferrit → OUT. Indok: a RAK13302 VD akkus változata VBAT-ról saját SGM66051 boosttal csinál 5 V-ot a PA-nak,
  IO2 (WisIO 30. láb) kapcsolja; az SX1262 a 3V3 lábról (5) él (RAK VD kapcsolási rajz).
  Ellenőrzés: a v3.5 nyomvonalakkal építve a DRC csak a LOAD szakadást jelzi (a JP1 helye), minden más összeköttetés ép. Új elrendezés még nincs.
- RAK13302 WisIO lábak (kapcsolási rajz): VBAT 1–2, GND 3–4/39–40, 3V3 5 (6 NC; az adatlap-táblázat szerint fordítva: 5 NC, 6 3V3_S, ezért a lapon mindkettő be van kötve), EX_5V→dióda→VBUS 9, VDET 22 (NC), SPI 25–28, IO1 29 / IO3 31 (PA vezérlés), IO2 30 (boost EN), NRESET 32, BUSY 37, DIO1 38.

## Döntések 2026-12-02 (2.)
- 1–11 jóváhagyva: J5/J8 I2C ki (I2C közvetlenül a RAK 19/20 lábra), J4 OUT ki, LED1/LED2 ki, RT1+JP2 ki; be: 3V3 LDO (TPS7A2033PDBVR C2862740, 300 mA, 10 µVrms),
  USB D+/D− a RAK-hoz (+ESD), 5 V LDO a RAK VBUS lábára (HT7550-1 C16106, 30 V be) – a 9 V PD megmarad; reset gomb (RAK19007: gomb GND-re + 100 nF);
  akku-osztó 1M/1.5M a RAK AIN0 (21) lábára (RAK19007 R3/R4); WisBlock rögzítés: 7 db RAK press-fit M1.2 távtartó (Ø2.13 furat, Ø3.2 pad; RAK „Custom PCB accessory Kit” 1.60 $ / 10 db + csavar);
  GND via-kerítés a zónák között.
- BMS marad (ipari cellák védelem nélkül). Nincs külső I2C. LED: 1 db zöld a RAK LED1 (14) lábán, 19007-mintára (VBAT–4.7k–LED–NPN), a firmware villantja.
- Alaprajz-javaslat: `previews/floorplan_proposal_v1.png` (42 × ~128 mm) – jóváhagyásra vár.
- RAK19007 geometria (STEP + rajz): core aljzat (22.0, 28.2), IO aljzat (50.5, 23.2) vízszintes; core csavarok (13.8/30.2, 2/28), IO csavarok (46.9,19.5) (58.0,23.5) (52.0,2.25);
  RAK13302 saját Ø2.8 furatai a modulon (30,2),(30,23) → alaplapon (75.0, 2.4/23.4). RAK3401: VBAT→nRF DC-DC, 3V3→flash; RST-n 10k/100nF a modulon.

## Huzalozott panel (2026-12-03)
- Kész: `pcb/meshsolar.kicad_pcb`, 42 × 128 mm, 4 réteg. DRC: 0 hiba, 0 bekötetlen (csak 4 db starved_thermal figyelmeztetés, mint a korábbi lapokon).
  Gyártás: `pcb/jlcpcb/` (gerber zip, BOM, CPL). Képek: `previews/meshsolar_routed_top.png` / `_bottom.png`.
- Döntések (Roland, 2026-12-02/03):
  - NTC: 1×3 tüske + jumper (JP2, C49257): 1–2 = beépített NTC (RT1, az SHT40-sarokban, a legmesszebb a meleg alkatrészektől), 2–3 = külső NTC a sorkapcson.
  - LED: a RAK LED1 (14) lábról közvetlenül 1k-n át (a tranzisztor, R8, R27 kimaradt).
  - Akkuosztó szűrő: 100 nF (nem 22 µF).
  - USB VBUS polyfuse: F2 mSMD150-16V 1,5 A (C70122, 1812) közvetlenül a USB-C után; utána jön a TVS (D8), a töltő, a CH224A és az 5 V LDO.
  - Reset: C43 kimaradt, a RAK3401 modulon már van 10k + 100 nF a RST lábon.
  - Adáskori áram (RAK13302 1 W, ~1,4–1,9 A csúcs): az akkuág méretezése elég (BMS 2× FS8205A, DW01A old ~6 A-nél; Q7 AO3416 6,5 A; LVD Q6 DMP2035U; RS3 20 mΩ 1 W;
    F1 5 A; FB1 6 A; C24 100 µF az OUTF-en). A 1,5 A-es F2 csak a USB-ágban van, a rádióáramot nem érinti. Külön puffer-kondenzátor a rádió mellé nem kell (C33 10 µF az IO-aljzatnál).
- Aljzat 1-es láb: három forrás (RAK IO-sablon, RAK19007 rajz, RAK19007 STEP szitanyomat) egyezik; a suntastic lábnyomban a két lábsor fel van cserélve,
  ezért saját lábnyom: `sources/WisBlock.pretty/RAK_WisBlock_Socket_40P_0.4mm.kicad_mod` (+ `RAK_Standoff_Hole_2.13`, pad 2,7 mm).
- Huzalozás: 0,4 mm-es osztás → legyező kivezetés 0,8 mm-es via-oszlopra (`scripts/socket_fanout.py`); a mag↔rádió 10 jele kézzel „Z” alakban
  (páratlanok In2, párosak B.Cu, `meshsolar_design.py` végén); router: `NYAK_PARTIAL=1` hibakereső mód, legyezős aljzatnál a cél a legyező via;
  utófeldolgozás: `python3 scripts/routes_postprocess.py pcb/routes.json` (tartólyuk melletti GND viák törlése).
- Rendelés előtt: a JLC beültetési előnézetben ellenőrizni a J4/J5 aljzat és az F2 forgatását.

## EMC kiegészítések (2026-12-10)
- Indok: a kábelek (napelem, akku) antennaként kisugározhatják a töltő kapcsolási zaját a rádió antennája mellett; a lapon belüli szűrés ezt nem fogja meg.
- **L3 közös módusú fojtó** a napelem bemenetén az FB2 ferrit helyett: TAI-TECH ACM3225F2SF-102T15 (C356828), 1 kΩ @ 100 MHz, az adatlap görbéje szerint 868 MHz-en is kb. 1 kΩ, 1,5 A, 60 V.
  A napelem − ága (J1.1) már nem közvetlen GND, hanem a fojtón át (PVN háló, az alsó rétegen megy a fojtóhoz). Tekercsek: 1–2 és 4–3 (adatlap), saját lábnyom: `sources/Filter.pretty`.
- **RC csillapítótag helye** a kapcsolóponton (PH – R42 – C47 – GND, 0402, a Q1 és az L1 között): **nincs beültetve**. Csak akkor kell, ha a mérés csengést mutat (kiindulás: 4,7 Ω + 470 pF C0G 50 V).
- **C45, C46: 47 pF C0G** az akku-sorkapocs + és − lábán a GND felé, a sorkapocs fölött.
- A meglévő huzalozás megmaradt, csak a három helyen változott (`scripts/emc_changes.py`, a kézi utak a `meshsolar_design.py` végén). DRC: 0 hiba, 0 bekötetlen, ugyanaz a 4 starved_thermal figyelmeztetés.
- A lap ezen a gépen KiCad 10.0.8-cal (Linux) épült újra; a változatlan lap itt is ugyanazt a DRC-eredményt adta.
- Rendelés előtt: a JLC előnézetben az L3 forgatását is ellenőrizni (a két tekercs a lap hosszirányában fusson: bal oszlop PVIN→PV, jobb oszlop PVN→GND).

## Töltő körüli utómunka (2026-12-10, második kör)
- **3,3 V tesztpont (TP7) áthelyezve** a töltő árnyékolása alól az INA3221 mellé (10,4 / 46,65, alsó oldal). A régi, 7 mm-es 3,3 V ág a töltő zónájában megszűnt.
- **A töltő árammérése Kelvin-bekötést kapott** (TI BQ24650 adatlap, 11.1 fejezet). Eddig az SRP érzékelő ér az L1 padjáról, az SRN a SYS gerincről indult kb. 8 mm-rel a mérőellenállás (RSR, 27 mΩ) után; a közbeeső réz (számolva kb. 5 mΩ) hozzáadódott a méréshez, vagyis a töltőáram becsülten ~15 %-kal a tervezett alatt lett volna, hőmérsékletfüggően. Most mindkét ér közvetlenül az RSR padjainak belső széléről indul, párban fut, a C12 / C10 / C11 szűrőkondenzátorok csak az érzékelő éren ülnek.
- Ehhez a **CC2 jel** (USB-C) az RSR padjai közül átkerült az In2 rétegre; két via megszűnt.
- Alkatrész nem változott (BOM / CPL azonos). DRC: 0 hiba, 0 bekötetlen, ugyanaz a 4 starved_thermal.
- Nem változott, ismert eltérés: az adatlap külön analóg és táp földet kér egy pontban összekötve; itt egy közös, megszakítatlan földsík van (In1), az IC hőpadja viákkal erre ül. Négyrétegű lapon ez bevett megoldás, de mérés nem igazolta.

## Gyártás előtti ellenőrzés (2026-12-10)
Elvégezve, eredménnyel:
- **Lábkiosztások adatlapból** (az LCSC-szám szerinti gyártó adatlapja): mind a 13 IC és a 6 tranzisztor egyezik a kapcsolással (BQ24650, CH224A, CJ431, DW01A, FS8205A, TLV3011, XC6206, HT7550, TPS7A20, INA3221, RV-3028, SHT40, USBLC6; SI2309CDS, AO3416, DMP2035U, AO4882, MMBT5401, MMBT3904). Diódák, LED-ek polaritása rendben. Az FS8205A adatlapja nem ír lábszámot, csak rajzot (a szokásos számozással egyezik).
- **Számítások újraszámolva:** töltési végfeszültség 4,155 V, MPPT 16,9 V, töltőáram 1,48 A, OVP 29,6 V, LVD 3,19 / 3,65 V, NTC-ablak 2,5 °C … 39 °C (indulás) / 42 °C (leállás). Feszültségtűrések rendben (FET-ek, kondenzátorok, TVS-ek, biztosítók).
- **JLC beültetési forgatások gépi ellenőrzése** (`scripts/jlc_rotation_check.py`: a JLC/EasyEDA lábnyomot a CPL szerinti helyre teszi és a lap padjaival veti össze). **4 hibát talált és javítva:** U12 (3,3 V LDO) és U13 (5 V LDO) 180°-kal, U11 (USB ESD) 90°-kal, JP2 tüskesor 90°-kal + eltolva lett volna beültetve. Most mind a 128 sor egyezik (az árnyékolóhoz nincs JLC lábnyom, az négyzetes, szimmetrikus).
- **Készlet (JLC, élő lekérdezés):** a zöld LED (C72043) megszűnt → ugyanaz a típus másik tekercsről: C2986059. **A WisBlock aljzat (C691131, 2 db) a JLC-nél és az LCSC-nél is 0 db** – ez a RAK saját csatlakozója (TXGA FBB04004-F40S1003K6M), a Hirose DF40 NEM jó helyette. Árnyékoló (C4365392): 128 db.
- **DRC** (KiCad 10.0.8): 0 hiba, 0 bekötetlen, 4 ártalmatlan starved_thermal. Gerber: 4 rézréteg + maszk + paszta + szita + körvonal, furatszámok egyeznek a lappal.
- Hátoldali felirat: „12V panel” → „18V panel (Vmp > 17V)”.

- **rev A kiegészítés (2026-12-10):**
  - **Árammérő (INA3221):** a két árammérő csatorna érzékelő vezetéke most közvetlenül a söntök (RS2, RS3) padjainak belső széléről indul (Kelvin-bekötés; eddig a pad sarkáról, illetve távoli pontról jött, ami több % hibát adott volna), és bemeneti szűrőt kapott: 2 × 10 Ω + 1 µF csatornánként (kb. 8 kHz). **A csatornák helyet cseréltek:** CH1 = napelemfeszültség, CH2 = terhelés árama (RS3), CH3 = akku árama (RS2). A chip hűtőpadja GND-re került.
  - **MPPT más panelhez:** JP3 forrasztható átkötés az alsó oldalon. Nyitva: 16,9 V („12 V-os”, 36 cellás panelek). „6V” oldal összeforrasztva: kb. 5,6 V (6 V-os panelek). „9V” oldal összeforrasztva: kb. 9,0 V (9 V-os panelek). A kettőt egyszerre nem szabad zárni.
  - Új alkatrészek: R44–R47 (10 Ω), C48, C49 (1 µF), R43 (200 kΩ), R48 (510 kΩ), mind 0402. Számolt értékek, mérés még nincs.

- **Bevált gyakorlat szerinti pótlások (2026-12-10, mind a hét; számolt értékek, mérés még nincs):**
  - **Töltő letiltása a vezérlőből:** Q10 (RUM002N02) az MPPSET lábat GND-re húzza, ha a WisBlock IO7 (mag aljzat 24-es láb, CHGOFF) magas. R49 100 kΩ lehúzó: ha a láb lebeg vagy a firmware nem kezeli, a töltés engedélyezve marad. Ezzel megszüntethető a szürkületi 6–7 mA fogyasztás, és távolról újraindítható a beragadt töltő (firmware kell hozzá).
  - **Töltőállapot:** STAT1 / STAT2 az alsó oldalon „ST1” / „ST2” mérőponton (nyitott kollektoros, aktív = GND; felhúzó nincs a lapon).
  - **Panelfeszültség-osztó (R34/R35)** a D1 elé került (PV): éjjel nem fogyaszt az akkuról. A mért érték így a panel kapocsfeszültsége.
  - **C50 100 nF** az MPPSET lábon, a töltő IC mellett.
  - **Külső NTC kapocs védelme:** R52 1 kΩ sorosan + D9 (PESD5V0S1BL) a GND felé. Az 1 kΩ kb. 0,3 °C hibát ad 45 °C-nál (számolt).
  - **NTC-ablak:** R9 39 kΩ, R10 160 kΩ → töltés kb. 2 °C és 45 °C között (visszakapcsol kb. 43 °C-nál). Hátoldali felirat frissítve.
  - **Mag aljzat 2-es láb** (második VBAT érintkező) bekötve.
  - A fölöslegessé vált PVD vezetékág törölve. DRC: 0 bekötetlen, csak a régi starved_thermal. 142 beültetési sor, mind egyezik a JLC lábnyommal (az árnyékolót szemre kell nézni).

- **Gyártás előtti átnézés (2026-12-10), mások valós hibái alapján** (TI fórum, RAK fórum, MeshCore / Meshtastic hibajegyek, JLCPCB leírások; részletek a `TODO.md`-ben):
  - **RAK13302 3,3 V-os táplába:** a RAK adatlap-táblázata szerint a WisIO 6-os láb a táp (5 = NC), a korábban használt kapcsolási rajz szerint az 5-ös. Eddig csak az 5-ös volt bekötve; most mindkettő 3,3 V-on van. A mag aljzatán a 6-os (3V3) és a 3-as (GND) is bekötve.
  - **Q3 → WST03P06, D1 → SS34:** kisebb feszültségesés a töltő előtt, főleg 6 V / 9 V-os panelnél. Lábnyom változatlan.
  - Nem változott, de tudni kell: a BQ24650 szürkületkor pár mA-t fogyaszt az akkuból (TI SLVA829); a DW01A az akku első rákötése után csak töltőre (USB / nap) ébred; akku nélkül a töltő „leng" a próbapadon.

Ismert, nem javított pontok:
- **Via a forrasztópadban (javítva, 2026-12-10):** eredetileg 182 furat ért SMD padba vagy annak maszknyílásába (57 a pad belsejében). Most egy sem: minden furat széle legalább 0,15 mm-re van a pad rezétől, így lakk alá kerül, nem szívja el a forraszt. 168-at a `scripts/via_pullout.py` húzott ki a pad mellé rövid összekötővel (a harmadik menet rácsos kereséssel, többször megtörő csonkkal is próbálkozik). Az utolsó 14-nél a padot más vezeték zárta körül, ott a környező vezetékeket kézzel kellett átrajzolni (`scripts/via_manual.py`): LVD komparátor (U5), BMS (U2, Q5 – a két lábsor közé 0,5 mm-es furatok kerültek, a BN érzékelő vezeték egy szakasza az alsó rétegre), CH224A (a VBUS végig a felső rétegen, a CFG1 és CC1 a lábsor végén túlra), RTC (a C29 0,4 mm-rel lejjebb került), INA3221 GND, USB bemeneti C23, R41, C31 (a LED1 vezeték a C31 két padja között megy át). A két hűtőpad (BQ24650, CH224A) alatti furatok szándékosan maradtak. Ellenőrzés: `scripts/via_pad_check.py` → 0; DRC 0 hiba, 0 bekötetlen. Sima, lakkal fedett furat elég, tömött furatot nem kell rendelni. Sorrend teljes újrahuzalozás után: router → emc_changes → pcb_build → via_pullout → pcb_build → a kézi lépéseket újra kell tervezni (a `via_manual.py` a mostani huzalozás koordinátáira épül).
- Éjszakai szivárgás: az akku a töltő felső FET-jének diódáján át visszatáplálja a VIN / PVD ágat, ott az R34+R35 (2 × 4,7 kΩ, napelemfeszültség-mérés) kb. 0,35–0,4 mA-t fogyaszt (~10 mAh/nap). Nagyobb ellenállással az INA3221 bemeneti árama miatt pontatlanabb lenne a mérés; maradt.
- D5 (SMF5.0A az akkun): adatlap szerint 5 V-on max. 400 µA szivárgás; 4,2 V-on jóval kevesebb, de mérni kell az első lapon.
- CH224A: a DP/DM lába nincs bekötve (az USB adatvonal az nRF-é) → csak PD-s töltőről kér 9 V-ot, mástól 5 V marad.
- R32 fele (0,4 mm) a RAK3401 széle alá lóg; 0,45 mm magas, a modul 0,8 mm-re ül – elfér.
- PPTC (F2) tartóárama 60 °C-on 0,93 A-re csökken; 9 V-os USB-töltésnél kb. 0,8 A folyik.
- Első lapon kötelező kézi ellenőrzés: a két RAK-aljzat 1-es lába (a modul felrakása előtt multiméterrel: VBAT, 3V3, GND a megfelelő lábon).

## Nyitott, megbeszélendő (egyenként)
1. Tiszta 3.3 V a RAK-nak (kötelező, hiszen a 19007 kimarad) – milyen szabályzó + ferrit.
2. Külső watchdog (TPL5010) – firmware-módosítást igényel.
3. Mi maradhat ki a v3.5-ből (pl. 5 V boost, JP1 jumper).
4. Az IO-aljzat pontos lábkiosztása (a RAK13302 VBAT / EX_5V / SPI / ANT_SW).
5. Laptméret, a RAK13302 túllógása, rögzítőcsavarok.
