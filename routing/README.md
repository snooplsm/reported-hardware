# R20 · PCB routing study

[Inspect the copper](https://snooplsm.github.io/reported-hardware/routing/) · [Estimate shell temperature](https://snooplsm.github.io/reported-hardware/thermal/) · [Original mechanical placement](https://snooplsm.github.io/reported-hardware/pcb/)

**Engineering hold. Do not order boards, connect vehicle power or enable the lamps.** The layout establishes a path between the assigned pads, including test points and provisional parts. The system cannot boot or capture images as drawn. It needs the sensor package data, processor regulators, protection circuitry, firmware and electrical qualification below. No Gerbers or assembly order are supplied.

## Inspect a board

| Assembly | Size | Layers | KiCad board | KiCad 9.0.9 checks |
|---|---|---:|---|---|
| Both cube carriers | 50 × 38 mm | 10 | [host-cube](boards/host-cube/host-cube.kicad_pcb) | [Report](boards/host-cube/drc.json) |
| Cube camera | Ø34.2 mm | 6 | [camera-cube](boards/camera-cube/camera-cube.kicad_pcb) | [Report](boards/camera-cube/drc.json) |
| Stacked cylinder carrier | 28 × 73.3 mm | 10 | [host-stacked](boards/host-stacked/host-stacked.kicad_pcb) | [Report](boards/host-stacked/drc.json) |
| Original cylinder carrier | 28 × 90.3 mm | 10 | [host-original](boards/host-original/host-original.kicad_pcb) | [Report](boards/host-original/drc.json) |
| Cylinder camera | Ø34.2 mm | 6 | [camera-cylinder](boards/camera-cylinder/camera-cylinder.kicad_pcb) | [Report](boards/camera-cylinder/drc.json) |
| Shared IR ring | Rev F annulus | 2 | [R20-F-ring](../rev-f/R20-F-ring.kicad_pcb) | [Report](boards/ring/drc.json) |

All six checks show zero geometric rule errors and zero unconnected items. The existing IR ring has 13 missing-library warnings for its embedded footprints. The five new layouts include local footprint libraries. Keep the board, project, fp-lib-table and R20_Study.pretty together. [EZViewer on Android](https://play.google.com/store/apps/details?id=aromisoft.android.product.kicadlite) can open a downloaded .kicad_pcb. The web viewer avoids a separate app.

These checks cannot find omitted components, wrong pin assignments, a missing power source or a floating control input. There is no reviewed schematic against which to check parity. The [pair report](pair-review.csv) gives actual planar track lengths and via counts. It omits vertical distance and connector delay. For example, the two sides of the cube processor USB pair differ by 3.723 mm. Rework paired lanes using a confirmed stackup before assuming USB or CSI operation.

## Connections inside the sealed unit

| Path | What the copper represents | Remaining work |
|---|---|---|
| Camera → processor | Two CSI-2 data lanes and clock plus control and power through the proposed J20 interface | [OV9284 package hold](optics.md). TP301–320 are fixture-only targets around the empty U2 seat. Remove optics for access. Replace the targets with the verified sensor fanout. |
| RV1106G3 → storage | Dedicated eight-bit eMMC bus to 16 GB Samsung storage | [Core details](host-notes.md). Confirm boot, I/O level, timing and end-of-life data retention. |
| Processor → Wi-Fi | SDMMC bank in four-bit SDIO mode to ESP32-C6-MINI-1 | Validate pin selection, boot straps, handshake and hosted driver support. BLE is available in the module and would need its own software. |
| Processor → LTE and GNSS | USB through U13 to Quectel U12, soldered SIM U4, internal LTE and GNSS leads | [Radio notes](radio-notes.md). Verify USB role, VBUS detection, modem key/reset sequencing, GNSS data path and antenna clearances. |
| Power | Only W6 switched +12 V and W7 ground leave the housing | [Power notes](power-notes.md). U300, Q300 and U301 represent functions awaiting part selection. Finalize D300, C300 mounting, reverse and surge protection, feedback networks and supervisor behavior. |
| IR | W1–5 join the disc to the ring in K1, K4, IR_5V, K3, K2 order | [Driver notes](disc-notes.md). Leave R113 unpopulated. The fault node ends at TP253 and requires high-impedance sensing. No automatic arming. |

The intended software processes frames locally and saves events on eMMC. Prefer Wi-Fi when the server responds, fall back to LTE, and retain failed transfers for retry. Server credentials, firmware, recognition performance and network failover have not been implemented or tested in this layout study.

## Release blockers

1. **Power and control.** SYS_1V8, VDD_0V9, VDD_ARM and VCC_DDR have no regulator source. TP406–409 are measurement points. Resolve sequencing, regulator ratings, reset, watchdog, early power-loss detection, decoupling and safety interlocks. The processor cannot start from the routed rails alone. TP250–253 are fixture connections for camera enables and IR status. The modem and USB service controls also need final assignments. Check every blank net entry in pads.csv against the manufacturer's pin table.
2. **Optics and mechanics.** The 28-pad J20 halves use custom projected lands. Cube spacing is 0.825 mm in two rows of 14. Cylinder spacing is 0.85 mm in one row for a perpendicular joint. Select a real interposer or solder process, validate orientation and stress relief, and confirm actual assembly height. U1, U4, RF sockets and support parts have moved since the original renders. The original collision checks do not cover these placements. Recheck lens position, cable exits, the heat spreader, capacitor bridge and Wi-Fi keepout.
3. **PCB process and signal integrity.** The studies assume 1.2 mm boards, nominal 0.10 mm track and gap minima, 0.30 mm through vias with 0.15 mm drills, and 0.25 mm copper-to-edge clearance. Dense escapes use via-in-pad. Quote filled and copper-capped holes, aspect ratio, registration and plating with a fabricator. These assumptions can raise cost substantially. The earlier sub-$200 estimate needs a new quotation. Check mask webs, stencil, RF matching, EMC, return planes, converter loops, current capacity, heat spreading and rail drop. The routing search connects nets individually. It does not guarantee differential coupling or bus timing.
4. **Thermal and environmental.** Use the [calculator](https://snooplsm.github.io/reported-hardware/thermal/) only to size experiments. Measure steady-state input watts and internal temperatures with the unit sealed, cameras active and radios uploading. Test stationary hot soak as well as airflow. Keep IR off until separate optical and thermal safeguards are qualified. Validate ingress resistance and vibration after installing all cables and seals.

## Reproduce and inspect

Use a fresh checkout. From this directory, use a C++17 compiler and the Python bindings supplied with KiCad 9.0.9 on Linux. Generated files are overwritten. Keep edited work in a separate copy.

```sh
set -e
export ROUTER="$(mktemp -d)/router"
g++ -std=c++17 -O3 -Wall route.cpp -o "$ROUTER"
for variant in cube stacked original
do
    python3 -B host.py "$variant"
done
for variant in cube cylinder
do
    python3 -B disc.py "$variant"
done
python3 -B plots.py
python3 -B verify.py
```

Each generated directory contains positions.csv, pads.csv, nets.csv, native KiCad files, the DRC report and a plot of each physical layer. Coordinates are millimetres from the front top-left, X right, Y down. The CSV signal layer indices exclude planes. Main signal layers are L1, L3, L4, L7, L8 and L10. L2 and L9 are ground, L5 is SYS_3V3 and L6 is LTE_3V8. Disc signal layers are L1, L3, L4 and L6 with L2 and L5 ground. Footprint names include a geometry identifier. The placement rows are design records and cannot drive a pick-and-place machine.

The router uses a 0.05 mm grid and tries alternate net orders for crowded escapes. KiCad fills planes and runs DRC with the adjacent project's constraints. The independent check compares pad identities, nets and coordinates against the saved boards, confirms J20 numbering and projected pitch, checks both ring mappings, validates totals and produces the pair-length review. KiCad regenerates UUIDs and timestamps on export.
