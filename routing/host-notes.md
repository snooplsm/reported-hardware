# RV1106G3 and eMMC interconnect study

**Placement and escape routing only.** [host_core.py](host_core.py) contains the U1 and U23 component contacts. Local coordinates in millimetres are centred on each package, viewed from above, with X right and Y down. A back-side placement mirrors the part once. These are nominal contact envelopes. Obtain approved footprints, stencils, mask openings and assembly drawings before fabrication.

## Source and pad basis

- **U1** uses the [Rockchip RV1106 data sheet, Rev 2.0, Figs. 2-2 and 2-4 through 2-7](https://rockchip.fr/RV1106%20datasheet%20V2.0.pdf#page=16). The G3 has 128 peripheral contacts on a 12.3 mm square QFN, plus grounded exposed pad 129. Pin 1 starts near the upper left. Numbering proceeds down the left edge. The model uses 0.35 mm pitch, 0.13 × 0.40 mm nominal leads and a 7 mm square exposed paddle. A 13 mm placement allowance covers the body only approximately. Determine toe and heel allowances, paste division, ground vias, copper fill and assembly tolerances with the board house.
- **Signal assignments** use the [Luckfox Core1106 schematic](https://wiki.luckfox.com/Core1106/Pinout/) under Core1106-Sch, processor U2 sections A–D, and the [G3 model table](https://wiki.luckfox.com/Core1106/Introduction/). The schematic uses common G-series symbols, including one camera section marked G2. Check the controlled G3 pin list and pinmux revision before release. The 112 module-edge numbers do not apply to the bare processor.
- **U23** follows the [Samsung KLMAG1JETD-B041 package table and Fig. 1, p. 5](https://www.pilover.com/wp-content/uploads/2020/05/KLMAG1JETD-B041.pdf#page=5) and the [KiCad JEDEC eMMC 153-ball map](https://gitlab.com/kicad/libraries/kicad-footprints/-/blob/027bba1aa8f822934d86f1d3ca16c7827733954b/Package_BGA.pretty/LFBGA-153_11.5x13mm_Layout14x14_P0.5mm.kicad_mod). The 11.5 × 13 mm body uses a depopulated 14 × 14 array on 0.5 mm pitch with A1 upper left, skipping I and O. The 0.30 mm contact envelope is a ball-size proxy. Confirm the finished circular land diameter and solder mask registration. The Luckfox drawing uses a different memory package. Only its host interface is relevant here.

## Applied support network

[core_support.py](core_support.py) overlays the base contact map with the proposed support circuit. It adds the SD card detect strap, recovery input, codec bypass and 22 Ω series links R407–409 for CAM_XCLK, SDIO_CLK and EMMC_CLK. The processor pins on these paths use the _SRC suffix. Y401 and Y402, pull resistors, bypass parts, power filters and TP401–409 are provisional. TP401 is USB_VBUSDET access. R417 defaults unpopulated. The separate processor supplies still require regulators and a sequencing circuit. Compare with the [Core1106 reference schematic](https://wiki.luckfox.com/assets/files/Core1106-75c4bf40ace3640ddb05ede0677ad4ca.pdf).

## Bus plan

| Bus | Processor contacts | Endpoint or action |
| --- | --- | --- |
| eMMC | D0–D7 = 41, 42, 44, 39, 40, 38, 45, 46. CMD 47. CLK 48. | U23 A3, A4, A5, B2, B3, B4, B5, B6 in order. CMD M5, CLK M6. |
| Camera CSI | D0 ± = 128/127, D1 ± = 124/123, CLK0 ± = 126/125. | Two-lane D-PHY through J20. Positive contact first. Verify skew and mode against the actual sensor. |
| Camera control | Pin 2 MIPI_CLK0_OUT, 3 GPIO3_C5, 6 I2C3_SCL_M2, 8 I2C3_SDA_M2. | Proposed reset via GPIO3_C5. Verify active-low behaviour, powered-off isolation, bus pulls and clock drive in the 1.8 V camera bank. |
| USB | D+ 27, D− 26, VBUSDET 25. | Pair runs to the common side of U13. Design the host/device role, VBUS detect conditioning, VBUS switch and recovery path separately. |
| Wi-Fi | SDMMC D0–D3 = 14, 12, 18, 17. CMD 16. CLK 15. Bank supply 13. | The SDIO_* board names denote the [ESP Hosted SDIO transport](https://github.com/espressif/esp-hosted-linux/blob/master/docs/reference/supported-hardware.md). These U1 pins are the SDMMC peripheral wired to wireless in the Luckfox reference. Use a fixed 3.3 V bus. Confirm device-tree support, reset timing and pin bias. Do not also enable a removable-card port on these pins. |

If moving Wi-Fi to the dedicated SDIO_M0 mux, reroute all six functions together. D0–D3 would use 110, 109, 114, 113, CMD 112 and CLK 111 with VCCIO5 on 108. This alternate mux is unassigned in the file.

## Power and open items

- The reference connects the flash I/O bank on 43 and the memory I/O supply to the 3.3 V rail. U23 VCC goes to E6, F5, J10, K9. VCCQ goes to C6, M4, N4, P3, P5. Use compatible boot timing at 3.3 V. Do not assume HS200 or HS400 operation at this voltage. Confirm signal termination, reset behaviour, rail ramp, local capacitors, erase/write endurance and power-loss handling.
- U23 K5 is EMMC_RST_N. Its bias or drive is unresolved. The reference memory has an optional unpopulated pull-up and offers no confirmed processor reset endpoint. C2 is the memory's internal VDDI node. Add the specified local bypass without externally driving it. H5 is the data strobe, unused in this configuration. Other positions can be NC or reserved for future use. Leave these no-net balls out of routing.
- U1 unassigned contacts are represented by None. They include unused muxes and unresolved functions. This designation gives no permission to leave required inputs floating. Pin 57 and paddle 129 are grounds. Preserve separate logic, CPU and DDR supplies. Provide the missing regulators, sequencing, bypassing, PLL and analog filters, RTC supply, bias resistors, crystal networks, reset, recovery and programming access. A named power net or a single contact does not establish a working power circuit. Confirm unused codec and Ethernet pin treatment.
- Select control GPIOs only after boot-state and firmware review, including modem power, Wi-Fi enable, IR permission and fault, sensor rail enables and USB select. Restore required series components and ESD protection. Perform endpoint continuity, return-path, controlled-impedance, length, timing and manufacturability review before using any exported routing. Check the G3 QFN and eMMC ball map against actual orderable samples.
