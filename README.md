# MeshSolar – all-in-one solar repeater board for RAK3401 + RAK13302

**Status: design for review. Fully routed in KiCad, DRC clean (0 errors, 0 unconnected), JLCPCB production files included. Not manufactured or tested yet.**

Magyar leírás: [README.hu.md](README.hu.md)

## Why

Winters in Hungary are bad for solar nodes. The factory solar nodes go flat within a few days and cannot really be upgraded: even with a bigger battery, the tiny panel never keeps up. This board replaces the RAK19007 base board and the solar charger with one PCB, built around cheap, common **"18 V" panels** instead of rare and expensive 5–6 V ones.

**Why the RAK13302?** Not for the power. It is used for its LNA and SAW filter, which in my judgement give much better receive performance than any other module I could find. The module is intended to be **set well below its 1 W maximum, to stay within the legal limit (about 12 dBm in my case; check your local regulations)**. The board can carry the full 1 W, but does not need to.

## What it is

One 4-layer PCB, 42 × 128 mm. The RAK3401 core and the RAK13302 module (battery-powered version, using its own LNA and SAW filter, no external 5 V needed) plug into WisBlock sockets, no soldering of the modules.

## Design goals

- **Low RF noise for the radio.** The MPPT charger is the only switching converter on the board. It sits under a shield can at the far end from the radio. Solid ground plane (layer 2), GND via fence between the zones, a low-noise 3.3 V LDO (TPS7A2033), ferrite filtering on the module supply, no traces under the radio module.
- **Battery protection in cold and heat.** Charging only between about 2.5 °C and 42 °C (100 k NTC, onboard or external, selected with a jumper). No NTC connected means no charging, by design.
- **Real solar panels.** BQ24650 MPPT charger, about 1.5 A. Works with common "18 V" panels (36 cells): Vmp above 17 V, Voc below 29 V (MPPT set to 16.9 V). Over-voltage cut-off at 29.6 V. Panels with 24 V nominal (60/72 cells) do not fit.
- **USB-C PD, 9 V**, for faster charging, plus USB data to the nRF52840 for firmware flashing and serial console.
- **Unprotected industrial cells.** 1S BMS (DW01A + 2× FS8205A), low-voltage disconnect (off at 3.2 V, back on at 3.65 V), reverse-polarity protection, fuse.
- **Telemetry:** INA3221 (current/voltage), SHT40, RTC on I2C. The battery divider matches the RAK19007 (1 MΩ / 1.5 MΩ on AIN0), so stock MeshCore firmware reads the battery level.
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

## Folders

| folder | content |
|---|---|
| `nyak/` | the board: KiCad PCB, `jlcpcb/` (Gerber, BOM, CPL) |
| `elonezetek/` | board renders |
| `firmware/` | notes on running MeshCore on this board |
| `scriptek/` | Python scripts that generate, route and export the board |
| `forras/` | footprints, socket model, and the earlier v3.5 board this started from |

Most notes and file names are in Hungarian (see `README.hu.md`).

## License

Hardware design: [CERN-OHL-P-2.0](LICENSE) (permissive). The WisBlock socket symbol/footprint in `forras/suntastic_wisblock_aljzat/` comes from [snorkman88/suntastic](https://github.com/snorkman88/suntastic) under Apache-2.0 (own LICENSE in that folder).
