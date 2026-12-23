# R20 Rev F · One onboard processor

U1, U23, U24, the modem and a soldered SIM share the same 28 × 90.3 mm carrier inside the cylinder. See the [component list](bom.csv) and [radio layout](radio.md). The earlier split design is superseded.

| Selected parts | 100 readers, USD each |
|---|---:|
| [RV1106G3 with 256 MiB integrated DDR3L](https://www.lcsc.com/product-image/C5328706.html) | 19.9400 |
| [Samsung KLMAG1JETD-B041 16 GB eMMC](https://www.lcsc.com/product-image/C499919.html) | 17.1088 |
| [ESP32-C6-MINI-1-H4 with PCB antenna](https://www.lcsc.com/product-image/C6553337.html) | 3.0678 |
| **Subtotal excluding rails and board** | **40.1166** |

This choice supports 2.4 GHz Wi-Fi 6 and Bluetooth LE. Do not substitute the external-antenna 1U variant. The operating system, update slots, models, logs and queue share storage. Quote a 32 GB alternative if 16 GB of usable event space is required. Verify reliable operation at the enclosure temperature.

## Engineering checks before changing the board

1. **Boot and storage.** The [Rockchip RV1106 data sheet, pp. 7–8](https://rockchip.fr/RV1106%20datasheet%20V2.0.pdf#page=7) lists 2 Gbit of integrated DDR3L for G3 and an eMMC 4.51 host supporting HS200. Use a dedicated eMMC bus. Confirm ROM boot, recovery, bus width, voltage and negotiated timing with each actual eMMC 5.1 part. Verify update rollback, safe flush and power interruption while writing. LCSC lists [16 GB](https://www.lcsc.com/product-detail/C499919.html) and [32 GB](https://www.lcsc.com/product-detail/C2803245.html) at −25 to +85 °C operation. Obtain manufacturer lifecycle, endurance and retention evidence. A colder installation requires a different grade or an approved cold-start strategy.
2. **Wireless and modem.** [Espressif's Linux transport matrix](https://github.com/espressif/esp-hosted-linux/blob/master/docs/reference/supported-hardware.md) supports the C6 over SDIO. Reserve USB host for the LTE modem. Check simultaneous pin multiplexing, reset and handshake lines, signal levels and kernel compatibility. Verify both Bluetooth and Wi-Fi together with the actual Linux build. Confirm radio firmware, coexistence and antenna keepout prior to layout release.
3. **Camera and AI.** The [RV1106G3 camera interface](https://rockchip.fr/RV1106%20datasheet%20V2.0.pdf#page=12) accepts two-lane CSI-2 and RAW10. The published ISP mode of 3840 × 2160 at 15 fps is close in active pixel rate to 1280 × 800 at 120 fps. Prove the actual short-frame mode, packet timing, RAM use and recognition throughput with the directly connected sensor, radios and storage running. Verify model conversion and accuracy with the [Rockchip RKNN toolchain](https://github.com/airockchip/rknn-toolkit2).
4. **Installed cost.** A bare processor requires new power rails, reset sequencing, clock sources, bypassing, high-speed layout and factory programming. Quote these items, eMMC BGA inspection, yield and one-time engineering separately. Use the development module only on a bench fixture until the custom board passes these checks.


## Signal and software scope

* Run two short CSI-2 pairs and a differential clock from the sensor disc directly across the right-angle joint into the processor. This eliminates two link ICs and the external image cable. Reserve continuous reference ground, several return pins, clock, SCCB, reset, power and local strobe control. Confirm the joint impedance and strain relief before final layout.
* U12 provides North American LTE Cat 1 bis and GPS. Use USB host for modem control with a separately isolated service path on internal pogo pads. U4 is a factory-fitted MFF2 subscriber chip. Activate it through the selected carrier. Provision keys, identity, ICCID, APN and firmware at the factory before sealing. Enable authenticated BLE pairing only during authorized setup.
* Upload events over either Wi-Fi or LTE to the same TLS endpoint. Store an encrypted, bounded queue, send an idempotent event ID and capture timestamp with position and fix age, reject stale fixes, wait for server acknowledgment, then expire local data per policy. Test abrupt power removal during every stage. Use a read-only base system and signed rollback images.
* Optional monochrome video can use the [Rockchip hardware encoder](https://www.rock-chips.com/uploads/pdf/2022.8.26/192/RV1106%20Brief%20Datasheet.pdf). A 1280 × 720, 30 fps, 2 Mb/s H.264 trial would store about 2.5 MB per ten-second clip or 900 MB per hour before overhead. Keep clips disabled by default. This is a planning mode, with no new wire or second camera. Measure actual memory, exposure behavior, dropped frames and upload stability before enabling it. The sensor rate and OCR throughput are independent.
