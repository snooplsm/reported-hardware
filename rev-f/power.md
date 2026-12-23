# R20 Rev F · Two-wire power and recovery

**One sealed reader, one rear cable, two conductors.** Power comes from a vehicle-approved, key-switched 12 V accessory supply rated for the load. The reader starts when power appears and stops when it disappears. Key-off provides no advance warning. There is no internal battery, separate ignition lead, external data cable or secondary electronics box.

## Harness for quotation

| Cavity | Wire | Connect to |
| --- | --- | --- |
| 1 | Red · 18 AWG stranded copper | Fused switched +12 V |
| 2 | Black · 18 AWG stranded copper | Approved vehicle return point. Keep load current off the enclosure and bracket. |

- Specify a 200 mm pigtail from rear exit to connector, round jacket **5.5 ±0.2 mm OD**, two individually insulated TXL conductors, each nominally **1.98 mm OD** per this [18 AWG example](https://www.waytekwire.com/product/prysmian-140586-91-automotive). Confirm actual jacket tooling, bend radius and sealing tolerances. A 7.2 mm bore leaves 0.85 mm radial potting space at nominal dimensions. Bond to the continuous jacket, block wicking along strands and strain-relieve both ends. Verify adhesion, pull, flex and completed-unit ingress after aging.
- Device end uses a [DEUTSCH DTM04-2P](https://www.te.com/en/product-DTM04-2P.html) and two [0460-010-20141 pins](https://www.te.com/en/product-0460-010-20141.html). The powered harness uses a [DTM06-2S](https://www.te.com/en/product-DTM06-2S.html) and two [0462-005-20141 sockets](https://www.te.com/en/product-0462-005-20141.html). Include [WM-2P and WM-2S wedgelocks](https://www.te.com/content/dam/te-com/documents/industrial-and-commercial-transportation/global/Terminals%20and%20Connectors_TS-ICT-T%26CCAT.pdf#page=120). Verify cavity numbers on the manufacturer's mating views, crimp pull force and individual wire seals.
- Follow the specific vehicle's accessory-load guidance. [GM's upfitter guide](https://www.gmupfitter.com/wp-content/uploads/2021/06/2018_Elec_BPrac_093017.pdf#page=25) distinguishes load-capable feeds from signal circuits. Start with a [3 A MINI blade fuse](https://www.littelfuse.com/assetdocs/littelfuse_datasheet_297_mini32v.pdf?assetguid=42c9dd21-a88e-4328-8e67-2f832444faf1#page=2) near the branch source. Confirm fuse coordination against measured inrush, hot harness rating and fault current before installation.

## Electrical limits to verify

Budget 10.5–16 V after the fuse, 1.5 A continuous and 2 A peak. Specify ≤25 mΩ/m per conductor at 20 °C and ≤50 mΩ total aged connections. Using the [copper temperature coefficient](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular31e3.pdf#page=79) at 85 °C, peak round-trip drop is **0.351 V at 2 m** and **0.602 V at 4 m** one way, including the pigtail. The 4 m case leaves 9.898 V at the reader before onboard protection. Test transmitter peaks, illumination, startup and cable heating together. See [calculations](wire-checks.txt) and [offline script](wire.py).

Use input surge suppression, an overvoltage disconnect, damped filtering, inrush control and a reverse-blocking stage such as [LM74700-Q1 plus N-MOSFET](https://www.ti.com/product/LM74700-Q1) ahead of the local reservoir. Reverse blocking alone cannot clamp load dump. Validate the intended vehicle's transient profile, cold crank, jump start, reverse wiring and short circuits.

## What survives key-off

1. Power a [TPS37-Q1 voltage detector](https://www.ti.com/product/TPS37-Q1) from the isolated reservoir. Sense the protected feed **before** reverse blocking. Target 9.5 V falling, with an input discharge path so a disconnected wire cannot float. A hardware latch immediately inhibits IR, sheds radio loads and signals power loss to the processor. Stop accepting new writes and attempt an orderly stop only while energy permits. An independent reservoir monitor must assert reset and disable conversion before rails fall out of specification. Model a 7 V cutoff and validate thresholds, delay and hysteresis. Require a stable restored feed before restart.
2. **A clean shutdown cannot be guaranteed.** At 5 W remaining load, 80% efficiency and 9 V falling to 7 V, effective capacitance C = 2Pt / [η × (9² − 7²)]. A 470 µF example provides only **1.2 ms**. Holding 100 ms needs about **39 mF** and two seconds needs **0.78 F** before ESR, delay, aging and cold derating. These are sizing examples. No large reserve bank is assumed to fit.
3. Boot a read-only signed OS with volatile temporary files. Keep the event queue in a dedicated writable area using short [SQLite WAL transactions](https://sqlite.org/wal.html) and [synchronous=FULL](https://sqlite.org/pragma.html#pragma_synchronous) on every writing connection. Persist each event and unique ID before acknowledgment. Checkpoint while power is healthy. On restart recover the journal, verify integrity and retry unconfirmed uploads by ID. Uncommitted frames can be lost. [Flash that fails to honor flush requests](https://www.sqlite.org/howtocorrupt.html) can also lose committed data.
4. Interrupt power repeatedly during capture, commits, checkpoints, uploads and updates. Verify restart, rollback, retained records, duplicate suppression and IR remaining off after every fault. Record worst-case loss with the selected storage device before claiming durability.
