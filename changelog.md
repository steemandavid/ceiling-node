# Ceiling node: changelog

## 2026-12-29: v4.6, battery boost converter

- Measured the 18650 shield that is in stock (20 pieces, "18650 Battery Shield V3"): it is the 5 V version, not the 12 V
  module the design assumed. On 5 V the emergency light would not work and the siren would be weak or silent.
- Added a boost converter to the board: U17 MT3608, L6, D24, C88-C93, R50-R52. Output 11.65 V, fed straight from the
  cell. Only one new part type. The shield is now only charger and holder; its switch stays OFF.
- J9 is now the battery terminal: BAT+, BAT-, BAT+. The load sharing mod for the shield is not needed.
- ERC: 1 known harmless warning. DRC: 0 unconnected, 0 shorts, 0 dangling; left: 5 thermal relief, 4 silkscreen and 199
  text field messages.
- Budget: about EUR 1,513, or EUR 76 per node (was 1,636 and 82), because the shields are already there.
- **AP63203 (U4) has only 6 pieces left at JLCPCB**; 20 are needed. Check again before ordering.
- Open: load test of BAT+ at 1.6 A or more; boost converter and changeover on the prototype.

## 2026-12-27 to 2026-12-28: from specification to v4.5

Goal: turn the old ceiling node into one new design for about 20 rooms, ready to order at JLCPCB. Nothing has been
built or measured yet; all checks are on paper (datasheets, ERC, DRC).

### 1. Commits

| Commit | Content |
|---|---|
| `a320bba` | v4.3: schematic, BOM, placement proposal |
| `3416623` | v4.3: routed board and production files |
| `6896a87` | v4.4: all SMD on the front, larger siren openings, sensor island, ESPHome firmware, BOM with functions, budget. Repo made public, MIT |
| `c8bed85` | v4.5: cheaper IR LEDs, USB next to the ESP32, no stubs, one JLCPCB order |
| `5aa5439` | SCD40 (U11) set to do not populate |

### 2. Changes in v4.5

- IR LEDs D9-D14: VSMY5940X01 replaced by XL-2835IR-T202 (about $0.09 instead of $0.76). **The cathode is the small
  pad**, the opposite of the white 2835 LEDs, so they have their own footprint (`LED_2835_IR`). R36 and R37 went from
  82 to 100 ohm: about 95 mA per string.
- USB-C moved from the bottom to the upper left. BOOT and RESET stayed at the bottom; the microphone moved to the right.

| | v4.4 | v4.5 |
|---|---|---|
| D+ | 89 mm, 11 vias | 38.4 mm, 2 vias |
| D- | 85 mm, 9 vias | 38.2 mm, 2 vias |

- Track widths checked, narrow parts widened where there was room. Figures in `datasheetcontrole.md`.
- DRC: 0 unconnected, 0 shorts, 0 dangling tracks or vias. Left: 4 thermal relief messages, 3 silkscreen messages,
  199 parity messages about text fields only.

### 3. Ordering and budget

- One order of 20 identical boards, without SCD40. That sensor is hand-soldered on 6 boards and ordered separately.
- **Corrected mistake:** the earlier budget used $3.07 per extended part. According to the JLCPCB price page, Standard
  assembly charges $1.53 per part type, basic parts too. The $3.07 for extended parts applies to Economic assembly.
  Replacing extended by basic parts therefore saves nothing with Standard; fewer orders does.
- Budget: about EUR 1,636, or EUR 82 per node, including 15 % contingency and without the cable (already there). Bare
  boards, shipping, UPS modules, batteries, sirens, speakers, holders and power supply are still estimates.

### 4. Firmware

- `esphome/ceiling-node.yaml` compiles: 19 % flash and 37 % RAM with CO2, 24 % and 47 % with the Bluetooth proxy.
  Never run on hardware.

### 5. Notes

- U11 is do not populate, but its pads are still in the paste layer. All 20 boards normally get solder there; try the
  hand soldering on one board first, the large centre pad may have too much.
- Lowest stocks at JLCPCB on 28 December: MP34DT05 503, AP63203 903, clip-on ferrite 323.
- The scripts in `tools/` have machine-specific paths. `tools/routing/v4.5/` holds the steps of this version.

### 6. Open

- Measure the real PIR module and siren. (UPS module: done, see 2026-12-29.)
- Check part rotation in the JLCPCB viewer, especially the IR LEDs.
- Order prototypes first; test WiFi range, USB, and interference from and to the amateur radio station.
- Design the 3D-printed holder (clicks into the siren openings, possibly with a waveguide for the siren).
