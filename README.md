# Reported Hardware

**[Copper layer viewer](https://snooplsm.github.io/reported-hardware/routing/)** · **[Heat calculator](https://snooplsm.github.io/reported-hardware/thermal/)** · **[PCB diagrams](https://snooplsm.github.io/reported-hardware/pcb/)** · **[Open the 3D cube viewer](https://snooplsm.github.io/reported-hardware/)** · **[Explore the cylinders](https://snooplsm.github.io/reported-hardware/?model=cylinders)** · [Compare cylinder lengths](https://snooplsm.github.io/reported-hardware/?model=cylinders#compare)

The **R20** is a proposed exterior license plate camera with onboard processing, storage, GPS, Wi-Fi and LTE. One cable carries switched 12 V and return. These design studies explore how to fit the optics, infrared emitters, internal antennas and power circuitry into a grille-mounted enclosure.

**Engineering status** · The models support packaging reviews and budgetary quotes. Draft copper covers assigned pads. The sensor footprint, several power and control functions and high-speed validation remain open. Do not fabricate these studies. No working prototype, read-rate benchmark, weather rating or production cost has been established.

<p align="center">
  <img src="cube-study/device.png" width="46%" alt="Closed R20 cube with front window and IR ring">
  <img src="cube-study/inside.png" width="46%" alt="Cube with shell hidden, showing the carrier, antennas and rear cable">
</p>

## Choose an enclosure

| Layout | Front dimensions | Depth through strain relief | Design files |
|---|---|---|---|
| **60 mm cube** · suggested first prototype | 2.36 × 2.36 in | 2.76 in | [Study](cube-study/README.md) · [STEP](cube-study/cad/R20-60-assembly.step) |
| 58 mm cube | 2.28 × 2.28 in | 2.68 in | [Clearance report](cube-study/fit-58.txt) · [STEP](cube-study/cad/R20-58-assembly.step) |
| Stacked cylinder | 1.48 in diameter | 4.96 in | [Study](rev-f-stack/README.md) · [STEP](rev-f-stack/cad/R20-F-stack-study.step) |
| Rev F cylinder | 1.48 in diameter | 5.55 in | [Supplier brief](rev-f/README.md) · [STEP](rev-f/cad/R20-F-assembly.step) |

The 60 mm cube frees 2.20 inches of depth compared with the stacked cylinder. The cylinder suits a narrower grille opening. Allow extra space for the bracket, flexible lead, bend and connector.

### Explore the 3D models

Use the [interactive viewer](https://snooplsm.github.io/reported-hardware/) in a browser on a phone or computer. Select **Open case** to see the electronics, or **Cylinders** to compare layouts.

For offline use, download the [cube viewer](https://github.com/snooplsm/reported-hardware/releases/download/v0.1.0/R20-cube.html) or the [cylinder viewer](https://github.com/snooplsm/reported-hardware/releases/download/v0.1.0/R20-cylinders.html). Open the downloaded HTML in a WebGL browser. Both viewers work offline. Drag to rotate, use the slider to separate parts, or hide the shell to inspect the boards. The [release](https://github.com/snooplsm/reported-hardware/releases/tag/v0.1.0) includes complete packages for each study.

## Board drawings

[Inspect both faces of the three boards](https://snooplsm.github.io/reported-hardware/pcb/) or [open the cube overview](pcb/R20-boards.png). The main board and camera disc show the component areas from the mechanical models. The [routing study](routing/README.md) adds five KiCad boards and [all six boards](https://snooplsm.github.io/reported-hardware/routing/) including the shared IR ring. These placements have changed since the mechanical drawings and still need a fit review. Regenerate the diagrams with `python pcb/draw.py` after rebuilding the viewers.

## Engineering and sourcing

- [Rev F component list](rev-f/bom.csv), [manufacturing assumptions](rev-f/manufacturing.md) and [supplier quote form](rev-f/supplier-pricing.csv). The cube and stacked layout need separate quotes.
- [Power and restart behavior](rev-f/power.md), [radio layout](rev-f/radio.md) and [processor selection](rev-f/compute.md). In-flight events may be lost at key-off.
- [IR circuit](rev-f/ir.md), [KiCad ring board](rev-f/R20-F-ring.kicad_pcb) and [layout checks](rev-f/ring-recheck.txt). Keep the IR commissioning link open pending optical and thermal safety assessment. The [KiCad ring report](routing/boards/ring/drc.json) includes library warnings.
- [Controlled-target validation protocol](rev-f/validation/README.md). Examples use synthetic measurements. They demonstrate the scorer only.

## Reproduce the checks

Run the nine scoring tests with standard Python 3.10 or later from the repository root.

```sh
python -B -m unittest discover -s rev-f/validation
```

To regenerate the designs, use a fresh checkout and a Python 3.14 virtual environment. The [dependency list](requirements.txt) records the versions used to build the models. The scripts overwrite generated files, including the blank supplier quote form. Save completed supplier responses separately.

```sh
python -m pip install -r requirements.txt
python rev-f/design/cost.py
python rev-f/design/estimate.py
python rev-f/ir-check.py
python rev-f/wire.py
python rev-f/design/ring.py
python rev-f/design/recheck.py
python rev-f/design/mount.py
python rev-f/design/views.py
python rev-f-stack/design/view.py
python cube-study/design/view.py
```

Keep all three folders side by side. The two later viewers reuse Rev F assets. STEP timestamps can change on regeneration. Review the fit reports and physical clearances before considering fabrication.
