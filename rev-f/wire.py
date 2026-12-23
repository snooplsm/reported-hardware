"""R20 Rev F cable and hold-up arithmetic. Offline only, values are design inputs."""
from pathlib import Path
from math import isclose

def report():
    lines = [
        "R20 Rev F  |  design arithmetic only  |  no measurements",
        "18 AWG Cu, 25 mOhm/m max each at 20 C, conductor 85 C, 50 mOhm contacts loop.",
        "One-way length includes 0.2 m pigtail. Min source after fuse 10.5 V.",
        "length_m  load_A  loop_ohm  drop_V  at_device_V  loop_loss_W",
    ]
    hot = 0.025 * (1 + 0.00393 * (85 - 20))
    for length in (0.2, 2, 4):
        resistance = 2 * length * hot + .050
        for current in (1.5, 2.0):
            drop = resistance * current
            lines.append(f"{length:8.1f} {current:7.2f} {resistance:9.5f} "
                         f"{drop:7.3f} {10.5-drop:12.3f} {drop*current:12.3f}")
            assert 10.5 - drop > 9.5
    lines += ["", "Capacitance is effective at the stated voltages and temperature.",
              "Assume 80% conversion, isolated reservoir 9 to 7 V, no ESR or warning delay.",
              "load_W  hold_ms_at_470uF  C_mF_10ms  C_mF_100ms  C_mF_2000ms"]
    joules_per_farad = .5 * .80 * (9**2 - 7**2)
    for watts in (3, 5, 10, 15):
        duration_ms = 470e-6 * joules_per_farad * 1000 / watts
        required = [watts * ms / joules_per_farad for ms in (10, 100, 2000)]
        assert isclose(duration_ms * watts / joules_per_farad, .470)
        lines.append(f"{watts:6d} {duration_ms:17.3f} " + " ".join(f"{c:10.3f}" for c in required))
    return "\n".join(lines) + "\n"

if __name__ == "__main__":
    Path(__file__).with_name("wire-checks.txt").write_text(report(), encoding="utf-8")
