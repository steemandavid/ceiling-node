# Ceiling node

A round 100 mm ESP32-S3 board for the ceiling, running ESPHome with Home Assistant. It covers an existing 70 mm ceiling hole that holds a siren and an 18650 battery shield.

![Front and back](ceiling-node-v4/preview/1-print.png)

> **Status: v4.9, not built or tested yet.** Checked on paper only (datasheets, ERC, DRC). The firmware compiles but has not run on hardware. This is not a certified smoke or burglar alarm.

## Functions

- Motion (HC-SR501), temperature, humidity, air pressure, light, optional CO2 (SCD40, not fitted by default, hand-soldered)
- Voice assistant with on-device wake word, speaker, buzzer
- Siren output, smoke detector contact input
- RGB night light, white emergency light, dimmable status LED
- IR transmitter and receiver
- 13.8 V supply over CAT5e, polarity independent, with 18650 backup (cheap 5 V battery shield as charger, 12 V boost converter and low-battery cut-off on the board)

## Contents

| Path | What |
|---|---|
| `ceiling-node-v4/` | Current KiCad 10 project |
| `ceiling-node-v4/preview/` | Images, and a 1:1 PDF to print on A4 |
| `ceiling-node-v4/productie/` | Gerbers, placement file and BOM for JLCPCB; Farnell order list for the hand-soldered parts |
| `houder/` | 3D-printed holder for the ceiling hole (OpenSCAD and STL), not printed or fitted yet |
| `esphome/` | Firmware, memory measurements and known conflicts |
| `functionele-specificatie.md` | Functional specification |
| `componenten.md`, `datasheetcontrole.md` | Component choices and datasheet checks |
| `changelog.md` | Session changelog |
| `tools/` | Scripts that generated the design (paths are machine-specific) |
| `ceiling-node-v3/` | Superseded version |

The documentation is in Dutch.

## License

[MIT](LICENSE)
