# Ceiling node: changelog

## 2027-01-01: v4.11, larger expansion header, prototype order files

- J10 is now a 2x5 header (was 1x7): GPIO2, GPIO10 and GPIO16 added to GPIO39-42, GND, 5 V and 3.3 V. Nothing else
  changed in the schematic. Affected tracks rerouted (`tools/routing/v4.11/`); supply track resistances unchanged.
- ERC: 1 known harmless warning. DRC: 0 unconnected, 0 shorts, 0 clearance, 0 dangling; left: 2 thermal relief, 3
  courtyard overlaps (new: J10 next to the ESP32 module; the header body is on the back), 3 silkscreen, and text field messages.
- New folder `ceiling-node-v4/productie-prototype/`: gerbers, BOM and placement for 2 boards with the SCD40 (U11)
  placed by JLCPCB, and an order guide. Part rotation is not checked in the JLCPCB viewer yet.
- UPS is an APC SRT3000RMXLI. Estimated run time with only the nodes: 2 to 4 hours, not measured.
- Heat of the regulators calculated, see `datasheetcontrole.md`. Budget: two complete prototypes about EUR 454, 15 %
  contingency included; series unchanged (EUR 1,442).

## 2027-01-01: v4.10, no battery on the node, central backup supply

- Decision: one central 13.8 V supply for all nodes in the network rack, behind the UPS. The 18650 shield is gone.
- Schematic and PCB: 42 parts and 4 test pads removed (charger, boost converter, cut-off, reverse polarity protection,
  fuse, changeover diode, battery measurement, J3, J9). No new parts, no value changes, other reference numbers kept.
  GPIO2, GPIO10 and GPIO16 are free. D2 stays: it keeps USB power off the supply cable. The remaining parts did not move.
- Dead copper of the removed circuits cleaned up (`tools/routing/v4.10/`). Netlist compared with v4.9: only the intended
  changes. ERC: 1 known harmless warning. DRC: 0 unconnected, 0 shorts, 0 clearance, 0 dangling; left: 2 thermal relief,
  2 intentional courtyard overlaps, 3 silkscreen, and text field messages.
- Holder: the tall carrier is replaced by a flat lid (`stl/2-deksel.stl`). The cup is unchanged. 4 screws instead of 8,
  hole depth at least 85 mm instead of 187 mm. Lid not printed yet.
- Firmware: battery and charger code removed. A mains failure now comes from a Home Assistant entity (substitution
  `netspanning`), so emergency light and outage warning depend on Home Assistant. New: "Voedingsspanning te laag" (< 11 V).
- Budget: prototype about EUR 400, series of 20 about EUR 1,444 (EUR 72 per node), 15 % contingency included. Part
  prices of 2026-12-30; estimates for the central supply and the fuses in the rack.
- Still needed outside the node: supply of at least 10 A, a fuse per cable in the rack, UPS status in Home Assistant.

## 2026-12-31: 3D-printed holder, Farnell order list

- New folder `houder/`: OpenSCAD model, two STL files, overview image and manual (Dutch). Not printed or fitted yet.
  - Cup: clamps in the 70 mm hole with four spring arms, no drilling in the ceiling. Holds the siren and leads its sound
    through the two openings in the PCB. The PCB clips onto four hooks in those openings.
  - Carrier: holds the 18650 shield, with strain relief and two wide cable openings. The battery stays removable.
  - One screw type: 8x M3x12 per node, cutting their own thread in 2.6 mm holes. No inserts or nuts.
  - Channels end flush with the PCB front; only the hooks stick out 1.6 mm. The cup therefore needs a brim and supports.
- Needed: saw the mounting lip off the siren (about 68.6 mm with lip, 54.6 mm without); hole at most 71 mm wide and at
  least 192 mm deep. Siren and shield were measured from photos, about 0.5 mm accurate.
- Holding force is calculated, not measured: 14 N new in a 70 mm hole, 7 N after 50 % creep, for about 3 N of weight.
- Collision check with simplified models: none, except the intended preload of the spring arms. Cables not included.
- After the first PLA draft (the changes below are not printed yet): siren bore tighter (rim 53.2 to 52.4, body 55.8 to
  54.6), chosen with printed test rings; flat plate behind the PIR 2 mm closer to the PCB; 0.2 mm play on all
  sides of the sound channels (was 0.3, and 0.6 on the PIR side; checked with an accurately cut paper PCB). Siren ledge halved to 1.2 mm
  and left out in front of the sound channels. Cup length matched to the siren with its 2 mm foam pad (compressed 1 mm by
  the carrier, which now rests on the posts). Shield 2 mm lower on the
  carrier and its upper slots 1 mm longer, after fitting the printed carrier. Hole depth needed is now 187 mm. To check once the PCBs arrive:
  the PIR tabs sagged while printing, and the play of the channels.
- Farnell order list for the hand-soldered parts: `ceiling-node-v4/productie/bom-farnell*`, made by `tools/farnell.py`.
  Stock and prices were not checked on the Farnell site; the budget still uses the old prices.

## 2026-12-30: v4.9, simpler power supply, high-side battery protection, controlled charging

- Reverse polarity protection moved to the battery positive (Q15 is now AO3401A). The shield ground is common to the
  charging input and the battery (measured), so the switch in the negative was bypassed in normal use. J9 pin 1 is now
  unconnected; the shield is wired with three wires: 5V+, GND, BAT+.
- The ESP32 now enables the charger supply U2 (GPIO16, LAAD_EN, R10 pull-down). It charges only with mains present, a
  battery voltage of 2.5 to 4.35 V and 1 to 45 degrees C. With 5V+ and BAT+ swapped the node sees no battery and stays off.
- Mains/battery changeover: one diode D25 (SS34) replaces U1, Q1, Q2, R3-R7 and C3.
- Load switch U5 with C21, C22 and TP11 removed. RGB LEDs and amplifier are on +5V permanently; the ESP32 switches them
  off with their control signals (datasheets: at most 1 uA per LED, 0.6 uA typical for the amplifier).
- Firmware: charge control, battery cut-off below 3.0 V also with weak mains, battery back above 3.6 V, hidden button
  to charge an empty battery. Compiles; never run on hardware.
- New drawing: power section as one fully wired schematic without labels (preview 14, tools/voeding.py), compared with
  the real netlist by tools/voeding_check.py.
- ERC: 1 known harmless warning. DRC: 0 unconnected, 0 shorts, 0 clearance, 0 dangling; left: 9 thermal relief, 3
  intentional courtyard overlaps, 5 silkscreen, and text field messages.
- 12 components fewer, 1 more. Budget: prototype about EUR 413, series of 20 about EUR 1,592 (EUR 80 per node), 15 %
  contingency included.

## 2026-12-30: v4.8, latching cut-off, battery fuse, reverse polarity protection

- **Design error in v4.7 fixed:** the low-battery cut-off probably did not stay off. The ESP32 releases GPIO10 when it
  resets at about 2.44 V; BAT_EN was then still 1.68 V, enough to switch the battery on again. U18 (TLV803S, 2.93 V)
  now holds BAT_EN low until the 3.3 V has been back for 120 to 280 ms. Calculated, not measured.
- F4: 3 A slow-blow fuse in the battery positive. Q15 (AO3400A) and R58: reverse polarity protection in the battery
  negative, because the shield ground is also connected through J3.
- Not protected: the whole shield block connected the wrong way round (5V+ and BAT+ swapped).
- New part types: TLV803SDBZR and Littelfuse 0468003.NRHF. J9 now has its own nets ACCU_PLUS and ACCU_MIN.
- ERC: 1 known harmless warning. DRC: 0 unconnected, 0 shorts, 0 clearance, 0 dangling; left: 8 thermal relief, 3
  intentional courtyard overlaps, 5 silkscreen, and text field messages.
- Budget: prototype about EUR 421, series of 20 about EUR 1,620 (EUR 81 per node), 15 % contingency included.
- Review package for an external engineer made from this version (not in the repo).

## 2026-12-30: v4.7, low-battery cut-off, shield connector, PIR header

- U4 AP63203 (nearly sold out) replaced by AP63200 with R53 68k / R54 22k and L3 10 uH: 3.27 V.
- Low-battery cut-off: Q13, Q14, R55-R57, driven by GPIO10 (open drain). It latches off until mains or USB returns, so a
  node with only a battery does not start. Firmware switches off below 3.0 V, except during a fire alarm.
- J3 and J9 are now two adjacent 2-pole terminals: 5V+, GND, GND, BAT+. The 3-pole terminal type is gone.
- J8 is a 1x3 pin header opposite the header of the PIR module. The other terminals moved: two left, two right.
- Speaker terminal marked + and -. Board name moved to the bottom, between BOOT and RESET.
- PIR 3D model and dimension drawing use the measured size (32.4 x 24.1 x 13.4 mm).
- Firmware: `rmt_symbols: 96` on the RGB LEDs, otherwise the IR transmitter had no RMT memory left. Compiles; never run on
  hardware.
- ERC: 1 known harmless warning. DRC: 0 unconnected, 0 shorts, 0 dangling; left: 6 thermal relief, 3 intentional courtyard
  overlaps (adjacent terminals), 5 silkscreen, and text field messages.
- Board text is now "ceiling-node v4" and "2027 www.steeman.be".
- New budget, 15 % contingency included: prototype order about EUR 416 (5 bare boards, 2 assembled, 1 node finished);
  series of 20 about EUR 1,608, or EUR 80 per node. Higher than before because part minimums, handling fee, customs and
  shipping of loose parts are now included. Bare boards, shipping and customs are estimates without a quote.
- Working photos had been pushed by mistake in the v4.6 commit; removed from the history, `Pictures/` is now ignored.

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
