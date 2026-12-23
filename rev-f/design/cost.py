"""Build the Rev F 16 GB component CSV and 16/32 GB comparison, offline.

Run with Python 3.9+. Prices are point-in-time USD allowances. Volumes count
readers. Each price tier counts individual parts, including all eight LEDs.
"""

import csv
from dataclasses import dataclass
from decimal import Decimal as D
from pathlib import Path


DESIGN = Path(__file__).resolve().parent
ROOT = DESIGN.parent
BUILDS = (1, 100, 1000)
REVIEWED = "2026-12-23"
DK = "https://www.digikey.com/en/products/detail/"
LCSC = "https://www.lcsc.com/product-image/"


@dataclass(frozen=True)
class Part:
    group: str
    ref: str
    function: str
    mpn: str
    seller: str
    stock: object
    tiers: tuple
    url: str
    note: str = ""
    qty: int = 1

    def price(self, units):
        threshold, usd = max(tier for tier in self.tiers if tier[0] <= units * self.qty)
        return threshold, D(usd)

    def cost(self, units):
        return self.qty * self.price(units)[1]

    def status(self, units):
        if self.stock is None:
            return "unconfirmed"
        shortage = self.qty * units - self.stock
        return f"short {shortage}" if shortage > 0 else "listed"


def parts():
    # Only the specified unchanged parts are carried forward.
    keep = {f"U{i}" for i in range(5, 17)} | {"D1-D8"}
    with (DESIGN / "rev-d-reference.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            ref = row["ref"]
            if ref not in keep:
                continue
            keep.remove(ref)
            group = "Power"
            name = row["function"]
            if ref == "U7":
                name = "Supervisor supply"
            tiers = ((1, row["single_usd"]), (int(row["break_qty"]), row["break_usd"]))
            if ref == "D1-D8":
                group = "Illumination"
                tiers += ((4000, "0.336"),)
            elif ref in ("U12", "U13"):
                group = "Communications"
            yield Part(group, ref, name, row["manufacturer_part"], row["distributor"],
                       int(row["listed_stock"]), tiers, row["url"], row["note"],
                       int(row["qty_per_reader"]))
    if keep:
        raise ValueError(f"Missing price references: {sorted(keep)}")

    yield Part("Compute", "U1", "Processor with 256 MiB DDR3L", "RV1106G3", "LCSC", 1648,
               ((1, "22.5118"), (30, "19.9400")), LCSC + "C5328706.html",
               "Allow separately for processor rails and clocks.")
    yield Part("Compute", "U23", "16 GB soldered eMMC", "KLMAG1JETD-B041", "LCSC", 876,
               ((1, "19.8454"), (30, "17.1088"), (112, "15.6613")), LCSC + "C499919.html",
               "Shared boot and event storage. Check flash endurance and temperature.")
    yield Part("Compute", "U24", "Wi-Fi 6 and BLE with PCB antenna", "ESP32-C6-MINI-1-H4", "LCSC", 212,
               ((1, "4.4769"), (100, "3.0678"), (650, "2.8910")), LCSC + "C6553337.html",
               "Integral antenna requires clearance at board edge.")
    yield Part("Optics", "U2", "Global shutter sensor", "OV09284-E64Y-PB", "DigiKey", 0,
               ((1, "7.20"),), DK + "omnivision-technologies-inc/OV09284-E64Y-PB/25322995",
               "Special order. Confirm suffix and lead time. No immediate stock assumed.")
    yield Part("Optics", "LENS", "12 mm f/2 M12 lens", "LF12-M12-3MP-F2.0-IR", "Hupuu", None,
               ((1, "5.40"),), "https://hupuu.com/camera/lf12-m12-3mp-f2.0-ir",
               "Sample lens. Verify temperature range and compatibility with U2.")
    yield Part("Power", "U3", "Power supervisor", "PIC16F15313-E/RF", "DigiKey", 465,
               ((1, "0.90"), (100, "0.74")), DK + "microchip-technology/PIC16F15313-E-RF/7164768")
    yield Part("Communications", "U4", "Soldered SIM", "VIOT-1SIM-MFF2-NA", "DigiKey", 7304,
               ((1, "3.67"),), DK + "velocity-iot/VIOT-1SIM-MFF2-NA/28770833",
               "Activation and data plan excluded.")
    yield Part("Communications", "J1", "LTE adhesive flex and lead", "AC81007-100UF", "Marutsu", 998,
               ((1, "5.04"), (100, "3.35"), (250, "3.13")),
               "https://www.marutsu.co.jp/GoodsDetail.jsp?salesGoodsCode=51341035",
               "Converted yen estimate per radio.md. Obtain US quote. Board socket extra.")
    yield Part("Communications", "J4", "Passive GNSS flex and lead", "ANT-GNFPC-SAHL150UF", "DigiKey", 461,
               ((1, "4.68"), (100, "3.5257"), (250, "3.3442")),
               DK + "te-connectivity-linx/ANT-GNFPC-SAHL150UF/22481923",
               "50 mm lead. Board socket extra. Retain 250-piece budget tier for 1000 readers.")
    for ref, name, path, stock, single, hundred in (
        ("U19", "IR current sinks", "onsemi/CAT4104VP2-GT3/2271398", 51207, "0.90", "0.51130"),
        ("U20", "Strobe translator", "texas-instruments/TXU0101DCKR/16585650", 40114, "0.77", "0.42980"),
        ("U21", "IR pulse timer", "texas-instruments/CD74HC221PWR/475922", 9036, "0.92", "0.52290"),
        ("U22", "IR permission gate", "texas-instruments/SN74LVC1G11DBVR/637182", 96510, "0.32", "0.16650"),
        ("Q19", "IR high-side FET", "alpha-omega-semiconductor-inc/AO3401A/1855943", 443245, "0.52", "0.20430"),
    ):
        note = "IR budget allowance. Recheck exact suffix and pricing." if ref == "U22" else ""
        yield Part("Illumination", ref, name, path.split("/")[1], "DigiKey", stock,
                   ((1, single), (100, hundred)), DK + path, note)


UPGRADE = Part("Compute", "U23", "32 GB soldered eMMC", "KLMBG2JETD-B041", "LCSC", 447,
               ((1, "30.9586"), (30, "27.6622")), LCSC + "C2803245.html")


def csv_record(p):
    record = dict(reviewed=REVIEWED, group=p.group, ref=p.ref, function=p.function,
                  manufacturer_part=p.mpn, qty_per_reader=p.qty, seller=p.seller,
                  listed_stock=p.stock, note=p.note, url=p.url)
    for n in BUILDS:
        threshold, price = p.price(n)
        record.update({f"qty_{n}": n * p.qty, f"tier_qty_{n}": threshold,
                       f"usd_each_{n}": price, f"usd_per_reader_{n}": p.cost(n),
                       f"usd_lot_{n}": n * p.cost(n), f"stock_{n}": p.status(n)})
    return record


def costs(items):
    return [sum(p.cost(n) for p in items) for n in BUILDS]


def line(label, values, digits=4):
    return "| " + label + " | " + " | ".join(f"${v:,.{digits}f}" for v in values) + " |"


def report(items):
    total = costs(items)
    alternate = costs([UPGRADE if p.ref == "U23" else p for p in items])
    group_lines = [line(group, costs([p for p in items if p.group == group]))
                   for group in sorted({p.group for p in items})]
    shortages = [f"- **{n:,} readers** — " + ", ".join(
        f"{p.ref} ({p.status(n)})" for p in items if p.status(n) != "listed") + "."
        for n in (100, 1000)]
    return f"""# Reported R20 · Rev F | Component cost allowances

At 100 readers, the listed 16 GB components cost **${total[1]:.2f} per reader**. That leaves **${200-total[1]:.2f}** within a $200 ceiling for everything else, rounded to cents. The complete manufacturing cost remains open. Obtain a delivered quote before committing to the target.

## USD per reader

The [priced component list](bom.csv) covers {len(items)} lines and {sum(p.qty for p in items)} items per reader. Each column uses the component order quantity for that build. The final row gives the full lot amount for the 16 GB option. Calculations retain distributor precision until display.

| Cost group | 1 reader | 100 readers | 1,000 readers |
| --- | ---: | ---: | ---: |
{chr(10).join(group_lines)}
{line("**16 GB subtotal**", total)}
{line("Extra for 32 GB", [b-a for a,b in zip(total, alternate)])}
{line("**32 GB subtotal**", alternate)}
{line("16 GB components for whole lot", [n*t for n,t in zip(BUILDS, total)], 2)}

**Storage choice.** Replace only U23 with [Samsung {UPGRADE.mpn}]({UPGRADE.url}) at $30.9586 for one or $27.6622 at 30 and up. The listing showed 447 units. Both options share flash across boot, rollback, models and queued events. Specify the usable queue requirement after partitioning and reserve. Verify wear, power loss recovery and cold operation. The quoted [16 GB](https://www.lcsc.com/product-detail/C499919.html) and [32 GB](https://www.lcsc.com/product-detail/C2803245.html) devices list −25 to +85 °C operation.

**Compute limits.** The 256 MiB RV1106G3, eMMC and onboard-antenna ESP32-C6 form the compute group. A quarter-second of 1280 × 800 at 120 fps in 16-bit buffers uses 58.6 MiB before alignment and software. Verify frame timing, RAM peak, model accuracy, radio throughput and thermal limits together. The bare processor requires separate rails, clocking and firmware integration.

## Purchasing basis

USD allowances reviewed {REVIEWED}. The CSV records the source, part count, stock snapshot, selected minimum price break, per-part price, per-reader extension and whole-lot extension. Rebuild offline with `python design/cost.py` from this folder. The [historical source table](design/rev-d-reference.csv) contributes only U5 through U16 and the eight emitters. Quote the integrated Wi-Fi antenna once with U24.

- At 100 readers the order needs 800 LEDs at the 500-piece price of $0.556. At 1,000 it needs 8,000 at the 4,000-piece price of $0.336. The five [IR control parts](ir.md) add $3.43 for one and $1.8348 per reader at either volume.
- The 1,000-reader estimate uses the indicated 112-piece flash, 650-piece radio and 250-piece antenna breaks. Other unchanged rates carry forward from the smaller lot. These are conservative budget inputs. Reprice full reels, packaging minimums and additional discounts. [J1 conversion and installation](radio.md) use a yen-based distributor estimate.
- The OV09284 sensor is special order. Confirm lead time, package, image-circle coverage, lens chief-ray compatibility, daylight and IR focus, temperature range and software support. U12 was nonstocked with an estimated 18-week lead. U22 uses the IR allowance, with a separate listing showing $0.1765 at 100. Confirm its exact order code.

### Stock exceptions

Shortfalls count components against cached inventory and assume no replenishment. Listed stock is unreserved. A blank count indicates missing evidence. Confirm every line before ordering.

{chr(10).join(shortages)}

## Add to the supplier quotation

Include processor power and clock circuits, switching passives, input protection, filters, RF sockets and matching, lamp interlocks, timing components, internal interconnects, PCB fabrication, assembly and programming. Price the lens mount, window, seals, thermal path, shell, bracket, fasteners, [two-wire harness](power.md) and strain relief. Include test time, focus and sealing checks, yield loss, packaging, freight and duties. Separate development, fixtures, tooling, environmental and radio qualification, IR safety assessment, connectivity and cloud charges.
"""


def main():
    items = sorted(parts(), key=lambda p: (p.group, p.ref))
    if len(items) != 27 or len({p.ref for p in items}) != len(items):
        raise ValueError("Check component count and reference uniqueness")
    rows = [csv_record(p) for p in items]
    with (ROOT / "bom.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (ROOT / "component-cost.md").write_text(report(items), encoding="utf-8")
    print(line("16 GB", costs(items)))
    print(line("32 GB", costs([UPGRADE if p.ref == "U23" else p for p in items])))


if __name__ == "__main__":
    main()
