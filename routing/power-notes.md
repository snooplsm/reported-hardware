# Host power routing study

**Engineering hold.** [host_power.py](host_power.py) models routing demand. Five TI ICs use top-view pin tables and example land dimensions. The power stage still needs a complete schematic review, exact protection devices, passive selections, thermal layout, startup and fault tests. Placeholders must be replaced before fabrication.

## Power path and placement

- Only `VIN_12V` and `GND` enter through the [fused two-wire lead](../rev-f/power.md). D300 reserves space for a bidirectional TVS. U300 represents the overvoltage cutoff, current limiting and damped input filter. Q300 represents an external N-channel FET. These parts lack verified package selections. U6 senses `VIN_PROT` at the source and `VBAT_HOLD` at the drain. Give the TVS a short return at the inlet. Route U6 sense connections separately from the load path.
- C300 represents **470 µF** on `VBAT_HOLD` with positive terminal 1. Only the two connection pads are modeled. Reserve the can separately and check case size, inrush, temperature, ripple, ESR and retention. A 35 V rating is provisional until the maximum protected voltage is established. At 9 to 7 V, 5 W and 80% conversion efficiency this stores about 1.2 ms of useful operating time. It cannot guarantee a clean shutdown.
- U7 supplies `AON_3V3` for U3. U301 represents a detector sensing `VIN_PROT` ahead of the blocking FET, powered by the reservoir, with `PWR_GOOD` pulled up to `AON_3V3`. R301 discharges the isolated input. Detector thresholds, input limits, lag and polarity need validation. U3 drives `MAIN_EN` to U8, U9 and U16. Verify rail order, backfeed and power-off conditions. The independent undervoltage reset, load shedding and hardware IR inhibit described in the power plan remain required.
- Keep each buck's input ceramic, switch, inductor and return on one face in a compact loop. Sense output after the inductor at the output capacitor, well away from switching copper. Use actual load current, copper temperature rise and transient drop to size tracks and vias. Routing connectivity alone cannot validate these requirements.

## Pin and component checks

| Reference | TI source and package | Selected configuration |
|---|---|---|
| U6 LM74700QDBVTQ1 | [SNOSD17G](https://www.ti.com/lit/ds/symlink/lm74700-q1.pdf), Table 5-1, DBV0006A | EN tied to ANODE. C301 bridges VCAP and ANODE. Verify at least 100 nF effective and ten times FET input capacitance per §10.1.1.2.3. |
| U7 TPS7B8233QWDRVRQ1 | [SLVSDQ0K](https://www.ti.com/lit/ds/symlink/tps7b82-q1.pdf), Table 4-1, DRV0006A | IN and EN at reservoir. Leave 5 open and ground exposed pad 7. C303 10 µF input, C304 4.7 µF output. Confirm 1–200 µF effective and required ESR per §7.2.2.2. |
| U8 LMR51450FSQDRRRQ1 | [SLUSFM2](https://www.ti.com/lit/ds/symlink/lmr51450-q1.pdf), Table 5-1, DRR | RT and PG open, 440 kHz. 0.8 × (1 + 75/20) = 3.80 V. Boot capacitor 100 nF. Provide a short local tie from AGND 8 to PGND 13. Both are GND in the model. Recalculate the trial 4.7 µH and 2 × 33 µF for the modem load. TI's §8.2.3 example is for 5 V. |
| U9 LM63635DQDRRRQ1 | [SNVSBK9J](https://www.ti.com/lit/ds/symlink/lm63635-q1.pdf), Table 5-1 **D WSON** column, DRR0012E | Tie RT and VSEL to local VCC for 400 kHz and 5 V. MODE grounded, RESET open, FB at output. Use 220 nF boot and 1 µF VCC. Place C320 within 1 mm of VIN 12 and PGND 13. Table 8-3 gives trial 6.8 µH and 3 × 22 µF. |
| U16 TPS62A02QDRLRQ1 | [SLUSFG7](https://www.ti.com/lit/ds/symlink/tps62a02-q1.pdf), Tables 5-1 and 9-2/3, DRL0006A | Feed from `SYS_5V`. PG open. 88.7 kΩ upper and 19.6 kΩ lower yield 3.315 V nominal. Start with 1 µH and 22 µF. Check transient response and loop margin. |

The DRR and DRV exposed pads need a solder and thermal-via plan. Confirm drawing revisions with the ordered lot. Verify all land patterns against original drawings, passive dimensions, inductor saturation, DC-bias derating, stability, quiescent draw, radio peaks and vehicle transients before release.
