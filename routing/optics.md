# R20 camera board · U2 routing review

**Hold the sensor footprint and fanout.** The [Rev F BOM](../rev-f/bom.csv) specifies OV09284-E64Y-PB. The manufacturer confirms the exact variant. The public sources and local hardware files reviewed do not provide a verified revision 1B bump map, land pattern, pin table or application schematic. Reserve optical space and keep U2 out of fabrication data until those records are checked.

## Verified information

[OMNIVISION's OV9284 brief, v1.3, page 2](https://www.ovt.com/wp-content/uploads/2024/06/OV9284-PB-v1.3-WEB.pdf#page=2) identifies PB as a monochrome, lead-free 64-terminal automotive CSP, revision 1B, supplied in trays with a protective film and bottom-right removal tab. The 1B ordering suffix omits film. RB uses tape and reel with film. The film tab gives no A1 orientation. [DigiKey's listing](https://www.digikey.com/en/products/detail/omnivision-technologies-inc/OV09284-E64Y-PB/25322995) uses generic bulk packaging and lists only the analog supply. Confirm delivery packaging before setting up assembly.

| Item | Verified function | Routing consequence |
|---|---|---|
| Mechanics | [Manufacturer overview](https://www.ovt.com/products/ov9284/) gives a nominal 5.2 × 4.5 mm body. The image area is 3.896 × 2.453 mm. Lens chief ray angle is 26.78° nonlinear. | Confirm optical center, tilt, cover glass and image-plane height against the M12 lens. Avoid inferring pitch or a centered 8 × 8 array from body size and terminal count. |
| Power | Nominal 2.8 V analog, 1.2 V core, 1.8 V I/O. The brief lists 156 mW active. | Budget all three rails. Per-rail peaks, sequence, filtering and local bypass values remain open. |
| Video | 1296 × 816 active array, 1280 × 800 output up to 120 fps, two-lane MIPI, RAW8/10. | Reserve a clock pair and two data pairs. RAW10 at 120 fps averages 614.4 Mb/s per lane for pixels alone. Obtain exact mode timing, lane order, polarity and receiver limits. |
| Control | The block diagram shows SCCB, SID, XVCLK, XSHUTDOWN, FSIN, STROBE and ILPWM. | The [IR proposal](../rev-f/ir.md) can assume 1.8 V I/O and strobe for planning. Validate output pin, drive levels, idle state, polarity and exposure timing before connecting U20. |

## Required before release

Request the following for **OV09284-E64Y-PB, revision 1B** via [OMNIVISION Technical Support](https://www.ovt.com/support/technical-support/). The support page asks about NDA status and directs new agreement requests to [Sales](https://www.ovt.com/contact-sales/).

1. Obtain the controlled package drawing, marked top and bottom views, complete bump coordinates and recommended PCB land, mask, stencil and assembly specifications.
2. Obtain the full pin table and reference circuit covering power and grounds, reserved and test pins, straps, pulls, clock, reset, SCCB and MIPI. Include power sequencing and the strobe waveform for the chosen mode.
3. Cross-check all 64 terminals against the released symbol, footprint and netlist. Independently check mirrored orientation and optical alignment. OV9281 drawings and module connector pinouts cannot establish this footprint.
