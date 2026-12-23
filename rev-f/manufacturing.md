# Manufacturing budget · Rev F

**Engineering estimates for supplier review.** USD at the factory, 23 December 2026. The [27 priced component lines](bom.csv) are combined with nine unquoted ranges below. The ranges are planning assumptions only. Obtain supplier bids before committing to a run.

| USD per device | 1 prototype | 100 units | 1,000 units |
|---|---:|---:|---:|
| Support electronics | 45–100 | 12–24 | 8–15 |
| Circuit boards | 120–280 | 9–18 | 5–10 |
| Assembly | 180–480 | 12–25 | 7–14 |
| Barrel and cooling | 280–740 | 20–47 | 9–19 |
| Optics and seals | 45–110 | 7–15 | 4–9 |
| Power lead | 26–58 | 9–16 | 6–11 |
| Retention | 28–80 | 4–9 | 2–5 |
| Final test | 75–155 | 12–22 | 6–12 |
| Factory variance | 95–220 | 7–15 | 4–9 |
| **Other factory allowances** | 894–2223 | 92–191 | 51–104 |
| **16 GB components** | 131.20 | 102.71 | 98.92 |
| **16 GB total** | 1025.20–2354.20 | 194.71–293.71 | 149.92–202.92 |
| **32 GB total** | 1036.32–2365.32 | 205.26–304.26 | 161.92–214.92 |
| **16 GB lot** | 1,025.20–2,354.20 | 19,470.86–29,370.86 | 149,922.80–202,922.80 |

**The $200 target.** At 1,000 units the 16 GB component allowance leaves $101.0772 for the rest. A strict sub-$200 bid needs those costs at or below $101.07. For 32 GB the cap is $89.07. Availability, assembly yield, RF and thermal revisions can materially change both figures.

The prototype assumes one set of machined parts and populated boards from a completed layout. Separate engineering, software, board spins, molds, fixtures, carrier approval, qualification, duty, shipping, tax, installation, connectivity and service. The harness includes a mating end and a fuse allowance. Vehicle-specific wiring beyond the mating end is excluded.

Use [supplier-pricing.csv](supplier-pricing.csv) for price returns. Enter extended recurring prices per reader, including the stated quantity. Reconcile scope to avoid double counting.
