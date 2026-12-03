
# PyNcview Pro

### Advanced NetCDF, GRIB, and Climate Data Visualization for Linux

**PyNcview Pro** is a Python-based scientific visualization application designed for working with meteorological, climatological, and geospatial datasets. It provides interactive visualization and time-series exploration of multidimensional scientific data.

Developed by **Goitom Kelem**.

---

## Features

- **NetCDF support:** Open and explore `.nc` and `.nc4` datasets.
- **GRIB support:** Read meteorological GRIB1 and GRIB2 datasets using ecCodes and cfgrib.
- **Interactive visualization:** Explore spatial fields and multidimensional variables.
- **Multi-point time series:** Click multiple locations on a map to generate time-series plots with different colors.
- **Climate data processing:** Work with precipitation, temperature, humidity, wind, pressure, and other atmospheric variables.
- **Scientific computation:** NumPy, SciPy, Xarray, and Dask integration.
- **Large datasets:** Support chunked and parallel data processing.
- **Zarr support:** Work with chunked, compressed multidimensional datasets.
- **Scientific plotting:** Matplotlib-based visualization.
- **Qt interface:** PySide6-based graphical application.

## Supported Data Formats

| Format | Extension | Library |
|---|---|---|
| NetCDF | `.nc`, `.nc4` | netCDF4, h5netcdf |
| GRIB | `.grib`, `.grb`, `.grib2` | cfgrib, ecCodes |
| Zarr | `.zarr` | Zarr, Xarray |
| HDF5 | `.h5`, `.hdf5` | h5py |
| Other Xarray-supported formats | Various | Xarray |

## Installation

### Requirements

- Ubuntu 22.04 or later
- Python 3.10 or later
- Internet connection for installation
- sudo privileges for system dependencies

### 1. Install PyNcview Pro

Install all system prerequisites and the application with one command:

```bash
sudo apt update && sudo apt install -y python3-venv python3-pip pipx libeccodes0 && sudo pipx install --global 'git+https://github.com/goikelem/Automation-Utility-Scripts.git'
```

The installation uses pipx to create an isolated Python environment and automatically install the dependencies declared in `pyproject.toml`.

### 2. Launch the application

```bash
pyncview
```

If the application provides additional command-line arguments:

```bash
pyncview --help
```

## Updating

Upgrade to the latest GitHub version:

```bash
sudo pipx upgrade --global pyncview
```

Force reinstall:

```bash
sudo pipx uninstall --global pyncview && sudo pipx install --global 'git+https://github.com/goikelem/Automation-Utility-Scripts.git'
```

## Uninstallation

```bash
sudo pipx uninstall --global pyncview
```

## Python Environment

PyNcview Pro uses the following scientific Python libraries:

| Library | Purpose |
|---|---|
| NumPy | Numerical computations |
| SciPy | Scientific algorithms |
| Pandas | Data manipulation |
| Xarray | Multidimensional scientific data |
| netCDF4 | NetCDF file access |
| h5netcdf | HDF5-based NetCDF access |
| cfgrib | GRIB file access |
| eccodes | GRIB decoding |
| Dask | Parallel and out-of-core processing |
| Zarr | Chunked scientific storage |
| Bottleneck | Optimized array operations |
| cftime | Climate calendar handling |
| Matplotlib | Scientific visualization |
| PySide6 | Graphical user interface |

## Development Installation

Clone the repository:

```bash
git clone https://github.com/goikelem/Automation-Utility-Scripts.git

cd Automation-Utility-Scripts
```

Create a virtual environment:

```bash
python3 -m venv .venv

source .venv/bin/activate
```

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install the project:

```bash
pip install -e .
```

Install optional GIS and interactive dependencies:

```bash
pip install -e ".[all]"
```

## Verify Dependencies

Run:

```bash
python - <<'PY'
import numpy
import scipy
import pandas
import xarray
import netCDF4
import h5netcdf
import cfgrib
import eccodes
import dask
import zarr
import bottleneck
import cftime
import matplotlib
import PySide6

print("PyNcview Pro dependencies successfully loaded.")
print("NumPy:", numpy.__version__)
print("SciPy:", scipy.__version__)
print("Xarray:", xarray.__version__)
print("NetCDF4:", netCDF4.__version__)
print("Dask:", dask.__version__)
print("Zarr:", zarr.__version__)
print("PySide6:", PySide6.__version__)
PY
```

## Example Scientific Applications

PyNcview Pro is intended for exploring datasets from:

- Numerical Weather Prediction (NWP)
- Weather Research and Forecasting (WRF)
- Global Forecast System (GFS)
- European Centre for Medium-Range Weather Forecasts (ECMWF)
- ERA5 and ERA5-Land
- CHIRPS and CHIRPS-GEFS
- CMIP6 and CMIP7
- Satellite and remote-sensing products
- Hydrological and climate research datasets

## Troubleshooting

### Application command not found

Check the pipx installation:

```bash
pipx list
```

Check whether the global executable directory is in your PATH:

```bash
pipx ensurepath
```

Restart your terminal if necessary.

### GRIB/ecCodes library errors

Install the Ubuntu system library:

```bash
sudo apt install -y libeccodes0
```

Verify Python bindings:

```bash
python -c "import eccodes; print(eccodes.__version__)"
```

### NetCDF import errors

Reinstall the dependencies through pipx:

```bash
sudo pipx reinstall --global pyncview
```

### Inspect the application environment

```bash
/opt/pipx/venvs/pyncview/bin/python -m pip list
```

---

## Project Repository

GitHub:

https://github.com/goikelem/Automation-Utility-Scripts

## Author

**Goitom Kelem**

Meteorology | Weather and Climate Modeling | Hydrology | GIS and Remote Sensing | Scientific Computing

## License

MIT License.

See the `LICENSE` file for details.

---

**PyNcview Pro — Explore, Visualize, and Analyze Scientific Data.**
