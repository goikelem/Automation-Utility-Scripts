# Make PyNcview installable as `pyncview`

Copy `pyproject.toml` into the repository root, beside `PyNcview.py` and
`PyNcview_README.md`. No rewrite of the viewer is required: the existing
`main()` function is exposed as the `pyncview` command.

## Install system-wide on Linux (recommended: pipx)

On Ubuntu/Debian:

```bash
sudo apt update
sudo apt install -y pipx
sudo pipx ensurepath --global
sudo pipx install --global 'git+https://github.com/goikelem/Automation-Utility-Scripts.git'
```

Open a new terminal, then run:

```bash
pyncview --help
pyncview /path/to/file.nc
```

The global pipx application directory is `/usr/local/bin`; each app gets an
isolated environment, avoiding conflicts with OS-managed Python packages.

## Optional data formats

Install with optional backends if needed:

```bash
sudo pipx install --global --force \
  'git+https://github.com/goikelem/Automation-Utility-Scripts.git#egg=pyncview[all]'
```

If pipx does not accept that extras syntax with your version, install the
base application first, then inject extras:

```bash
sudo pipx inject --global pyncview netCDF4 h5netcdf cfgrib eccodes zarr dask geopandas
```

GRIB support additionally requires a working ecCodes installation. On
Ubuntu/Debian, install the system package when available:

```bash
sudo apt install -y libeccodes0
```

## Upgrade / uninstall

```bash
sudo pipx upgrade --global pyncview
sudo pipx uninstall --global pyncview
```

## Publish the change

From a local clone of `Automation-Utility-Scripts`:

```bash
cp /path/to/pyproject.toml .
git add pyproject.toml
git commit -m "Package PyNcview as pyncview CLI"
git push origin main
```

After `pyproject.toml` is pushed, the GitHub pipx install command above can
install the project directly. Until that commit is pushed, GitHub installation
will not work because the repository does not yet contain packaging metadata.
