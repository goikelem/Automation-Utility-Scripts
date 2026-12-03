 
# 🌍 PyNcview
### Interactive NetCDF & GRIB Visualization for Weather, Climate and Earth Science

<p align="center">
  <strong>Explore. Visualize. Analyze. Understand.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Linux-Supported-FCC624?style=for-the-badge&logo=linux&logoColor=black" alt="Linux">
  <img src="https://img.shields.io/badge/WSL-Ready-4D4D4D?style=for-the-badge&logo=linux&logoColor=white" alt="WSL">
  <img src="https://img.shields.io/badge/NetCDF-Supported-007EC6?style=for-the-badge" alt="NetCDF">
  <img src="https://img.shields.io/badge/GRIB2-Supported-2E8B57?style=for-the-badge" alt="GRIB2">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Visualization-Interactive-8A2BE2?style=flat-square">
  <img src="https://img.shields.io/badge/Architecture-Modular-orange?style=flat-square">
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square">
</p>

**PyNcview** is a Python-based scientific visualization application designed for exploring, inspecting and visualizing multidimensional climate, weather, meteorological and geospatial datasets.

It provides an interactive graphical environment for working with scientific data formats such as NetCDF and GRIB, with support for modern scientific Python libraries.

Whether you are examining GFS forecasts, WRF simulations, ERA5 reanalysis, satellite observations or climate datasets, PyNcview aims to make scientific data exploration intuitive and efficient.

---

## 📑 Table of Contents

- [✨ Features](#-features)
- [🖥️ Application Overview](#️-application-overview)
- [📦 Supported Data Formats](#-supported-data-formats)
- [⚙️ Requirements](#️-requirements)
- [🚀 Installation](#-installation)
  - [Ubuntu / Debian / Linux Mint](#-ubuntu--debian--linux-mint)
  - [Fedora](#-fedora)
  - [Arch Linux](#-arch-linux)
  - [openSUSE](#-opensuse)
  - [Windows Subsystem for Linux](#-windows-subsystem-for-linux-wsl)
  - [Install Directly from GitHub](#-install-directly-from-github)
- [▶️ Getting Started](#️-getting-started)
- [📊 Scientific Visualization](#-scientific-visualization)
- [🧰 Python Dependencies](#-python-dependencies)
- [🔧 Troubleshooting](#-troubleshooting)
- [📁 Project Structure](#-project-structure)
- [🤝 Contributing](#-contributing)
- [📜 License](#-license)
- [📬 Contact](#-contact)

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 🌐 Scientific Data Access
- NetCDF4 file support
- HDF5-based NetCDF support
- GRIB and GRIB2 access through ecCodes
- Zarr dataset support
- Multidimensional scientific data

</td>
<td width="50%">

### 📈 Interactive Visualization
- Interactive scientific plots
- Spatial data exploration
- Multiple-point time-series analysis
- Multiple time-series curves
- Matplotlib-based visualization

</td>
</tr>
<tr>
<td width="50%">

### 🌦️ Weather & Climate Applications
- GFS forecast data
- WRF model outputs
- ERA5 reanalysis
- Rainfall and temperature
- Climate and hydrological analysis

</td>
<td width="50%">

### ⚡ Performance & Compatibility
- NumPy and SciPy
- Xarray integration
- Dask parallel processing
- Bottleneck acceleration
- Linux and WSL environments

</td>
</tr>
</table>

### 🔥 Key capabilities

| Feature | Description |
|---|---|
| 📂 Data loading | Explore scientific datasets |
| 🔍 Variable inspection | Examine variables and dimensions |
| 🗺️ Spatial exploration | Interact with spatial plots |
| 📍 Point selection | Select multiple locations for time-series exploration |
| 📈 Time-series analysis | Compare selected locations |
| 🎨 Plot visualization | Scientific plotting and customization |
| ⏱️ Temporal exploration | Examine time-dependent datasets |
| 💾 Scientific formats | Work with supported scientific data backends |

---

## 🖥️ Application Overview

PyNcview is intended to provide an accessible graphical environment for scientific dataset exploration.

### Application screenshots

Add actual application screenshots here as the interface develops.

<p align="center">
  <img src="docs/images/pyncview-main.png" width="90%" alt="PyNcview main interface">
</p>

<p align="center">
  <em>PyNcview – Main application interface</em>
</p>

Additional screenshots:

| Interface | Preview |
|---|---|
| Main window | `docs/images/pyncview-main.png` |
| Spatial visualization | `docs/images/spatial-view.png` |
| Multiple-point time series | `docs/images/timeseries.png` |

---

## 📦 Supported Data Formats

PyNcview uses scientific Python libraries to access different data formats.

| Format | Backend | Typical applications |
|---|---|---|
| NetCDF3 | netCDF4 | Climate and weather datasets |
| NetCDF4 | netCDF4 / h5netcdf | WRF, ERA5, CHIRPS |
| HDF5 | h5netcdf | Scientific multidimensional data |
| GRIB1 / GRIB2 | cfgrib / ecCodes | GFS, ECMWF, forecast data |
| Zarr | zarr / xarray | Large-scale climate datasets |

**Note:** Actual format compatibility depends on the installed backend and the reader implemented in the application.

---

## ⚙️ Requirements

| Component | Requirement |
|---|---|
| Operating system | Linux, Ubuntu, Debian, Fedora, Arch, openSUSE, WSL |
| Python | 3.10 or newer |
| GUI framework | PySide6 |
| Scientific computing | NumPy, SciPy |
| Data processing | Xarray, Dask |
| NetCDF | netCDF4, h5netcdf |
| GRIB | cfgrib, ecCodes |
| Data storage | Zarr |
| Visualization | Matplotlib |

---

# 🚀 Installation

PyNcview is designed for installation through `pipx`, which provides an isolated Python environment without interfering with your system Python packages.

## 🐧 Ubuntu / Debian / Linux Mint

### Step 1: Install system dependencies

```bash
sudo apt update

sudo apt install -y \
    python3 \
    python3-pip \
    python3-venv \
    libeccodes0
```

### Step 2: Install pipx

```bash
python3 -m pip install --user pipx

python3 -m pipx ensurepath
```

Restart your terminal if necessary.

### Step 3: Install PyNcview

```bash
pipx install \
'https://github.com/goikelem/Automation-Utility-Scripts/archive/refs/heads/main.zip'
```

Alternatively, install directly from Git:

```bash
pipx install \
'git+https://github.com/goikelem/Automation-Utility-Scripts.git'
```

### Step 4: Launch

```bash
pyncview
```

---

## 🎩 Fedora

```bash
sudo dnf install -y \
    python3 \
    python3-pip \
    eccodes

python3 -m pip install --user pipx

python3 -m pipx ensurepath

pipx install \
'git+https://github.com/goikelem/Automation-Utility-Scripts.git'
```

Launch:

```bash
pyncview
```

---

## 🏹 Arch Linux

```bash
sudo pacman -Syu --needed \
    python \
    python-pip \
    eccodes

python -m pip install --user pipx

python -m pipx ensurepath

pipx install \
'git+https://github.com/goikelem/Automation-Utility-Scripts.git'
```

---

## 🦎 openSUSE

```bash
sudo zypper refresh

sudo zypper install -y \
    python3 \
    python3-pip \
    eccodes

python3 -m pip install --user pipx

python3 -m pipx ensurepath

pipx install \
'git+https://github.com/goikelem/Automation-Utility-Scripts.git'
```

---

## 🪟 Windows Subsystem for Linux (WSL)

PyNcview can run on WSL2 using WSLg for graphical applications.

### Step 1: Update WSL

Run in Windows PowerShell:

```powershell
wsl --update
wsl --shutdown
```

### Step 2: Install Linux dependencies

Inside Ubuntu WSL:

```bash
sudo apt update

sudo apt install -y \
    python3 \
    python3-pip \
    python3-venv \
    libeccodes0
```

### Step 3: Install PyNcview

```bash
python3 -m pip install --user pipx

python3 -m pipx ensurepath

pipx install \
'git+https://github.com/goikelem/Automation-Utility-Scripts.git'
```

### Step 4: Verify graphical support

```bash
echo "$DISPLAY"

echo "$WAYLAND_DISPLAY"
```

If WSLg is configured correctly, graphical applications can open directly from the Linux terminal.

---

## 📥 Install Directly from GitHub

For an existing installation:

```bash
pipx upgrade pyncview
```

For a fresh installation:

```bash
pipx install \
'git+https://github.com/goikelem/Automation-Utility-Scripts.git'
```

To reinstall:

```bash
pipx uninstall pyncview

pipx install \
'git+https://github.com/goikelem/Automation-Utility-Scripts.git'
```

---

# ▶️ Getting Started

## 1. Launch PyNcview

```bash
pyncview
```

## 2. Open a NetCDF file

```bash
pyncview /path/to/your/data.nc
```

Example:

```bash
pyncview ~/DATA/GFS_out/20261029_00/GFS_20261029_00.nc
```

## 3. Open different scientific datasets

```bash
# WRF output
pyncview wrfout_d01_2026-10-29_00:00:00

# ERA5 data
pyncview era5_data.nc

# CHIRPS precipitation
pyncview chirps_precipitation.nc

# GFS forecast
pyncview GFS_20261029_00.nc
```

These examples assume the corresponding reader and command-line file-opening functionality are available in the installed application.

---

# 📊 Scientific Visualization

PyNcview is intended for scientific exploration across several research disciplines.

### 🌦️ Numerical Weather Prediction

- GFS forecast analysis
- WRF model output inspection
- Meteorological variable exploration
- Forecast time-series visualization

### 🌍 Climate Research

- Rainfall analysis
- Temperature analysis
- Climate variability
- Seasonal and monthly data exploration

### 💧 Hydrology

- Precipitation datasets
- Streamflow and hydrological variables
- Spatial and temporal data exploration

### 🛰️ Remote Sensing

- Satellite-derived datasets
- Multidimensional raster data
- Environmental and geospatial variables

---

# 🧰 Python Dependencies

PyNcview relies on the following scientific Python ecosystem.

| Package | Purpose |
|---|---|
| NumPy | Numerical computation |
| SciPy | Scientific algorithms |
| Xarray | Multidimensional datasets |
| netCDF4 | NetCDF access |
| h5netcdf | HDF5-based NetCDF access |
| cfgrib | GRIB data reading |
| eccodes | GRIB encoding and decoding |
| Zarr | Chunked scientific storage |
| Dask | Parallel and out-of-core computing |
| Bottleneck | Fast array operations |
| cftime | Climate calendar support |
| Matplotlib | Scientific visualization |
| PySide6 | Graphical user interface |

---

# 🔧 Troubleshooting

<details>
<summary><strong>❌ Command pyncview not found</strong></summary>

Check your pipx path:

```bash
pipx ensurepath

pipx list
```

Restart the terminal and try:

```bash
pyncview
```

</details>

<details>
<summary><strong>❌ ecCodes or GRIB errors</strong></summary>

On Ubuntu/Debian:

```bash
sudo apt install -y libeccodes0
```

Check the Python package:

```bash
pipx runpip pyncview show eccodes

pipx runpip pyncview show cfgrib
```

</details>

<details>
<summary><strong>❌ PySide6 graphical interface does not open</strong></summary>

For WSL2, ensure WSLg is available.

```bash
echo "$DISPLAY"
echo "$WAYLAND_DISPLAY"
```

On a headless Linux server, use a graphical desktop or a supported X11/Wayland forwarding solution.

</details>

<details>
<summary><strong>❌ NetCDF file cannot be opened</strong></summary>

Inspect the file header:

```bash
ncdump -h your_file.nc
```

Check the installed backends:

```bash
pipx runpip pyncview show netCDF4
pipx runpip pyncview show h5netcdf
```

</details>

<details>
<summary><strong>❌ Update or repair PyNcview</strong></summary>

```bash
pipx upgrade pyncview

# Repair/reinstall if required
pipx reinstall pyncview
```

</details>

---

# 📁 Project Structure

A suggested repository organization:

```text
Automation-Utility-Scripts/
│
├── PyNcview.py
├── pyproject.toml
├── README.md
├── LICENSE
│
├── docs/
│   └── images/
│       ├── pyncview-main.png
│       ├── spatial-view.png
│       └── timeseries.png
│
├── scripts/
│   ├── install.sh
│   └── utilities/
│
└── tests/
    └── test_pyncview.py
```

---

# 🤝 Contributing

Contributions, suggestions, bug reports and feature requests are welcome!

You can contribute by:

1. Reporting bugs and installation problems.
2. Improving visualization capabilities.
3. Adding new scientific data readers.
4. Improving performance for large datasets.
5. Developing additional weather and climate analysis tools.

### Development installation

```bash
git clone \
https://github.com/goikelem/Automation-Utility-Scripts.git

cd Automation-Utility-Scripts

python3 -m venv .venv

source .venv/bin/activate

python -m pip install --upgrade pip

python -m pip install -e .
```

---

# 📜 License

This project is distributed under the MIT License, subject to the license file included in the repository.

---

# 📬 Contact & Project Information

**Developer:** Goitom Kelem

**Project:** PyNcview – Interactive Scientific Data Visualization

**GitHub Repository:**

[https://github.com/goikelem/Automation-Utility-Scripts](https://github.com/goikelem/Automation-Utility-Scripts)

**Issues and Contributions:**

[Report a bug or request a feature](https://github.com/goikelem/Automation-Utility-Scripts/issues)

---

<p align="center">
  <strong>🌍 Explore the atmosphere. Understand the climate. Visualize the data.</strong>
</p>

<p align="center">
  Made with ❤️ for the weather, climate, hydrology and scientific research community.
</p>

<p align="center">
  <strong>PyNcview | Scientific Visualization Made Accessible</strong>
</p>
