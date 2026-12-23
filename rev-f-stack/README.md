# R20 · Stacked cylinder study

[Compare lengths](comparison.png) · [Rotate both versions](viewer.html) · [Internal view](inside.png) · [Power diagram](wiring.png) · [Assembly STEP](cad/R20-F-stack-study.step) · [Mechanical checks](fit-checks.txt)

This is an alternative to the Rev F budget model. Keep its supplier quote separate until boards, assembly and operating conditions have been checked. One housing contains the entire reader and three boards. Only the switched power pair exits the rear.

| Nominal size | Rev F | Stacked |
|---|---:|---:|
| Diameter | 37.5 mm | 37.5 mm |
| To cap | 131 mm | 116 mm |
| To potting collar | 134 mm | 119 mm |
| Through strain relief | 141 mm / 5.55 in | 126 mm / 4.96 in |
| Main board | 28 × 90.3 mm | 28 × 73.3 mm |

The capacitor sits on two insulated, bonded supports that land on the edges of the carrier above the eMMC. The capacitor body has 2.60 mm clearance to the memory and the supports clear it by 1.60 mm. The case also moves the alloy-to-plastic seam forward 2.5 mm and the LTE antenna forward 3 mm. An optional mounting clamp and the 200 mm pigtail with extra bend clearance are outside these dimensions.

The geometry retains the component area allowances at each height by rearranging power and support circuitry. Individual passives, copper routing and tolerances remain open. Review capacitor grade, the two insulated bridges, vibration retention, bend radii, installation sequence, power transient response, terminal solder volume and thermal behavior. The lofted internal power paths require a minimum nominal bend radius of 5.32 mm. Confirm the actual wire can tolerate this.

The Wi-Fi antenna now projects beyond the carrier edge. Verify the exact [module land pattern](https://documentation.espressif.com/esp32-c6-mini-1_mini-1u_datasheet_en.pdf#page=44) and [antenna clearance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html). Side clearance remains constrained and power wires are nearby. Test LTE, GNSS and Wi-Fi together with the grille and housing fitted. Model the coax, seal stack and assembly tools before release. The study establishes a possible mechanical layout only.

The viewer works offline. Rebuilding with design/view.py uses the adjacent original rev-f folder, cadquery-ocp, NumPy, Shapely and resvg-py. Run design/stack.py independently to regenerate STEP files and checks.
