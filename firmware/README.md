# Firmware notes (MeshCore)

The board uses the stock MeshCore `RAK_3401_*` variants: pins, battery divider (1 MΩ / 1.5 MΩ on AIN0, same as RAK19007), RAK13302 control lines (IO2 boost enable, IO3 FEM enable) and LED all match. Checked in the MeshCore source, Dec 2026. Not tested on hardware.

## INA3221 shunt value (build flag needed)

MeshCore assumes 0.100 Ω shunts on every INA3221 channel (`TELEM_INA3221_SHUNT_VALUE`). This board uses **20 mΩ** shunts (RS2, RS3), so with the stock firmware the reported currents are 5 times too low. Channels (rev A): CH1 = panel voltage through a divider (no shunt, so its current value is meaningless), CH2 = load current (RS3), CH3 = battery current (RS2).

Fix: build the firmware with the flag below. Add this environment to MeshCore's `variants/rak3401/platformio.ini`:

```ini
[env:MeshSolar_repeater]
extends = env:RAK_3401_repeater
build_flags =
  ${env:RAK_3401_repeater.build_flags}
  -D TELEM_INA3221_SHUNT_VALUE=0.020
```

(The macro is guarded by `#ifndef` in `EnvironmentSensorManager.cpp`, so the override works. Not built or tested yet.)

## RTC (RV-3028)

Supported: `AutoDiscoverRTCClock` finds it at I2C address 0x52 and the RAK3401 variant starts it. The repeater uses the clock for packet and reply timestamps, neighbour "last heard" times and rate limiters. With the RTC the time survives a reboot or power loss; without it the clock restarts after every reboot and has to be set again (`clock sync` or `time <epoch>` in the CLI).

## Known caveats

- **TX power:** the firmware passes the configured dBm straight to the SX1262, with no correction for the RAK13302 power amplifier. The power at the antenna can therefore be higher than the setting. Check it against the RAK13302 datasheet or measure it before relying on a legal limit. (Not investigated yet.)
- **IO2** is kept high by the firmware at all times, so the RAK13302's 5 V boost is always on. Idle current on the real board is not measured.

## Charger control (rev A)

- **IO7 (WisBlock core pin 24, net CHGOFF): high = charger off, low or floating = charger on.** A 100 k pull-down is on the board, so firmware that never touches the pin charges normally. Uses: keep the charger off at dusk (removes the 6-7 mA BQ24650 drain while the panel voltage is between battery voltage and the MPPT point), or pulse it high for about 1 s to restart a stuck charger. Not implemented in stock MeshCore; confirm the nRF52 pin behind IO7 on the RAK3401 before use.
- INA3221 CH1 (panel voltage) is now taken in front of the input diode: it reads the panel terminal voltage and no longer loads the battery at night.
- STAT1 / STAT2 of the charger are only on test pads (ST1 / ST2, bottom side), not on a GPIO.
