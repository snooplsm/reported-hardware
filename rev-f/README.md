# R20 Mini · Rev F | One-piece vehicle reader

**Budgetary request for quotation · 23 December 2026**

Quote one complete exterior reader per vehicle. The only vehicle connection is a rear cable carrying switched +12 V and return. All imaging, inference, storage, SIM, radios and antennas reside in the same cylinder. This package defines design targets and nominal space reservations. Engineering prototypes and qualification must precede production.

[Open the interactive model](viewer.html) · [Exterior](device.png) · [Power and antennas](connections.png) · [Inside](internals.png) · [Exploded view](exploded.png) · [Rear](rear.png)

## Supplier response

Return [supplier-pricing.csv](supplier-pricing.csv) with per-reader prices for 1, 100 and 1,000 units in USD, MOQ, lead time, quote validity and deviations. Quote complete assembled, programmed, focused, leak-tested units. Identify minimum buys, yield assumptions, substitute grades and qualification costs separately. Provide a preliminary stack-up, tolerance study, measured test proposal and lead time to engineering samples.

| 16 GB baseline | 1 prototype | 100 readers | 1,000 readers |
|---|---:|---:|---:|
| Priced components per reader | $131.20 | $102.71 | $98.92 |
| Estimated factory cost per reader | $1,025.20–2,354.20 | $194.71–293.71 | $149.92–202.92 |

These estimates assume completed engineering. They exclude development, tooling, certification, freight, taxes, installation and recurring service. The target is below $200 per assembled unit. At 1,000 units, keep all remaining recurring costs to $101.07 or less at the modeled component prices. [Factory allowances](manufacturing.md) · [Component list and sources](bom.csv) · [Inventory and 32 GB option](component-cost.md) · [Discounts of at least 20%](discounts.md). The sensor is special order and the modem was listed as nonstocked. Confirm availability before committing.

## Installation envelope

| Feature | Quotation basis |
|---|---|
| Body | Ø37.5 mm (1.48 in). Front face to rear cap 131 mm (5.16 in), to cable collar 134 mm (5.28 in), through strain relief 141 mm (5.55 in). |
| Cable | One 200 mm (7.87 in) jacketed pigtail, Ø5.5 ±0.2 mm. Red 18 AWG fused switched positive and black 18 AWG return. Include sealed two-pin connector and mate. Allow separate space for bend radius, mating and service. The CAD cutaway illustrates the two cores. Supply a terminated cable. |
| Support | [Optional split saddle](cad/optional-saddle.step) around the alloy nose, 31–45 mm behind front face. Overall 69 × 45 × 14 mm (2.72 × 1.77 × 0.55 in), Ø4.5 mm holes on 55 mm centers. Include liner, retention hardware and independent mechanical tether. Design the vehicle bracket to suit the installation. Verify clamp force, vibration and aim retention. |
| Thermal path | Couple the processor to the aluminum nose through a compliant interface and internal heat spreader. Couple the LED ring separately to the nose. Reject heat through the shell without open vents. Verify stationary hot soak with concurrent radio, processor and illumination loads. |
| Weather sealing | Bond a 2 mm visible and near-IR transmitting window, black optical separator, UV-stabilized polycarbonate sleeve and rear cap. Pot the rear exit around the continuous jacket. Assemble dry. Specify bond preparation, material compatibility and condensation controls. Target IP67 and verify road spray separately. No ingress rating has been established. |
| Orientation | Keep GPS uppermost, LTE below and Wi-Fi/Bluetooth LE at the rear under plastic. Keep metal clear of the antenna areas. Evaluate sky visibility and radio performance at the intended grille position. |
| Weight | Nominal alloy nose 21.2 g plus plastic sleeve and lid 25.5 g. Report the mass of the complete unit including the harness and mount separately. |

[Assembly STEP](cad/R20-F-assembly.step) · [Board STEP](cad/board-stack.step) · [Nominal fit checks](fit-checks.txt) · [Power and restart design](power.md) · [Voltage-drop checks](wire-checks.txt) · [Antenna details](radio.md)

## Camera and electronics

* **Imaging.** One [OMNIVISION OV9284](https://www.ovt.com/products/ov9284/) global-shutter monochrome sensor for daylight and night, 1280 × 800, 3 µm pixels, up to 120 sensor frames/s. Daylight images are grayscale. Use ambient light in daylight. At night, synchronize eight 850 nm emitters to short exposures. Keep the [IR commissioning link](ir.md) open pending controlled testing. Check window reflection, focus shift, saturation and wet targets.
* **Optics.** Trial [12 mm f/2 M12 lens](https://hupuu.com/camera/lf12-m12-3mp-f2.0-ir) with 6.5 mm back focal length. Its listed −20 to +60 °C range limits the pilot. Verify sensor package, chief-ray compatibility, image coverage, focus, transmission at 850 nm and temperature before selection. Quote a higher-temperature alternative for hot installations.
* **Geometry.** At 20 ft a perpendicular 12 in target spans about 200 pixels by the pinhole model. At the same distance 70 mph of transverse relative motion gives about 1.03 pixels of blur in 50 µs. These estimates exclude defocus, angle, vibration, distortion and exposure error. Measure exact reads per pass and sustained capture, detection and OCR rates separately.
* **Boards.** Fit one 28 × 90.3 × 1.2 mm carrier, a Ø34.2 × 1.2 mm camera disc and a Ø34.2 × 0.8 mm IR ring inside the same housing. Solder the disc directly to the carrier at right angles for two-lane MIPI CSI-2 RAW10. Use five short internal ring leads. Verify impedance, assembly order, support, test access and strain relief. [Board positions](boards.png) · [Camera disc reservations](disc-zones.csv)
* **Processing.** RV1106G3 with 256 MiB DDR3L, 16 GB soldered eMMC, ESP32-C6-MINI-1-H4 Wi-Fi 6 and BLE, EG915Q-NA LTE Cat 1 bis with GNSS and a factory-installed MFF2 SIM. Program through internal pads before closing. Upload acknowledged events to one authenticated endpoint over either Wi-Fi or LTE. Trial optional 720p monochrome clips only after benchmarking recognition. See [compute, programming and software](compute.md).
* **Power cuts.** Two-wire key-off can interrupt a write. Use a read-only base system, power-fail detection, load shedding, transactional storage and recovery of pending uploads. The proposed reservoir cannot guarantee a complete shutdown. Measure event loss under repeated power interruption.

## Evidence and release gates

1. The [fit report](fit-checks.txt) covers 103 nominal solids. Complete the camera and carrier schematics and routing. Verify component heights, thermal interface compression, adhesive gaps, internal coax and power lead bends, installation tooling and actual assembly tolerances.
2. Review the [KiCad LED ring](R20-F-ring.kicad_pcb), [routing image](ring.png), [terminal list](ring-pins.csv) and [independent geometry check](ring-recheck.txt). Run native KiCad design-rule checks and supplier review. Approve footprints, polarity, mask, stencil and thermal copper before ordering.
3. Test all current limits, fault inhibition, pulse overlap and thermal behavior. Obtain a qualified optical safety assessment including foreseeable faults under [IEC 62471](https://webstore.iec.ch/en/publication/7076) and applicable requirements before field use. Measure real night return before accepting illumination power.
4. Run the [controlled-target acceptance protocol](validation/README.md) at 68–72 mph relative speed in dry and wet daylight and IR conditions. Score 15–20 ft and 19–20 ft independently. The example CSVs exercise the scorer and contain no hardware observations.
5. Verify installed RF performance, GPS fixes during upload, antenna tuning, boot recovery, firmware rollback, vehicle transients, vibration, thermal cycling, corrosion and leak performance after aging. Establish test limits and qualification scope with the vehicle integrator before production release.
