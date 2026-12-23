"""Offline design arithmetic only. No device access, GPIO or lab controls."""
from decimal import Decimal
from pathlib import Path

distance = 6.096
rev_d = (5 - 2 * 1.45) / (68 + 4 * 0.135)
rev_e = 0.060     # CAT4104 table 6, 2.10 kohm
peak_limit = 0.066    # bench acceptance ceiling, measured per leg
r = 68.1
trip = (25230 / (r * 1.01)**1.016, 23950 / r**0.977,
        22980 / (r * .99)**.94)
drop = 4.75 - 2 * 1.75 - 0.30 * (.135 + .100) - .100 - peak_limit * 4.7 * 1.01
assert min(trip) > 300 and drop > .4
lines = [
    "R20 Mini E | calculations only | assumed 20 ft on-axis, no optical losses",
    f"Rev D {rev_d*1000:.2f} mA vs E {rev_e*1000:.2f} mA per string. Ratio {rev_e/rev_d:.3f}",
    "U11 min / typ / max trip (mA) " + " / ".join(f"{v:.1f}" for v in trip),
    f"Low rail, high Vf model: sink voltage {drop:.3f} V, reserve {drop-.4:.3f} V",
    f"U21 nominal inhibit {0.7*91000*1e-7*1e3:.3f} ms, ceiling {0.7*11000*1e-8*1e6:.1f} us",
    "At 120 frames/s with assumed 4 us lost in exposure and full electrical pulse",
    "exposure_us  ideal_gain  overlap_gain  duty_pct  LED_path_avg_mW  center_dose_uJ_m2",
]
for t in (25, 38, 50):
    active = t - 4
    dose = 8 * .202 * (rev_e / .1) / distance**2 * active
    duty = t * 1e-6 * 120
    lines.append(f"{t:11} {rev_e/rev_d:11.3f} {rev_e/rev_d*active/t:13.3f} "
                 f"{100*duty:9.3f} {5*rev_e*4*duty*1000:16.3f} {dose:18.3f}")
lines.append("Nominal intensity linearized from SFH 4258B at 100 mA. No read-rate prediction.")
for tier, values in [("one", ("0.90","0.77","0.92","0.32","0.52")),
                     ("100", ("0.51130","0.42980","0.52290","0.16650","0.20430"))]:
    lines.append(f"Added active devices only, USD per reader at {tier}: {sum(map(Decimal, values)):.4f}")
if __name__ == "__main__":
    Path(__file__).with_name("ir-results.txt").write_text("\n".join(lines)+"\n", encoding="utf-8")
