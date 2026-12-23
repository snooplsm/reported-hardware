# Reported R20 · Rev F | Component cost allowances

At 100 readers, the listed 16 GB components cost **$102.71 per reader**. That leaves **$97.29** within a $200 ceiling for everything else, rounded to cents. The complete manufacturing cost remains open. Obtain a delivered quote before committing to the target.

## USD per reader

The [priced component list](bom.csv) covers 27 lines and 34 items per reader. Each column uses the component order quantity for that build. The final row gives the full lot amount for the 16 GB option. Calculations retain distributor precision until display.

| Cost group | 1 reader | 100 readers | 1,000 readers |
| --- | ---: | ---: | ---: |
| Communications | $43.9200 | $33.7169 | $33.3154 |
| Compute | $46.8341 | $40.1166 | $38.4923 |
| Illumination | $11.6700 | $6.2828 | $4.5228 |
| Optics | $12.6000 | $12.6000 | $12.6000 |
| Power | $16.1800 | $9.9923 | $9.9923 |
| **16 GB subtotal** | $131.2041 | $102.7086 | $98.9228 |
| Extra for 32 GB | $11.1132 | $10.5534 | $12.0009 |
| **32 GB subtotal** | $142.3173 | $113.2620 | $110.9237 |
| 16 GB components for whole lot | $131.20 | $10,270.86 | $98,922.80 |

**Storage choice.** Replace only U23 with [Samsung KLMBG2JETD-B041](https://www.lcsc.com/product-image/C2803245.html) at $30.9586 for one or $27.6622 at 30 and up. The listing showed 447 units. Both options share flash across boot, rollback, models and queued events. Specify the usable queue requirement after partitioning and reserve. Verify wear, power loss recovery and cold operation. The quoted [16 GB](https://www.lcsc.com/product-detail/C499919.html) and [32 GB](https://www.lcsc.com/product-detail/C2803245.html) devices list −25 to +85 °C operation.

**Compute limits.** The 256 MiB RV1106G3, eMMC and onboard-antenna ESP32-C6 form the compute group. A quarter-second of 1280 × 800 at 120 fps in 16-bit buffers uses 58.6 MiB before alignment and software. Verify frame timing, RAM peak, model accuracy, radio throughput and thermal limits together. The bare processor requires separate rails, clocking and firmware integration.

## Purchasing basis

USD allowances reviewed 2026-12-23. The CSV records the source, part count, stock snapshot, selected minimum price break, per-part price, per-reader extension and whole-lot extension. Rebuild offline with `python design/cost.py` from this folder. The [historical source table](design/rev-d-reference.csv) contributes only U5 through U16 and the eight emitters. Quote the integrated Wi-Fi antenna once with U24.

- At 100 readers the order needs 800 LEDs at the 500-piece price of $0.556. At 1,000 it needs 8,000 at the 4,000-piece price of $0.336. The five [IR control parts](ir.md) add $3.43 for one and $1.8348 per reader at either volume.
- The 1,000-reader estimate uses the indicated 112-piece flash, 650-piece radio and 250-piece antenna breaks. Other unchanged rates carry forward from the smaller lot. These are conservative budget inputs. Reprice full reels, packaging minimums and additional discounts. [J1 conversion and installation](radio.md) use a yen-based distributor estimate.
- The OV09284 sensor is special order. Confirm lead time, package, image-circle coverage, lens chief-ray compatibility, daylight and IR focus, temperature range and software support. U12 was nonstocked with an estimated 18-week lead. U22 uses the IR allowance, with a separate listing showing $0.1765 at 100. Confirm its exact order code.

### Stock exceptions

Shortfalls count components against cached inventory and assume no replenishment. Listed stock is unreserved. A blank count indicates missing evidence. Confirm every line before ordering.

- **100 readers** — U12 (short 100), D1-D8 (short 800), LENS (unconfirmed), U2 (short 100), U6 (short 100), U9 (short 100).
- **1,000 readers** — J1 (short 2), J4 (short 539), U12 (short 1000), U23 (short 124), U24 (short 788), D1-D8 (short 8000), LENS (unconfirmed), U2 (short 1000), U3 (short 535), U6 (short 1000), U9 (short 1000).

## Add to the supplier quotation

Include processor power and clock circuits, switching passives, input protection, filters, RF sockets and matching, lamp interlocks, timing components, internal interconnects, PCB fabrication, assembly and programming. Price the lens mount, window, seals, thermal path, shell, bracket, fasteners, [two-wire harness](power.md) and strain relief. Include test time, focus and sealing checks, yield loss, packaging, freight and duties. Separate development, fixtures, tooling, environmental and radio qualification, IR safety assessment, connectivity and cloud charges.
