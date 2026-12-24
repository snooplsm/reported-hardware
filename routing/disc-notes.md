# R20 Rev F · Camera disc routing notes

**Routing study only. Leave R113 unpopulated.** No sensor pinout, lamp enablement, manufacturing approval or optical safety clearance is implied. [disc_parts.py](disc_parts.py) supplies 49 component records with 145 terminals, including the unpopulated link and one intentionally unused output. [The Rev F optical study](../rev-f/ir.md) describes the pulse and thermal assumptions. Test targets around U2 stand in for missing controlled sensor package data. They cannot accept the sensor.

## Pin sources and connections

Pin lists below use the selected package in increasing numerical order. Top view means looking at the component side before flipping to the rear.

| Ref | Device documentation | Connections to check |
| --- | --- | --- |
| U5, U14, U15 | [TPS7A20 DQN, fig. 4-3 and pin table](https://www.ti.com/lit/ds/symlink/tps7a20.pdf#page=4) | 1 OUT, 2 GND, 3 EN, 4 IN, 5 thermal pad at GND. SYS_3V3 feeds all three. Outputs are CAM_1V2, CAM_2V8 and CAM_1V8 respectively. Hold CAM_CORE_EN, CAM_AV_EN and CAM_IO_EN low until the sensor sequence is confirmed. |
| U10 | [TMP302A DRL, pin table and trip selection](https://www.ti.com/lit/ds/symlink/tmp302.pdf#page=3) | 1 TRIPSET0 low, 2 GND, 3 active-low OUT clamps IR_EN, 4 HYSTSET high, 5 SYS_3V3, 6 TRIPSET1 low. Nominal 50 °C trip and 40 °C reset. Confirm thermal contact at the lens. |
| U11 | [TPS2553DBVR-1, DBV column of table 5-1](https://www.ti.com/lit/ds/symlink/tps2553.pdf#page=4) | 1 SYS_5V, 2 GND, 3 IR_EN active high, 4 open-drain IR_FAULT_N, 5 ILIM through 68.1 kΩ to GND, 6 IR_ARM_5V. Use the latch-off suffix. |
| U19 | [CAT4104VP2-GT3, table 5 and table 6](https://www.onsemi.com/download/data-sheet/pdf/cat4104-d.pdf#page=7) | 1–4 current sinks through separate 4.7 Ω sense resistors to K1–K4, 5 ground, 6 EN/PWM, 7 IR_ARM_5V, 8 RSET through 2.10 kΩ to GND for nominal 60 mA per pair. Local pad 9 denotes the manufacturer's unnumbered grounded TAB. |
| Q19 | [AO3401A top view](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf#page=1) and [AOS SOT23 drawing](https://www.aosmd.com/sites/default/files/res/package/SOT23.pdf) | Local SOT23 numbering uses gate 1, source 2 to IR_ARM_5V and single drain lead 3 to IR_5V. Verify orientation and body diode before assembly. |
| U20 | [TXU0101DCKR table 4-1](https://www.ti.com/lit/ds/symlink/txu0101.pdf#page=3) | 1 CAM_1V8, 2 GND, 3 CAM_STROBE, 4 translated IR_STB, 5 OE at CAM_1V8, 6 IR_ARM_5V. Confirm actual sensor strobe polarity and logic levels. |
| U21 | [CD74HC221PWR top view and functional diagram](https://www.ti.com/lit/ds/symlink/cd74hc221.pdf#page=2) | Ground 1, 8 and 9. Tie 3, 11 and 16 to IR_ARM_5V. Drive 2 with IR_STB. Connect 13 (1Q) to 10 (2B). Leave 4 (inverted 1Q) open. 5 (2Q) qualifies U22. 12 (inverted 2Q) drives Q19 through 330 Ω. |
| U22 | [SN74LVC1G11DBVR table 4-1](https://www.ti.com/lit/ds/symlink/sn74lvc1g11.pdf#page=3) | 1 IR_STB, 2 GND, 3 IR_WIN, 4 output through R220 to U19 enable, 5 SYS_3V3, 6 IR_EN. Confirm injection current and rail behavior when U19 is unpowered. |

Connect U21 timing capacitors **between** pins 14 and 15 (100 nF) and 6 and 7 (10 nF). Pin 15 has 91 kΩ to the switched supply and pin 7 has 11 kΩ. The nominal inhibit and pulse window are 6.37 ms and 77 µs. Verify effective capacitance, leakage, temperature, pulse widths and turn-off tails. The two timer sections share one package.

## Safety boundary

- IR_ALLOW must be a hardware-supervised 3.3 V permit. The external watchdog, undervoltage veto, loss-of-health response and latched fault handling must be independently verified. Host routing or a static output does not establish these functions. Remove IR_ALLOW on a fault and require deliberate reauthorization after cooling. Keep all lamp power physically disconnected during initial checks.
- R114 pulls IR_FAULT_N weakly toward the thermally qualified IR_EN node. **Keep the host input high impedance at reset, in service and during power sequencing. Disable all pull-ups.** Status reads low while disarmed and rises only with permission and no fault. A low transition in the armed state requires immediate, latched inhibition. Bound total leakage and input thresholds, verify both rails under asymmetric loss and test for backfeed through R114 with R113 absent. A host pull-up could energize the original high-impedance divider. Require isolation or a verified fail-off divider before fitting hardware.
- Each logic supply has local bypass. The LDOs have separate nominal 2.2 µF input and output capacitors. Check effective capacitance under DC bias against [TI's recommendations](https://www.ti.com/lit/ds/symlink/tps7a20.pdf#page=31). Recheck thermal dissipation, stability and sequencing under sensor loads. Sensor-side decoupling still depends on U2 documentation.
- Keep local IR return loops away from image sensor signals. [W1–W5](../rev-f/ring-pins.csv) carry K1, K4, IR_5V, K3 and K2 in that order. Never short a sink return to ground. Use protected dummy loads for current, timing and fault tests. Review the complete assembly for optical safety before any illumination.

## Land-pattern limits

All pads are **draft rectangular routing envelopes**, specified in mm with X right and Y down. The 0402 and 0603 labels are inch codes. Consult the package drawings for [DRL](https://www.ti.com/lit/ds/symlink/tmp302.pdf#page=18), [DBV](https://www.ti.com/lit/ds/symlink/tps2553.pdf#page=37), [DCK](https://www.ti.com/lit/ds/symlink/txu0101.pdf), [PW](https://www.ti.com/lit/ds/symlink/cd74hc221.pdf#page=19) and [511AK](https://www.onsemi.com/download/data-sheet/pdf/cat4104-d.pdf#page=12). U19 has its 3 mm axis along X. The [DQN0004A land](https://www.ti.com/lit/ds/symlink/tps7a20.pdf#page=58) uses clipped corners and a rotated central pad. The 0.24 mm square in this study is a routing proxy. Replace it with the controlled land and recheck copper, vias, paste, mask, bypass placement, assembly clearance and DRC before releasing artwork.
