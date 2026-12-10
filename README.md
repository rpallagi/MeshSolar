# MeshSolar – all-in-one solar repeater board for RAK3401 + RAK13302

**Status: design for review. Fully routed in KiCad, DRC clean (0 errors, 0 unconnected), JLCPCB production files included. Not manufactured or tested yet.**

Magyar leírás: [README.hu.md](README.hu.md)

## Why

Winters in Hungary are bad for solar nodes. The factory solar nodes go flat within a few days and cannot really be upgraded: even with a bigger battery, the tiny panel never keeps up. This board replaces the RAK19007 base board and the solar charger with one PCB, built around cheap, common **"18 V" panels** instead of rare and expensive 5–6 V ones.

**Why the RAK13302?** Not for the power. It is used for its LNA and SAW filter, which in my judgement give much better receive performance than any other module I could find. The module is intended to be **set well below its 1 W maximum, to stay within the legal limit (about 12 dBm in my case; check your local regulations)**. The board can carry the full 1 W, but does not need to.

## What it is

One 4-layer PCB, 42 × 128 mm. The RAK3401 core and the RAK13302 module (battery-powered version, using its own LNA and SAW filter, no external 5 V needed) plug into WisBlock sockets, no soldering of the modules.

## Block diagram

```mermaid
flowchart LR
  subgraph IN["Inputs"]
    PV["Solar panel<br/>Vmp &gt; 17 V, Voc &lt; 29 V"]
    USB["USB-C<br/>PD 9 V (CH224A)"]
  end

  subgraph CHG["Charger zone (shield can)"]
    PVP["Common-mode choke + TVS<br/>over-voltage cut-off 29.6 V"]
    UPF["Polyfuse 1.5 A + TVS"]
    MPPT["BQ24650 MPPT charger<br/>~1.5 A, shunt, INA3221 sense"]
  end

  subgraph BATT["Battery path"]
    BMS["1S BMS<br/>DW01A + 2x FS8205A<br/>reverse-polarity FET"]
    CELLS[("Li-ion cells<br/>fuse 5 A")]
    NTC["NTC 100k B4250<br/>onboard or external (JP2)"]
    LVD["Low-voltage disconnect<br/>off 3.2 V / on 3.65 V"]
    FILT["Ferrite 6 A + 100 uF"]
  end

  subgraph RADIOZONE["Digital and radio zone"]
    LDO["TPS7A2033<br/>low-noise 3.3 V"]
    CORE["RAK3401 core<br/>nRF52840"]
    RAD["RAK13302 radio<br/>SX1262 + LNA + SAW + PA"]
    LDO5["HT7550 5 V LDO<br/>USB sense for nRF"]
  end

  subgraph MON["Monitoring on I2C"]
    INA["INA3221<br/>V / I"]
    SHT["SHT40<br/>temp / humidity"]
    RTC["RV-3028 RTC<br/>own 3.3 V LDO"]
  end

  PV --> PVP --> MPPT
  USB --> UPF --> MPPT
  UPF --> LDO5 --> CORE
  USB -. "D+ / D-, ESD" .-> CORE
  NTC --> MPPT
  MPPT --> BMS --> CELLS
  MPPT --> LVD
  CELLS --> LVD
  LVD --> FILT
  FILT -->|"VBAT"| CORE
  FILT -->|"VBAT"| RAD
  FILT --> LDO
  LDO -->|"3.3 V via ferrite"| CORE
  LDO -->|"3.3 V via ferrite"| RAD
  CORE <-->|"SPI, IO1-IO4, BUSY, DIO1"| RAD
  LDO --> INA
  LDO --> SHT
  CELLS --> RTC
  CORE <-->|"I2C"| INA
  CORE <-->|"I2C"| SHT
  CORE <-->|"I2C"| RTC
```

The charger (the only switching converter) is at one end of the board, the radio at the other, with a GND via fence between them. The battery feeds the RAK modules directly through the low-voltage disconnect and a ferrite filter. Simplified: bias, test points and small passives are left out.

## Design goals

- **Low RF noise for the radio.** The MPPT charger is the only switching converter on the board. It sits under a shield can at the far end from the radio. Solid ground plane (layer 2), GND via fence between the zones, a low-noise 3.3 V LDO (TPS7A2033), ferrite filtering on the module supply, no traces under the radio module. Cables are treated as antennas: a common-mode choke (about 1 kΩ at 868 MHz) on both solar wires, 47 pF to ground on both battery terminals, and an unpopulated RC snubber footprint on the switch node in case ringing shows up in measurement. The charger's current-sense lines are Kelvin-routed as a pair straight from the sense resistor pads, and no 3.3 V trace runs under the charger shield except the two pull-ups that belong there.
- **Battery protection in cold and heat.** Charging only between about 2 °C and 45 °C (100 k NTC, onboard or external, selected with a jumper). No NTC connected means no charging, by design.
- **Real solar panels.** BQ24650 MPPT charger, about 1.5 A. Works with common "18 V" panels (36 cells): Vmp above 17 V, Voc below 29 V (MPPT set to 16.9 V). For smaller panels, solder jumper JP3 on the bottom side moves the MPPT set-point: bridge the "6V" side for 6 V panels (about 5.6 V), or the "9V" side for 9 V panels (about 9.0 V); never both. Over-voltage cut-off at 29.6 V. Panels with 24 V nominal (60/72 cells) do not fit.
- **USB-C PD, 9 V**, for faster charging, plus USB data to the nRF52840 for firmware flashing and serial console.
- **Unprotected industrial cells.** 1S BMS (DW01A + 2× FS8205A), low-voltage disconnect (off at 3.2 V, back on at 3.65 V), reverse-polarity protection, fuse.
- **Charger control and status (rev A):** WisBlock IO7 high switches the charger off (Q10 on MPPSET; a pull-down keeps charging on by default, so stock firmware works unchanged). STAT1 / STAT2 are on bottom test pads ST1 / ST2. The external NTC terminal has a 1 kΩ series resistor and an ESD diode. Calculated values, nothing measured yet.
- **Telemetry:** INA3221 (current/voltage), SHT40, RTC on I2C. INA3221 channels: CH1 = panel voltage, CH2 = load current (RS3), CH3 = battery current (RS2). Both current channels have Kelvin sense taps at the shunt pads and a 10 Ω + 10 Ω + 1 µF input filter (about 8 kHz). The battery divider matches the RAK19007 (1 MΩ / 1.5 MΩ on AIN0), so stock MeshCore firmware reads the battery level.
- **Status LED** on the RAK LED1 pin, like on the RAK19007.

The board is this narrow because it was designed to slide into an aluminium solar-panel mounting bracket. A panel + board + 4 × 21700 all-in-one is possible too. Change it freely.

Not planned: a PoE version (it should be a separate board).

## Open questions / review wanted

- RF layout and noise, especially the charger–radio separation.
- Power path: the BMS, LVD switch, 5 A fuse and ferrite are sized for the module's full 1 W transmit (about 1.4–1.9 A from the battery, my estimate, not measured). At the intended low power there is a large margin.
- Energy budget (battery and panel size for a Hungarian winter) at the low transmit power: not yet calculated or measured.
- Firmware: stock MeshCore `RAK_3401` works on the pins, but the INA3221 needs a build flag for the 20 mΩ shunts, and the configured TX power may not equal the antenna power with the RAK13302. See [firmware/README.md](firmware/README.md).
- Check the JLCPCB assembly preview: rotation of the two WisBlock sockets (J4, J5) and fuse F2.
- Anything I got wrong.

## Before ordering

- The WisBlock socket (TXGA FBB04004-F40S1003K6M, LCSC C691131, 2 pcs) was out of stock at JLCPCB and LCSC on 2026-12-10. It is RAK's own connector; Hirose DF40 does not mate.
- Vias in solder pads: all 182 have been moved beside their pads, so every via hole is at least 0.15 mm from pad copper and covered by solder mask. 168 were moved by `scripts/via_pullout.py`; the last 14 needed nearby traces redrawn by hand (`scripts/via_manual.py`), and C29 moved 0.4 mm. Check with `scripts/via_pad_check.py` (reports 0). The two thermal pads (BQ24650, CH224A) keep their vias on purpose. Plain tented vias are enough; filled vias are no longer needed.
- `scripts/jlc_rotation_check.py` checks every placement row against the JLCPCB/EasyEDA footprint (source: JLCEDA/EasyEDA official library, https://easyeda.com, https://lceda.cn). All 142 rows pass; the shield has no library footprint.
- Pre-order review against other people's field failures (TI E2E, RAK forum, MeshCore/Meshtastic issues, JLCPCB notes): see `TODO.md`. It led to two fixes: the RAK13302 3.3 V pin (WisIO pins 5 and 6 are now both powered, RAK's documents disagree on which one it is) and lower-drop parts in front of the charger.
- Pinouts were checked against the datasheets of the exact LCSC parts. Nothing has been built or measured yet.
- Do not accept automatic part substitutions at the assembler; compare any replaced line with the BOM. Running from USB without a battery is not supported.
- Open items and the first-board bench checklist are in [TODO.md](TODO.md).
- Interactive BOM for hand rework: download `previews/meshsolar_ibom.html` and open it in a browser (made with InteractiveHtmlBom, MIT licence; regenerate with `generate_interactive_bom.py pcb/meshsolar.kicad_pcb --include-tracks --include-nets`).

## Folders

| folder | content |
|---|---|
| `pcb/` | the board: KiCad PCB, `jlcpcb/` (Gerber, BOM, CPL) |
| `previews/` | board renders (the 3D renders predate the Dec 10 EMC additions; `meshsolar_emc_top_bare.png` is the current bare board) |
| `firmware/` | notes on running MeshCore on this board |
| `scripts/` | Python scripts that generate, route and export the board |
| `sources/` | footprints, socket model, and the earlier v3.5 board this started from |

Directory and file names are in English. Comments, variable names and console messages inside the scripts are still in Hungarian, and so are the JSON keys they exchange; the detailed design log is in `README.hu.md`. To rebuild the board: `cd scripts; PCB_DESIGN=meshsolar_design python3 pcb_build.py ../pcb ../pcb/routes.json` (needs KiCad 10 with its Python module).

## License

Hardware design: [CERN-OHL-P-2.0](LICENSE) (permissive). The WisBlock socket symbol/footprint in `sources/suntastic_wisblock_socket/` comes from [snorkman88/suntastic](https://github.com/snorkman88/suntastic) under Apache-2.0 (own LICENSE in that folder).
