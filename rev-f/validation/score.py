"""Offline scorer for one predeclared configuration and geometry on a controlled rig."""

import argparse
import csv
import re
import sys
from dataclasses import dataclass
from decimal import Decimal


HEADER = ("pass_id,gate_id,config_id,geometry_id,stratum,relative_mph,truth,"
          "candidate,candidate_ft,frame_id,frame_ft,plate_px,blur_px").split(",")
EXACT_MIN = {"day_dry": 95, "day_wet": 90, "ir_dry": 90, "ir_wet": 90}


@dataclass
class Counts:
    passes: int = 0
    exact: int = 0
    wrong: int = 0
    no_read: int = 0
    quality: int = 0

    def meets(self, stratum):
        # Compare counts directly so display rounding never changes a verdict.
        return (self.passes >= 100
                and 100 * self.exact >= EXACT_MIN[stratum] * self.passes
                and 100 * self.wrong <= self.passes
                and 100 * self.quality >= 90 * self.passes)


def normalize(text):
    if not re.fullmatch(r"[A-Za-z0-9 -]+", text):
        raise ValueError("invalid plate syntax")
    normalized = text.upper().replace(" ", "").replace("-", "")
    if not 1 <= len(normalized) <= 16:
        raise ValueError("invalid normalized plate length")
    return normalized


def number(row, field):
    text = row[field]
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", text):
        raise ValueError(f"invalid {field}")
    return Decimal(text)


def inspect_pass(row, far_only):
    if not 68 <= number(row, "relative_mph") <= 72:
        raise ValueError("speed outside 68-72 mph")
    truth = normalize(row["truth"])
    if row["candidate"]:
        lower = 19 if far_only else 15
        if not lower <= number(row, "candidate_ft") <= 20:
            raise ValueError(f"candidate outside {lower}-20 ft scoring zone")
        outcome = "exact" if normalize(row["candidate"]) == truth else "wrong"
    else:
        if row["candidate_ft"]:
            raise ValueError("candidate range without a candidate")
        outcome = "no_read"

    fields = ("frame_ft", "plate_px", "blur_px")
    distance, width, blur = (number(row, key) if row[key] else None for key in fields)
    if not row["frame_id"] and any(row[key] for key in fields):
        raise ValueError("frame measurements require a frame_id")
    quality = (distance is not None and 19 <= distance <= 20
               and width is not None and width >= 180
               and blur is not None and blur <= Decimal("1.5"))
    return outcome, quality


def score(stream, config, geometry, *, far_only=False):
    reader = csv.reader(stream, strict=True)
    if next(reader, None) != HEADER:
        raise ValueError("missing or incorrect CSV header")
    totals = {name: Counts() for name in EXACT_MIN}
    seen = {key: set() for key in ("pass_id", "gate_id", "frame_id")}
    for values in reader:
        try:
            if len(values) != len(HEADER):
                raise ValueError("incorrect column count")
            row = dict(zip(HEADER, values))
            for key in ("pass_id", "gate_id", "config_id", "geometry_id", "frame_id"):
                value = row[key]
                if key == "frame_id" and not value:
                    continue
                if not re.fullmatch(r"[A-Za-z0-9_.-]{1,96}", value):
                    raise ValueError(f"invalid {key}")
                if key in seen:
                    if value in seen[key]:
                        raise ValueError(f"duplicate {key}")
                    seen[key].add(value)
            if (row["config_id"], row["geometry_id"]) != (config, geometry):
                raise ValueError("unexpected configuration or geometry")
            if row["stratum"] not in totals:
                raise ValueError("unknown stratum")
            outcome, quality = inspect_pass(row, far_only)
        except ValueError as error:
            raise ValueError(f"line {reader.line_num} - {error}") from None
        counts = totals[row["stratum"]]
        counts.passes += 1
        counts.quality += int(quality)
        if outcome == "exact":
            counts.exact += 1
        elif outcome == "wrong":
            counts.wrong += 1
        else:
            counts.no_read += 1
    return totals


def metric(n, passes):
    return f"{n} ({100 * n / passes:.2f}%)" if passes else "0 (n/a)"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path")
    parser.add_argument("--config", required=True)
    parser.add_argument("--geometry", required=True)
    parser.add_argument("--far-only", action="store_true",
                        help="Require independently scored OCR results within 19-20 ft")
    args = parser.parse_args()
    try:
        with open(args.csv_path, encoding="utf-8-sig", newline="") as stream:
            totals = score(stream, args.config, args.geometry, far_only=args.far_only)
    except (ValueError, csv.Error, OSError) as error:
        parser.error(str(error))
    print(f"OCR {19 if args.far_only else 15}-20 ft    Image quality 19-20 ft")
    print(f"{'stratum':<10}{'passes':>7}{'exact':>16}{'wrong':>16}{'no_read':>10}{'quality':>16}{'verdict':>9}")
    for name, counts in totals.items():
        n = counts.passes
        verdict = "PASS" if counts.meets(name) else "FAIL"
        print(f"{name:<10}{n:>7}{metric(counts.exact, n):>16}{metric(counts.wrong, n):>16}"
              f"{counts.no_read:>10}{metric(counts.quality, n):>16}{verdict:>9}")
    passed = all(counts.meets(name) for name, counts in totals.items())
    print("Run passed" if passed else "Run failed")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
