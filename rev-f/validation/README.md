# Controlled-rig acceptance scoring

Use two files for each predeclared configuration and geometry. Lock the hardware, optics, firmware, exposure policy, model, frame selection and scoring rules before collecting results. Use randomized synthetic targets on a controlled rig. Keep ground truth from the reader and the person nominating frames until results are locked.

From this directory, run the following with Python 3.10 or later. No packages or network are required.

```sh
python -B -m unittest -v
python -B score.py example.csv --config LAB-A --geometry AXIAL
python -B score.py example_far.csv --config LAB-A --geometry AXIAL --far-only
```

Each four-row synthetic example intentionally fails the pass-count requirement. Copy the header into a fresh UTF-8 CSV for each evaluation. Exit status 0 means all strata passed, 1 means a threshold failed and 2 means invalid input. Resolve invalid data against the original records before scoring.

## Evaluate two distance windows

1. Score the ordinary run with OCR candidates from 15–20 ft.
2. Score the separate 20 ft acceptance run with `--far-only`. Allow only frames captured at 19–20 ft for detection, OCR and any multi-frame voting. A nearer read cannot rescue a missed far read. Leave both candidate fields empty for an abstention.

Both evaluations must pass separately. They may reuse the same physical passes and trigger IDs if the far results are computed independently from the restricted frames. Keep every trigger in both files when reusing passes, reconcile the IDs and truth across files and never pool counts. The scorer checks each file separately. It cannot establish which frames contributed to a candidate.

Both evaluations score image quality within 19–20 ft inclusive. At 70 mph and 120 frames per second the target travels about 0.86 ft between exposures. The one-foot window accommodates that spacing. This tests the far interval without claiming that every exposure occurs at exactly 20 ft.

## Collect one row per pass

Use the independent rig trigger log as the master list, including passes with no image or read. Reconcile every gate identifier and the total count before scoring. An ID represents one independent traverse. Multiple frames from a traverse count once.

| Fields | Required record |
| --- | --- |
| `pass_id`, `gate_id` | Unique pass and independent trigger identifiers, unique across the entire run |
| `config_id`, `geometry_id` | Declared IDs matching the two command arguments. Use simple case-sensitive ASCII identifiers with letters, digits, dots, underscores or hyphens. |
| `stratum`, `relative_mph` | One of the four conditions below and measured relative speed of 68–72 mph inclusive. Use independent range and speed measurements. |
| `truth`, `candidate`, `candidate_ft` | Full target text, one locked reader result and its axial range within 15–20 ft normally or 19–20 ft with `--far-only`, inclusive. If there is no eligible result, leave both candidate fields empty. |
| `frame_id`, `frame_ft` | Unique reference to the nominated original image and axial range at exposure. Select one best frame from the 19–20 ft slice under the locked rule. If none exists, leave all four image fields empty. The OCR result can come from a different eligible frame. |
| `plate_px`, `blur_px` | Measured plate width and blur on that same full-resolution frame in native pixels. Use a predeclared calibrated edge measurement with an agreed edge orientation and blur definition. No upsampling. Leave missing measurements empty. |

Enter measurements as nonnegative decimal numbers without units. Invalid speeds or candidate ranges invalidate the submitted run. Document rig faults and retests in the independent log. Never silently remove a missed pass.

## Decide acceptance

Each stratum needs at least 100 independent passes. All percentages use **every pass in that stratum**, including abstentions and missing frames. Counts determine acceptance before display rounding.

| Stratum | Exact reads | Wrong reads | Image-quality passes |
| --- | ---: | ---: | ---: |
| `day_dry` | ≥95% | ≤1% | ≥90% |
| `day_wet` | ≥90% | ≤1% | ≥90% |
| `ir_dry` | ≥90% | ≤1% | ≥90% |
| `ir_wet` | ≥90% | ≤1% | ≥90% |

Normalize by uppercasing ASCII letters and removing spaces and hyphens. Compare the entire 1–16 character alphanumeric string, keeping O and 0 distinct. A nonempty mismatch is wrong. A blank result misses the exact-read target without adding a wrong read.

Image quality is scored independently of OCR. Matching evidence needs a frame ID, a range within 19–20 ft, width ≥180 pixels and blur ≤1.5 pixels. Missing frames, incomplete measurements and out-of-slice images fail that pass's image criterion.

This utility scores supplied measurements. It cannot verify independence, omitted triggers, image authenticity, physical alignment, target diversity, illumination, wetting, calibration or ground truth. Audit retained evidence and the rig logs separately. A passing sample does not establish a population confidence bound or performance in other geometries.
