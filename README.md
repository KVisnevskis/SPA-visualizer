# SPA Visualizer

This repository contains a lightweight desktop app for visualizing the motion of a soft pneumatic actuator's base and tip in 3D space from processed HDF5 run data.

It was created as a supplement to PhD thesis work on data-driven estimators for soft pneumatic actuator bending angle estimation. The visualizer is intended to help inspect and communicate actuator motion, but it is not the primary evidence base for the thesis. The main research evidence comes from the processed dataset and the thesis itself.

## What This App Does

The app loads a processed `.h5` file, reads tabular runs stored under `/runs/*`, and lets you:

- inspect actuator base and tip position in 3D
- view base and tip orientation from quaternions
- scrub through time with a frame slider
- play back a run using recorded timestamps
- switch between runs inside the same file
- display the bending angle `phi` when it is present in the dataset

A small sample file is already included in this repository at `data/sample_data.h5`, so you can try the visualizer before downloading the full dataset.

## Get The Full Dataset

The full processed dataset is hosted on Zenodo:

`https://doi.org/10.5281/zenodo.19666505`

To use it with this app:

1. Open the DOI link above.
2. Download the processed dataset files you want to inspect.
3. Extract them locally if they are provided as an archive.
4. Launch this app and open one of the downloaded `.h5` files.

If you only want a quick first test, use the bundled sample file instead of the full dataset.

## Citation

If you use this visualiser or the associated dataset in your work, please cite the thesis:

> Visnevskis, K. (2026). *Data-Driven Bending Angle Estimation for Soft Pneumatic Actuators:
> Dataset, Methods, and Comparative Evaluation*. PhD thesis, University of Aberdeen.

Dataset:

> Visnevskis, K. (2025). SPA sensor dataset [Data set]. Zenodo.
> https://doi.org/10.5281/zenodo.19666505

## Requirements

- Python 3.9 or later
- A desktop environment with OpenGL support (the app will not run on headless servers)

## Installation

Create a virtual environment, activate it, and install the dependencies from `requirements.txt`.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### macOS / Linux

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Quick Start

Run the app with the bundled sample file:

```powershell
python app.py data/sample_data.h5
```

You can also start the app without a file path and choose an `.h5` file from the file picker:

```powershell
python app.py
```

Once the window opens:

- use the top slider to scrub through time
- use `Play` to animate the selected run
- use `Select Run` to switch between runs in the file
- use the right-hand controls to choose which pose source to show for each visualized body

## Expected Data Format

This visualizer expects an HDF5 file containing one or more pandas DataFrames stored under keys like:

```text
/runs/run_name
```

The included sample file follows this structure. The app makes use of columns such as:

- `Time`
- `BP_X`, `BP_Y`, `BP_Z` for base position
- `TP_X`, `TP_Y`, `TP_Z` for tip position
- `BR_X`, `BR_Y`, `BR_Z`, `BR_W` for base quaternion
- `TR_X`, `TR_Y`, `TR_Z`, `TR_W` for tip quaternion
- `phi` for bending angle display

If optional fields are missing, the visualizer will still open the run, but some overlays or pose options may not be available.

## Why This Repo Exists

This repository is meant to make the actuator motion easier to inspect visually during analysis, demonstration, and discussion. It is best understood as a companion tool for the broader thesis workflow rather than a standalone research artifact.
