<div align="center">

# 🌍 PyNcview Pro

### Quick-look viewer for NetCDF, GRIB and Zarr weather & climate data

Open a file → pick a variable → scrub through time → click points → export. No scripting needed.

[![Python](https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/GUI-PySide6%20%2F%20Qt-41CD52?logo=qt&logoColor=white)](https://doc.qt.io/qtforpython-6/)
[![xarray](https://img.shields.io/badge/data-xarray-0B6BB0)](https://xarray.dev/)
[![Matplotlib](https://img.shields.io/badge/plots-matplotlib-11557C)](https://matplotlib.org/)
![NetCDF](https://img.shields.io/badge/NetCDF-.nc%20.nc4%20.cdf-FF8C00)
![GRIB](https://img.shields.io/badge/GRIB-.grb%20.grib2-E53935)
![Zarr](https://img.shields.io/badge/Zarr-.zarr-8E24AA)

<img src="docs/images/fig1_window.png" alt="PyNcview Pro main window (schematic)" width="860">

<sub>Schematic illustration with made-up data. Replace the images in <code>docs/images/</code> with real screenshots of your own data.</sub>

**[🚀 Quick start](#-quick-start)** ·
**[🧭 Tour](#-guided-tour)** ·
**[📍 Compare points](#-step-7--compare-points-over-time)** ·
**[💾 Export](#-step-8--export)** ·
**[⌨️ Shortcuts](#️-keyboard-shortcuts)** ·
**[🛠 Troubleshooting](#-troubleshooting)**

</div>

---

## ✨ Features

| | Feature | What you get |
|---|---|---|
| 🗂 | **Many formats** | NetCDF, GRIB (via `cfgrib`) and Zarr; open several files and merge them |
| 🎚 | **Slice anything** | One slider per extra dimension (time, level, ensemble…) with real values shown |
| ▶️ | **Animate** | Play through time at 1–30 FPS, or step frame by frame |
| 🎨 | **Colour control** | Ten palettes, per-frame or fixed colour range, robust 2–98 % scaling |
| 🖱 | **Hover readout** | Longitude, latitude and value under the cursor |
| 📍 | **Multi-point time series** | Click the map to compare locations in one graph |
| 💾 | **Exports** | PNG / PDF / SVG, slice CSV, slice NetCDF and **point time series CSV** |
| 🗺 | **Boundaries** | Optional shapefile outlines over the map |
| 🛡 | **Safe shutdown** | Small files are loaded and closed immediately, so closing the window is clean |

---

## 🚀 Quick start

```bash
# 1. Download into your terminal usng
wget https://raw.githubusercontent.com/goikelem/Automation-Utility-Scripts/main/PyNcview.py
or 
curl -LO https://raw.githubusercontent.com/goikelem/Automation-Utility-Scripts/main/PyNcview.py
# 2. install
wget https://raw.githubusercontent.com/goikelem/Automation-Utility-Scripts/main/requirements_for_PyNcview.txt
pip install -r requirements_for_PyNcview.txt

# 3. run
python PyNcview.py path/to/GFS_20261029_00.nc
```

Run it without arguments to start empty, then use **Open** or drag and drop files onto the window.

> [!TIP]
> Use a virtual environment: `python -m venv .venv && source .venv/bin/activate` (Windows: `.venv\Scripts\activate`).

<details>
<summary><b>⚙️ Command-line options</b> (click to expand)</summary>

<br>

| Option | What it does |
|---|---|
| `--lazy` | Never preload data; keep files open and read on demand (very large files). |
| `--max-mb N` | Preload files up to **N** MB decoded size. Default: `2048`. |
| `--no-fast-exit` | Skip the hard exit after cleanup. Debugging only. |

```bash
python PyNcview.py --lazy huge_ensemble.nc
python PyNcview.py --max-mb 512 a.nc b.nc
```

</details>

<details>
<summary><b>📦 Optional extras</b> (click to expand)</summary>

<br>

| Package | Needed for |
|---|---|
| `cfgrib` | GRIB files (`.grb`, `.grib`, `.grb2`, `.grib2`) |
| `zarr` | Zarr stores (`.zarr` folders) |
| `dask` | Large lazily-read datasets |
| `geopandas` | Shapefile outlines |
| `h5netcdf` | Fallback NetCDF backend |

</details>

---

## 🧭 Guided tour

Pick your task, or read top to bottom.

| I want to… | Go to |
|---|---|
| Load a file | [Step 1](#-step-1--open-data) |
| Change the variable | [Step 2](#-step-2--choose-a-variable) |
| Read values off the map | [Step 3](#-step-3--read-the-map) |
| Choose level / ensemble / plane | [Step 4](#-step-4--slice-the-other-dimensions) |
| Animate over time | [Step 5](#-step-5--step-through-time) |
| Fix colours | [Step 6](#-step-6--control-the-colours) |
| Compare locations | [Step 7](#-step-7--compare-points-over-time) |
| Save results | [Step 8](#-step-8--export) |

```mermaid
flowchart LR
    A([📂 Open file]) --> B[🔎 Choose variable]
    B --> C[🎚 Slice dimensions]
    C --> D[▶️ Play / scrub time]
    D --> E[🖱 Click points]
    E --> F[📈 Time-series graph]
    F --> G[(💾 Export CSV / PNG / NetCDF)]
    D --> G
    style A fill:#E3F2FD,stroke:#1E88E5,color:#0D47A1
    style B fill:#E8F5E9,stroke:#43A047,color:#1B5E20
    style C fill:#FFF8E1,stroke:#FB8C00,color:#E65100
    style D fill:#F3E5F5,stroke:#8E24AA,color:#4A148C
    style E fill:#FFEBEE,stroke:#E53935,color:#B71C1C
    style F fill:#E0F7FA,stroke:#00ACC1,color:#006064
    style G fill:#FBE9E7,stroke:#F4511E,color:#BF360C
```

### 🪟 The window

| # | Area | Purpose |
|---|---|---|
| 1 | Toolbar buttons | Open, add, export, shapefile, clear points |
| 2 | Variable & palette | What you plot and how it is coloured |
| 3 | Colour options | Autoscale and robust scaling |
| 4 | Plot | The map for the current slice |
| 5 | Dimensions & frame | Sliders, play, X/Y dimension |
| 6 | Tabs | **Plot** and **Dataset information** |
| 7 | Status bar | Slice statistics and cursor readout |

*(Numbers match the red markers in the figure at the top.)*

---

### 📂 Step 1 · Open data

<details open>
<summary><b>Four ways to load files</b></summary>

<br>

1. **Command line:** `python PyNcview.py file.nc`
2. **Open** button: pick one or more files.
3. **Add file** button: merge another file into the current session.
4. **Drag and drop** files onto the window.

The status bar tells you how many files and variables loaded, and whether data are held *in memory* or read *on demand*.

</details>

### 🔎 Step 2 · Choose a variable

Use the **Variable** box on the toolbar. Open the **Dataset information** tab for global attributes, dimensions, units and every variable's metadata.

### 🖱 Step 3 · Read the map

<p align="center"><img src="docs/images/fig2_map.png" alt="Reading the map" width="720"></p>

1. Title with variable and time
2. Colour bar with units
3. Cursor position
4. Min / max / mean of the slice
5. Longitude, latitude and value under the cursor

> [!NOTE]
> The hover readout works on regular latitude/longitude grids.

### 🎚 Step 4 · Slice the other dimensions

<table>
<tr>
<td width="300"><img src="docs/images/fig3_panel.png" alt="Dimensions and frame panel"></td>
<td>

1. **Sliders:** one per extra dimension, labelled with the real value, e.g. `lev: 3 / 12 (850)`.
2. **Frame:** the time axis (or first remaining dimension).
3. **Play / FPS:** animation controls.
4. **X / Y dimension:** choose which two dimensions form the map. They must differ.

</td>
</tr>
</table>

### ▶️ Step 5 · Step through time

- Press **▶ Play**, set **FPS** (1–30).
- <kbd>Ctrl</kbd>+<kbd>←</kbd> / <kbd>Ctrl</kbd>+<kbd>→</kbd> step one frame.
- <kbd>Ctrl</kbd>+<kbd>P</kbd> plays or pauses.

### 🎨 Step 6 · Control the colours

| Setting | Effect |
|---|---|
| **Palette** | `viridis`, `RdBu_r`, `BrBG`, `coolwarm`, `Spectral_r`, `rainbow`, `terrain`, `plasma`, `inferno`, `gray` |
| **Autoscale frame** ✅ | Colour range recalculated for every frame |
| **Autoscale frame** ⬜ | One fixed range for the whole variable, ideal for animations |
| **Robust 2–98 %** | Ignores the extreme 2 % at each end so outliers don't wash out the map |

### 📍 Step 7 · Compare points over time

<p align="center"><img src="docs/images/fig4_points.png" alt="Selected points and time-series window" width="900"></p>

1. **Click the map.** A coloured dot marks the point and the time-series window opens.
2. **Click more points.** Each gets its own colour and line.
3. Other sliders (such as level) stay where you left them.
4. Close the graph any time; points are kept and the next click reopens it.
5. **Clear points** removes everything.

> [!IMPORTANT]
> If the zoom or pan tool is active in the plot toolbar, clicks do not select points. Switch the tool off first. Only the left mouse button selects.

### 💾 Step 8 · Export

| Button | Saves |
|---|---|
| **Export PNG** | The current plot as PNG, PDF or SVG (by file extension; PNG at 300 dpi) |
| **Export CSV** | The current 2-D slice, one row per grid cell with coordinates |
| **Export NetCDF** | The current slice as a new `.nc` file |
| **Export points CSV** | Time series of every selected point (in the graph window) |

<p align="center"><img src="docs/images/fig5_export.png" alt="Exporting points to CSV" width="760"></p>

<details>
<summary><b>📄 Points CSV format</b> (click to expand)</summary>

<br>

- Column 1 is the time axis (e.g. `2026-10-29T00:00:00`), named after the time dimension.
- One column per point, named like `t2m[lat=13.5,lon=39.5]`.
- One row per time step; missing values are left blank.

```csv
time,t2m[lat=13.5,lon=39.5],t2m[lat=9.0,lon=38.8]
2026-10-29T00:00:00,287.4644775390625,291.0301513671875
2026-10-29T06:00:00,287.6144714355469,291.1801452636719
```

*(Example values are made up.)*

</details>

### 🗺 Optional · Draw boundaries

Click **Shapefile** and choose a `.shp` file to overlay its outlines. Requires `geopandas`.

---

## ⌨️ Keyboard shortcuts

| Keys | Action |
|---|---|
| <kbd>Ctrl</kbd> + <kbd>→</kbd> | Next frame |
| <kbd>Ctrl</kbd> + <kbd>←</kbd> | Previous frame |
| <kbd>Ctrl</kbd> + <kbd>P</kbd> | Play / pause |
| <kbd>Ctrl</kbd> + <kbd>C</kbd> *(in the terminal)* | Quit cleanly |

---

## 🛠 Troubleshooting

<details>
<summary><b>💥 The program crashed (segfault) when I closed it</b></summary>

<br>

Older versions kept the NetCDF/HDF5 file open until Python shut down, which could crash on exit. Current versions load files that fit in memory and close them straight away, and tear down the window in a fixed order. If it still happens, try `--lazy` and then without it, and open an issue saying which one crashed.

</details>

<details>
<summary><b>🐘 A very large file is slow or runs out of memory</b></summary>

<br>

Start with `--lazy`, or lower the preload limit, e.g. `--max-mb 512`.

</details>

<details>
<summary><b>🚫 "Cannot open dataset"</b></summary>

<br>

The message lists each file backend that was tried. Install `netCDF4` or `h5netcdf` for NetCDF, `cfgrib` for GRIB, `zarr` for Zarr.

</details>

<details>
<summary><b>🖱 Clicking the map selects nothing</b></summary>

<br>

Turn off the zoom/pan tool in the plot toolbar, and use the left mouse button.

</details>

<details>
<summary><b>⚠️ "Plot error" in the status bar</b></summary>

<br>

The selection is probably not 2-D. Check the X/Y dimensions and the sliders in the left panel.

</details>

<details>
<summary><b>🌈 Colours jump between frames</b></summary>

<br>

Untick **Autoscale frame** to use one fixed colour range for the whole variable.

</details>

---

## 🤝 Contributing

Issues and pull requests are welcome. When reporting a bug, please include your Python, PySide6 and xarray versions, the file format, and the steps that triggered it.

## 📜 License

Add your license here.

<div align="center"><sub>Made for quick looks at big weather data 🌦</sub></div>
