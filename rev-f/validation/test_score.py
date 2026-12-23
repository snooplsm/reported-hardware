import csv
import io
from pathlib import Path
import unittest

from score import Counts, EXACT_MIN, HEADER, score


def sample(i, **changes):
    row = dict(pass_id=f"P{i}", gate_id=f"G{i}", config_id="LAB-A", geometry_id="AXIAL",
               stratum="day_dry", relative_mph="70", truth="TEST-01", candidate="test 01",
               candidate_ft="15", frame_id=f"F{i}", frame_ft="19.0", plate_px="180", blur_px="1.5")
    row.update(changes)
    return row


def evaluate(rows, *, far_only=False):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=HEADER)
    writer.writeheader()
    writer.writerows(rows)
    stream.seek(0)
    return score(stream, "LAB-A", "AXIAL", far_only=far_only)


class LabScoringTests(unittest.TestCase):
    def test_all_thresholds_inclusive(self):
        rows = []
        for name, minimum in EXACT_MIN.items():
            for i in range(100):
                row = sample(len(rows), stratum=name, relative_mph="68" if i < 50 else "72")
                if i == minimum:
                    row.update(candidate="TESTO1", candidate_ft="20")
                elif i > minimum:
                    row.update(candidate="", candidate_ft="")
                if i >= 90:
                    row.update(frame_id="", frame_ft="", plate_px="", blur_px="")
                rows.append(row)
        for name, counts in evaluate(rows).items():
            self.assertEqual(counts, Counts(100, EXACT_MIN[name], 1, 99 - EXACT_MIN[name], 90))
            self.assertTrue(counts.meets(name))

    def test_no_rounding_or_compensation(self):
        self.assertFalse(Counts(99, 99, 0, 0, 99).meets("day_dry"))
        self.assertFalse(Counts(100, 94, 0, 6, 100).meets("day_dry"))
        self.assertFalse(Counts(100, 89, 0, 11, 100).meets("ir_wet"))
        self.assertFalse(Counts(199, 197, 2, 0, 199).meets("ir_dry"))
        self.assertFalse(Counts(101, 101, 0, 0, 90).meets("day_wet"))
        self.assertFalse(evaluate([])["day_wet"].meets("day_wet"))

    def test_quality_independent_of_ocr_and_missing_values(self):
        rows = [sample(1, frame_ft="20", candidate="", candidate_ft=""),
                sample(2, frame_ft="20.001"), sample(3, frame_ft="18.999"),
                sample(4, plate_px="179.999"), sample(5, blur_px="1.5001"),
                sample(6, plate_px=""), sample(7, frame_ft=""), sample(8, blur_px="")]
        self.assertEqual(evaluate(rows)["day_dry"], Counts(8, 7, 0, 1, 1))

    def test_far_only_limits_and_abstentions(self):
        rows = [sample(1, candidate_ft="19"), sample(2, candidate_ft="20", frame_ft="19.2"),
                sample(3, candidate="", candidate_ft=""), sample(4, candidate_ft="19.2", candidate="WRONG")]
        self.assertEqual(evaluate(rows, far_only=True)["day_dry"], Counts(4, 2, 1, 1, 4))
        for distance in ("15", "18.999", "20.001"):
            with self.subTest(distance=distance), self.assertRaises(ValueError):
                evaluate([sample(1, candidate_ft=distance)], far_only=True)
        self.assertEqual(evaluate([sample(1, candidate_ft="18.999")])["day_dry"].exact, 1)

    def test_far_only_example(self):
        with Path(__file__).with_name("example_far.csv").open(encoding="utf-8", newline="") as stream:
            totals = score(stream, "LAB-A", "AXIAL", far_only=True)
        self.assertEqual(totals["day_dry"], Counts(1, 1, 0, 0, 1))
        self.assertEqual(totals["day_wet"], Counts(1, 0, 0, 1, 1))

    def test_invalid_rows_rejected(self):
        for field, value in [("config_id", "other"), ("geometry_id", "mixed"),
                             ("stratum", "unknown"), ("pass_id", ""), ("gate_id", ""),
                             ("candidate_ft", "14.999"), ("candidate_ft", "20.001"),
                             ("relative_mph", "67.99"), ("relative_mph", "72.01"),
                             ("truth", "--"), ("candidate", "TEST01/TEST02"),
                             ("candidate", ""), ("frame_id", ""), ("blur_px", "-1"),
                             ("frame_ft", "NaN"), ("plate_px", "Infinity")]:
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                evaluate([sample(1), sample(2, **{field: value})])

    def test_duplicates_rejected_across_strata(self):
        for field in ("pass_id", "gate_id", "frame_id"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                evaluate([sample(1), sample(2, stratum="ir_wet", **{field: sample(1)[field]})])

    def test_csv_shape(self):
        for invalid in ("", "bad_header", ",".join(HEADER) + "\n1,2,3"):
            with self.assertRaises(ValueError):
                score(io.StringIO(invalid), "LAB-A", "AXIAL")

    def test_synthetic_example(self):
        with Path(__file__).with_name("example.csv").open(encoding="utf-8", newline="") as stream:
            totals = score(stream, "LAB-A", "AXIAL")
        self.assertEqual(totals["day_dry"], Counts(1, 1, 0, 0, 1))
        self.assertEqual(totals["day_wet"], Counts(1, 0, 1, 0, 1))
        self.assertEqual(totals["ir_dry"], Counts(1, 0, 0, 1, 0))
        self.assertEqual(totals["ir_wet"], Counts(1, 0, 0, 1, 0))


if __name__ == "__main__":
    unittest.main()
