# R20 · Cube packaging study

[Interactive comparison](viewer.html) · [Closed](device.png) · [Inside](inside.png) · [Side](side.png)

**Start with the 60 mm body for prototyping.** The 58 mm version is the smallest cube modeled here. Both keep one exterior unit with switched 12 V and return in a single rear lead. Allow additional space for a mount, connector, power cable and bend radius. No vehicle mount is included.

| Nominal size | Smaller trial | Recommended pilot |
|---|---:|---:|
| Body width × height × depth | 58 × 58 × 58 mm | 60 × 60 × 60 mm |
| Body in inches | 2.28 × 2.28 × 2.28 | 2.36 × 2.36 × 2.36 |
| Depth including the fixed cable collar | 61 mm / 2.40 in | 63 mm / 2.48 in |
| Depth including strain relief | 68 mm / 2.68 in | 70 mm / 2.76 in |
| LTE flex to start of rear bond | 1.65 mm | 2.65 mm |
| Capacitor to inside of cover | 4.1 mm | 6.1 mm |
| Carrier side clearance before guides | 2 mm | 3 mm |
| Assembly | [58 mm STEP](cad/R20-58-assembly.step) | [60 mm STEP](cad/R20-60-assembly.step) |
| Geometry checks | [58 mm report](fit-58.txt) | [60 mm report](fit-60.txt) |

The 60 mm pilot saves 56 mm (2.20 in) in depth through the boot relative to the 126 mm stacked cylinder. It adds 22.5 mm (0.89 in) in width and height. The frontal area is about 3.2 times larger. The cube is preferable where shallow space behind the grille matters most. The cylinder fits a smaller opening.

## Proposed layout

1. Retain the Rev F front window, optics, Ø34.2 mm illumination ring, sensor disc and eight emitters. The round metal front section terminates 34 mm behind the front face.
2. Place one 50 × 38 × 1.2 mm two-sided carrier across the housing 40 mm behind the front face. Reserve 12 × 1.8 × 10.3 mm for a short internal camera connection. A suitable connector, pin assignment, impedance and retention still need engineering. The camera and LED boards remain separate inside this unit.
3. Keep the aluminum processor heat path to a bonded rear insert. Characterize stationary temperature, cycling, polymer-to-metal adhesion and leaks. The battery-free design retains the risk of losing an unfinished event at key-off.
4. Use 2 mm plastic walls and 4 mm outside corner radii. Place the 57 × 14 mm LTE flex diagonally on the floor. Its projected span is 50.20 mm on each axis. The GPS flex faces up and the Wi-Fi/BLE antenna overhangs the carrier. Verify radio performance near the housing, vehicle and wiring. Check the [Wi-Fi placement guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html). The clearance to the top wall is 3.4 mm on the 60 mm pilot.
5. The two-wire tail is shown cut short to reveal the cores. The finished lead needs a sealed termination. Confirm core separation, joints, connector pigtail, potting, strain relief and assembly access on a harness sample.

## Scope and open checks

Both CAD assemblies have 114 solids. Checks cover body bounds, positive-volume intersections and STEP read-back. The optical interconnect, support circuits and solder terminations are placeholders. Internal antenna leads and capacitor leads are omitted. Verify cable paths, component tolerances, PCB routing, board retention, installed antenna response, ingress, IR safety, recognition and thermal performance before release. These are geometry trials. The cube requires its own fabrication and assembly estimate, including the revised thermal insert, joints and bracket.

Run design/cube.py using Python with cadquery-ocp, NumPy and Shapely to regenerate both STEP sets and fit reports. The supplied HTML works offline. Rebuilding the interface with design/view.py also uses the adjacent rev-f template.
