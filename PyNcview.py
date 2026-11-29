#!/usr/bin/env python3
"""PyNcview Pro: interactive NetCDF / GRIB / Zarr quick-look viewer.

Usage:
    python PyNcview.py [options] [file.nc ...]

Options:
    --lazy          never preload data; keep files open and read on demand
    --max-mb N      preload files whose decoded size is <= N MB (default 2048)
    --no-fast-exit  skip the hard exit at shutdown (only for debugging)

Requires: xarray, numpy, matplotlib, PySide6
Optional: netCDF4 / h5netcdf, dask, cfgrib, zarr, geopandas

Shortcuts: Ctrl+Left / Ctrl+Right = previous / next frame, Ctrl+P = play/pause.
Files can also be dragged and dropped onto the window.

Why the old version segfaulted on close
---------------------------------------
The native NetCDF/HDF5 handles stayed open for the whole session and were
finalised at interpreter shutdown, after Qt and the HDF5 library had already
started tearing themselves down (a classic netCDF4 / h5py / Qt ordering crash).
Now files that fit in memory are loaded and closed immediately, so no native
handle exists while the GUI runs, and shutdown is deterministic.
"""
from __future__ import annotations

import os
# Avoid HDF5 lock-file problems on shared / network filesystems.
os.environ.setdefault("HDF5_USE_FILE_LOCKING", "FALSE")

import argparse
import gc
import signal
import sys
import traceback
from pathlib import Path

import numpy as np
import xarray as xr

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QGridLayout, QLabel, QPushButton, QComboBox, QSlider,
    QFileDialog, QMessageBox, QDockWidget, QDialog, QTabWidget, QTextEdit,
    QSpinBox, QCheckBox, QGroupBox, QStatusBar, QToolBar)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT
from matplotlib.figure import Figure

APP_NAME = "PyNcview Pro"
DEFAULT_MAX_MB = 2048
GRIB_EXT = {".grb", ".grib", ".grb2", ".grib2"}
FILE_FILTER = "Data files (*.nc *.nc4 *.cdf *.grb *.grib *.grb2 *.grib2);;All files (*)"
TIME_NAMES = ("time", "valid_time", "forecast_time", "step")
ENGINES = (None, "netcdf4", "h5netcdf", "scipy")


# --------------------------------------------------------------------------- #
# Data access
# --------------------------------------------------------------------------- #
def _open_raw(p: Path) -> xr.Dataset:
    if p.is_dir() and p.suffix.lower() == ".zarr":
        return xr.open_zarr(p, chunks=None)
    if p.suffix.lower() in GRIB_EXT:
        return xr.open_dataset(p, engine="cfgrib", chunks=None)
    errors = []
    for engine in ENGINES:
        kw = dict(chunks=None, cache=False, decode_cf=True, mask_and_scale=True)
        if engine:
            kw["engine"] = engine
        try:
            return xr.open_dataset(p, **kw)
        except Exception as exc:  # try the next backend
            errors.append(f"  [{engine or 'default'}] {exc}")
    raise OSError(f"Could not open {p}\n" + "\n".join(errors))


def open_dataset(path: str, max_bytes: int | None) -> tuple[xr.Dataset, bool]:
    """Open a dataset. Returns (dataset, is_lazy).

    If the data fit within ``max_bytes`` they are read into memory and the file
    is closed straight away, so no native handle outlives this function.
    """
    ds = _open_raw(Path(path))
    if max_bytes is None or ds.nbytes > max_bytes:
        return ds, True
    try:
        ds.load()
    finally:
        ds.close()
    return ds, False


def close_quietly(ds) -> None:
    try:
        if ds is not None:
            ds.close()
    except Exception:
        pass


def find_coord(ds: xr.Dataset, candidates: tuple[str, ...], standard: str) -> str | None:
    for group in (ds.coords, ds.variables):
        for name in group:
            c = ds[name]
            if name.lower() in candidates or str(c.attrs.get("standard_name", "")).lower() == standard:
                return name
    return None


def is_regular(v: np.ndarray) -> bool:
    """True for a numeric, strictly monotonic, evenly spaced 1-D axis."""
    if v.ndim != 1 or v.size < 2 or not np.issubdtype(v.dtype, np.number):
        return False
    d = np.diff(v.astype(float))
    if not np.all(np.isfinite(d)):
        return False
    step = d.mean()
    return step != 0 and bool(np.all(np.sign(d) == np.sign(step))) and \
        bool(np.allclose(d, step, rtol=1e-3, atol=abs(step) * 1e-3))


# --------------------------------------------------------------------------- #
# Main window
# --------------------------------------------------------------------------- #
class NetCDFViewer(QMainWindow):
    def __init__(self, files=None, max_bytes: int | None = DEFAULT_MAX_MB * 1024 ** 2):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1450, 900)
        self.setAcceptDrops(True)
        self.max_bytes = max_bytes
        self.ds: xr.Dataset | None = None
        self._sources: list[xr.Dataset] = []
        self.lazy = False
        self.file_paths: list[str] = []
        self.var_name: str | None = None
        self.frame_dim: str | None = None
        self.dim_sliders: dict[str, tuple[QSlider, QLabel]] = {}
        self.plot_dims: list[str] = []
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.next_frame)
        self.playing = False
        self.current_frame = 0
        self.shapefile = None
        self._grid = None          # (x, y, arr) of the last plotted regular grid
        self._limit_cache: dict = {}
        self._closed = False
        # Multi-point time-series selection state
        self.selected_points = {}  # (iy, ix) -> metadata
        self.ts_dialog = None
        self.ts_fig = None
        self.ts_canvas = None
        self.ts_ax = None
        self._build_ui()
        if files:
            self.load_files(files)

    # ------------------------------------------------------------------ UI --
    def _build_ui(self):
        central = QWidget(); self.setCentralWidget(central)
        root = QVBoxLayout(central)
        toolbar = QToolBar("File and plot tools"); self.addToolBar(toolbar)
        for label, fn in [("Open", self.open_dialog), ("Add file", self.add_dialog),
                          ("Export PNG", self.save_png), ("Export CSV", self.save_csv),
                          ("Export NetCDF", self.save_subset), ("Shapefile", self.open_shapefile),
                          ("Clear points", self.clear_selected_points)]:
            b = QPushButton(label); b.clicked.connect(fn); toolbar.addWidget(b)
        toolbar.addSeparator()
        toolbar.addWidget(QLabel("Variable: "))
        self.variable = QComboBox(); self.variable.setMinimumWidth(250)
        self.variable.currentTextChanged.connect(self.change_variable); toolbar.addWidget(self.variable)
        toolbar.addWidget(QLabel("Palette: "))
        self.cmap = QComboBox()
        self.cmap.addItems(["viridis", "RdBu_r", "BrBG", "coolwarm", "Spectral_r", "rainbow",
                            "terrain", "plasma", "inferno", "gray"])
        self.cmap.currentTextChanged.connect(self.redraw); toolbar.addWidget(self.cmap)
        self.auto_scale = QCheckBox("Autoscale frame"); self.auto_scale.setChecked(True)
        self.auto_scale.setToolTip("On: colour range per frame.  Off: one fixed range for the whole variable (best for animations).")
        self.auto_scale.stateChanged.connect(self.redraw); toolbar.addWidget(self.auto_scale)
        self.robust = QCheckBox("Robust 2–98%"); self.robust.setChecked(True)
        self.robust.stateChanged.connect(self.redraw); toolbar.addWidget(self.robust)

        self.tabs = QTabWidget(); root.addWidget(self.tabs, 1)
        plot_page = QWidget(); plot_layout = QVBoxLayout(plot_page)
        self.fig = Figure(figsize=(10, 7), constrained_layout=True)
        self.canvas = FigureCanvas(self.fig); plot_layout.addWidget(self.canvas, 1)
        self.nav = NavigationToolbar2QT(self.canvas, plot_page); plot_layout.addWidget(self.nav)
        self.tabs.addTab(plot_page, "Plot")

        info_page = QWidget(); info_layout = QVBoxLayout(info_page)
        self.info = QTextEdit(); self.info.setReadOnly(True); info_layout.addWidget(self.info)
        self.tabs.addTab(info_page, "Dataset information")

        self.dock = QDockWidget("Dimensions & frame", self)
        self.dock.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)
        self.dock_widget = QWidget(); self.dock_layout = QVBoxLayout(self.dock_widget)
        self.file_label = QLabel("Open (or drop) a NetCDF, GRIB, or Zarr dataset")
        self.file_label.setWordWrap(True); self.dock_layout.addWidget(self.file_label)
        self.dimension_box = QGroupBox("Slice dimensions"); self.dimension_layout = QGridLayout(self.dimension_box)
        self.dock_layout.addWidget(self.dimension_box)
        frame_row = QHBoxLayout(); frame_row.addWidget(QLabel("Frame"))
        self.frame_slider = QSlider(Qt.Horizontal); self.frame_slider.setRange(0, 0)
        self.frame_slider.valueChanged.connect(self.frame_changed)
        frame_row.addWidget(self.frame_slider, 1)
        self.frame_label = QLabel("0 / 0"); frame_row.addWidget(self.frame_label)
        self.dock_layout.addLayout(frame_row)
        playrow = QHBoxLayout()
        self.play_btn = QPushButton("▶ Play"); self.play_btn.clicked.connect(self.toggle_play); playrow.addWidget(self.play_btn)
        playrow.addWidget(QLabel("FPS"))
        self.fps = QSpinBox(); self.fps.setRange(1, 30); self.fps.setValue(5)
        self.fps.valueChanged.connect(self.update_fps); playrow.addWidget(self.fps)
        self.dock_layout.addLayout(playrow)
        self.dock_layout.addWidget(QLabel("Plot dimensions (select two)"))
        self.dim_x = QComboBox(); self.dim_y = QComboBox()
        self.dim_x.currentTextChanged.connect(self.plot_dim_changed)
        self.dim_y.currentTextChanged.connect(self.plot_dim_changed)
        self.dock_layout.addWidget(QLabel("X dimension")); self.dock_layout.addWidget(self.dim_x)
        self.dock_layout.addWidget(QLabel("Y dimension")); self.dock_layout.addWidget(self.dim_y)
        self.dock_layout.addStretch()
        self.dock.setWidget(self.dock_widget); self.addDockWidget(Qt.LeftDockWidgetArea, self.dock)

        self.setStatusBar(QStatusBar())
        self.cursor_label = QLabel(""); self.cursor_label.setMinimumWidth(320)
        self.statusBar().addPermanentWidget(self.cursor_label)

        self._map_click_cid = self.canvas.mpl_connect("button_press_event", self.on_plot_click)
        self._map_move_cid = self.canvas.mpl_connect("motion_notify_event", self.on_plot_hover)

        for keys, fn in (("Ctrl+Right", lambda: self.step_frame(+1)),
                         ("Ctrl+Left", lambda: self.step_frame(-1)),
                         ("Ctrl+P", self.toggle_play)):
            QShortcut(QKeySequence(keys), self, activated=fn)

    # ------------------------------------------------------ drag & drop ----
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        paths = [u.toLocalFile() for u in event.mimeData().urls() if u.isLocalFile()]
        if paths:
            self.load_files(paths)

    # ------------------------------------------------------------ loading --
    def open_dialog(self):
        paths, _ = QFileDialog.getOpenFileNames(self, "Open data", "", FILE_FILTER)
        if paths: self.load_files(paths)

    def add_dialog(self):
        paths, _ = QFileDialog.getOpenFileNames(self, "Add data file", "", FILE_FILTER)
        if paths: self.load_files(self.file_paths + paths)

    def _release_dataset(self):
        old_sources, old_ds = self._sources, self.ds
        self.ds, self._sources = None, []
        self._grid = None
        self._limit_cache.clear()
        for s in old_sources:
            close_quietly(s)
        close_quietly(old_ds)

    def load_files(self, paths):
        opened: list[xr.Dataset] = []
        try:
            paths = [str(Path(p).expanduser()) for p in paths]
            lazy = False
            try:
                for p in paths:
                    d, is_lazy = open_dataset(p, self.max_bytes)
                    opened.append(d); lazy = lazy or is_lazy
                ds = opened[0] if len(opened) == 1 else xr.merge(opened, compat="no_conflicts", join="outer")
            except Exception:
                for d in opened: close_quietly(d)
                raise
            self.timer.stop(); self.playing = False; self.play_btn.setText("▶ Play")
            self.clear_selected_points(redraw=False, status=False)
            self._release_dataset()
            self.ds, self._sources, self.lazy, self.file_paths = ds, opened, lazy, paths
            names = [n for n, v in ds.data_vars.items() if v.ndim >= 1]
            self.variable.blockSignals(True); self.variable.clear(); self.variable.addItems(names)
            self.variable.blockSignals(False)
            self.file_label.setText("\n".join(Path(p).name for p in paths))
            self.var_name = None
            if names:
                self.variable.setCurrentIndex(0); self.configure_variable(names[0])
            else:
                self.fig.clear(); self.canvas.draw_idle()
            self.populate_info()
            mode = "on-demand" if lazy else "in memory"
            self.statusBar().showMessage(f"Loaded {len(paths)} file(s), {len(names)} data variables ({mode})")
        except Exception as e:
            QMessageBox.critical(self, "Cannot open dataset", f"{e}\n\n{traceback.format_exc()}")

    # ---------------------------------------------------- variable / dims --
    def change_variable(self, name):
        if self.ds is not None and name in self.ds.data_vars:
            self.configure_variable(name)

    def _pick_frame_dim(self, da):
        rest = [d for d in da.dims if d not in self.plot_dims]
        for d in rest:
            if d.lower() in TIME_NAMES:
                return d
        return rest[0] if rest else None

    def _set_frame_range(self, da):
        self.frame_slider.blockSignals(True)
        self.frame_slider.setMaximum(max(0, da.sizes.get(self.frame_dim, 1) - 1) if self.frame_dim else 0)
        self.frame_slider.setValue(0); self.frame_slider.blockSignals(False)
        self.current_frame = 0
        self.frame_label.setText(f"0 / {self.frame_slider.maximum()}")

    def configure_variable(self, name):
        if name != self.var_name:
            self.clear_selected_points(redraw=False, status=False)
        self.var_name = name; da = self.ds[name]
        lon = find_coord(self.ds, ("lon", "longitude", "xlon", "nav_lon"), "longitude")
        lat = find_coord(self.ds, ("lat", "latitude", "ylat", "nav_lat"), "latitude")
        preferred = [d for d in (lat, lon) if d in da.dims]
        if len(preferred) == 2: self.plot_dims = preferred
        elif da.ndim >= 2: self.plot_dims = list(da.dims[-2:])
        elif da.ndim == 1: self.plot_dims = [da.dims[0]]
        else: self.plot_dims = []
        dims = list(da.dims)
        self.dim_x.blockSignals(True); self.dim_y.blockSignals(True)
        self.dim_x.clear(); self.dim_y.clear(); self.dim_x.addItems(dims); self.dim_y.addItems(dims)
        if self.plot_dims:
            self.dim_x.setCurrentText(self.plot_dims[-1]); self.dim_y.setCurrentText(self.plot_dims[0])
        self.dim_x.blockSignals(False); self.dim_y.blockSignals(False)
        self.frame_dim = self._pick_frame_dim(da)
        self._set_frame_range(da)
        self.rebuild_dim_sliders(); self.redraw()

    def rebuild_dim_sliders(self):
        while self.dimension_layout.count():
            item = self.dimension_layout.takeAt(0)
            if item.widget(): item.widget().deleteLater()
        self.dim_sliders.clear()
        da = self.ds[self.var_name]
        for row, dim in enumerate(da.dims):
            if dim in self.plot_dims or dim == self.frame_dim: continue
            n = da.sizes[dim]
            label = QLabel(f"{dim}: 0 / {n - 1} {self._coord_text(dim, 0)}")
            slider = QSlider(Qt.Horizontal); slider.setRange(0, max(0, n - 1)); slider.valueChanged.connect(self.redraw)
            self.dimension_layout.addWidget(label, row, 0); self.dimension_layout.addWidget(slider, row, 1)
            self.dim_sliders[dim] = (slider, label)

    def plot_dim_changed(self, *_):
        if self.ds is None or not self.var_name: return
        x, y = self.dim_x.currentText(), self.dim_y.currentText()
        if not x or not y: return
        if x == y:
            self.statusBar().showMessage("Choose two different dimensions for a 2D plot", 3000); return
        self.plot_dims = [y, x]
        da = self.ds[self.var_name]
        self.frame_dim = self._pick_frame_dim(da)
        self._set_frame_range(da)
        self.rebuild_dim_sliders(); self.redraw()

    def _coord_text(self, dim, idx):
        """Human-readable coordinate value for index ``idx`` of ``dim`` ('' if none)."""
        try:
            if self.ds is not None and dim in self.ds.coords and self.ds[dim].ndim == 1:
                v = self.ds[dim].values[idx]
                if np.issubdtype(np.asarray(v).dtype, np.datetime64):
                    return f"({np.datetime_as_string(v, unit='m')})"
                if isinstance(v, (float, np.floating)):
                    return f"({v:.6g})"
                return f"({v})"
        except Exception:
            pass
        return ""

    def selected_data(self):
        da = self.ds[self.var_name]
        indexers = {}
        for dim, (slider, label) in self.dim_sliders.items():
            indexers[dim] = slider.value()
            label.setText(f"{dim}: {slider.value()} / {slider.maximum()} {self._coord_text(dim, slider.value())}")
        if self.frame_dim and self.frame_dim not in self.plot_dims:
            indexers[self.frame_dim] = self.frame_slider.value()
        if indexers: da = da.isel(indexers)
        da = da.squeeze(drop=True)
        if len(self.plot_dims) == 2:
            wanted = [d for d in self.plot_dims if d in da.dims]
            if len(wanted) == 2: da = da.transpose(*wanted)
        return da

    # ------------------------------------------------------------ colours --
    @staticmethod
    def _limits_from(vals, robust):
        if vals.size == 0: return None, None
        if robust: vmin, vmax = np.percentile(vals, [2, 98])
        else: vmin, vmax = float(vals.min()), float(vals.max())
        if not np.isfinite(vmin + vmax) or vmin >= vmax: return None, None
        return float(vmin), float(vmax)

    def _global_limits(self, robust):
        key = (self.var_name, robust)
        if key not in self._limit_cache:
            da = self.ds[self.var_name]
            if da.size > 4_000_000:  # sample on a strided grid to keep this fast
                s = int(np.ceil((da.size / 4e6) ** (1 / max(da.ndim, 1))))
                da = da.isel({d: slice(None, None, s) for d in da.dims})
            vals = np.asarray(da.values, dtype=float).ravel()
            self._limit_cache[key] = self._limits_from(vals[np.isfinite(vals)], robust)
        return self._limit_cache[key]

    def _color_limits(self, arr):
        robust = self.robust.isChecked()
        if self.auto_scale.isChecked():
            return self._limits_from(arr.compressed(), robust)
        return self._global_limits(robust)

    # -------------------------------------------------------------- redraw --
    def redraw(self, *_):
        if self.ds is None or not self.var_name or self._closed: return
        try:
            da = self.selected_data()
            self.fig.clear(); ax = self.fig.add_subplot(111)
            self._grid = None
            arr = np.ma.masked_invalid(np.asarray(da.values, dtype=float))
            attrs = self.ds[self.var_name].attrs
            if arr.ndim == 2:
                xname, yname = da.dims[-1], da.dims[-2]
                x = np.asarray(self.ds[xname].values) if xname in self.ds.variables else np.arange(arr.shape[1])
                y = np.asarray(self.ds[yname].values) if yname in self.ds.variables else np.arange(arr.shape[0])
                if x.ndim > 1: x = x[0, :]
                if y.ndim > 1: y = y[:, 0]
                vmin, vmax = self._color_limits(arr)
                kw = dict(cmap=self.cmap.currentText(), vmin=vmin, vmax=vmax)
                if is_regular(x) and is_regular(y):
                    # Fast path: regular grid -> image (much quicker than pcolormesh)
                    a, xs, ys = arr, x.astype(float), y.astype(float)
                    if xs[0] > xs[-1]: a, xs = a[:, ::-1], xs[::-1]
                    if ys[0] > ys[-1]: a, ys = a[::-1, :], ys[::-1]
                    dx, dy = (xs[-1] - xs[0]) / (xs.size - 1), (ys[-1] - ys[0]) / (ys.size - 1)
                    extent = (xs[0] - dx / 2, xs[-1] + dx / 2, ys[0] - dy / 2, ys[-1] + dy / 2)
                    mesh = ax.imshow(a, origin="lower", extent=extent, aspect="auto",
                                     interpolation="nearest", **kw)
                    self._grid = (x, y, arr)
                else:
                    mesh = ax.pcolormesh(x, y, arr, shading="auto", **kw)
                self.fig.colorbar(mesh, ax=ax, label=f"{self.var_name} ({attrs.get('units', '')})")
                xlab = f"{xname} {self.ds[xname].attrs.get('units', '')}" if xname in self.ds.variables else xname
                ylab = f"{yname} {self.ds[yname].attrs.get('units', '')}" if yname in self.ds.variables else yname
                if xname in self.ds.variables and (xname.lower() in ("lon", "longitude")
                        or "longitude" in str(self.ds[xname].attrs.get("standard_name", ""))):
                    xlab, ylab = "Longitude", "Latitude"
                ax.set_xlabel(xlab.strip()); ax.set_ylabel(ylab.strip())
                if self.shapefile is not None:
                    xl, yl = ax.get_xlim(), ax.get_ylim()
                    try: self.shapefile.boundary.plot(ax=ax, color="black", linewidth=0.7, alpha=0.8)
                    except Exception: pass
                    ax.set_aspect("auto"); ax.set_xlim(xl); ax.set_ylim(yl)
                for point in self.selected_points.values():
                    ax.plot(point["map_x"], point["map_y"], marker="o", markersize=8,
                            markerfacecolor=point["color"], markeredgecolor="white",
                            markeredgewidth=1.2, linestyle="none", zorder=20)
            elif arr.ndim == 1:
                dim = da.dims[0]
                x = self.ds[dim].values if dim in self.ds.variables else np.arange(arr.size)
                ax.plot(x, arr, linewidth=1.6); ax.set_xlabel(dim)
                ax.set_ylabel(f"{self.var_name} {attrs.get('units', '')}".strip()); ax.grid(True, alpha=.25)
            elif arr.ndim == 0:
                ax.text(.5, .5, f"{float(arr):.6g}", ha="center", va="center", fontsize=22); ax.set_axis_off()
            else:
                ax.text(.5, .5, f"Selected data has {arr.ndim} dimensions.\nChoose plot dimensions in the left panel.",
                        ha="center", va="center"); ax.set_axis_off()
            title = str(attrs.get("long_name", self.var_name))
            if self.frame_dim:
                idx = self.frame_slider.value()
                title += f" | {self.frame_dim} {idx} {self._coord_text(self.frame_dim, idx)}".rstrip()
            ax.set_title(title); self.canvas.draw_idle()
            finite = arr.compressed() if np.ma.isMaskedArray(arr) else arr[np.isfinite(arr)]
            if finite.size:
                self.statusBar().showMessage(
                    f"Shape: {arr.shape} | min {finite.min():.5g} | max {finite.max():.5g} | mean {finite.mean():.5g}")
        except Exception as e:
            self.statusBar().showMessage(f"Plot error: {e}", 8000)

    # ----------------------------------------------------------- animation --
    def frame_changed(self, value):
        self.current_frame = value
        self.frame_label.setText(f"{value} / {self.frame_slider.maximum()}")
        self.redraw()

    def toggle_play(self):
        self.playing = not self.playing
        if self.playing:
            self.timer.start(max(30, int(1000 / self.fps.value()))); self.play_btn.setText("❚❚ Pause")
        else:
            self.timer.stop(); self.play_btn.setText("▶ Play")

    def update_fps(self, value):
        if self.playing: self.timer.start(max(30, int(1000 / value)))

    def step_frame(self, delta):
        m = self.frame_slider.maximum()
        if m > 0: self.frame_slider.setValue((self.frame_slider.value() + delta) % (m + 1))

    def next_frame(self):
        self.step_frame(+1)

    # -------------------------------------------------------------- export --
    def save_png(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save plot", "plot.png", "PNG (*.png);;PDF (*.pdf);;SVG (*.svg)")
        if path:
            try: self.fig.savefig(path, dpi=300, bbox_inches="tight"); self.statusBar().showMessage(f"Saved {path}")
            except Exception as e: QMessageBox.warning(self, "Export failed", str(e))

    def save_csv(self):
        if self.ds is None or not self.var_name: return
        path, _ = QFileDialog.getSaveFileName(self, "Export selected data", "selected_data.csv", "CSV (*.csv)")
        if path:
            try:
                self.selected_data().to_dataframe(name=self.var_name).reset_index().to_csv(path, index=False)
                self.statusBar().showMessage(f"Saved {path}")
            except Exception as e: QMessageBox.warning(self, "CSV export failed", str(e))

    def save_subset(self):
        if self.ds is None or not self.var_name: return
        path, _ = QFileDialog.getSaveFileName(self, "Export selected variable", "selected_data.nc", "NetCDF (*.nc)")
        if path:
            try:
                self.selected_data().to_dataset(name=self.var_name).to_netcdf(path)
                self.statusBar().showMessage(f"Saved {path}")
            except Exception as e: QMessageBox.warning(self, "NetCDF export failed", str(e))

    def open_shapefile(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open shapefile", "", "Shapefile (*.shp)")
        if not path: return
        try:
            import geopandas as gpd
            self.shapefile = gpd.read_file(path)
            self.redraw(); self.statusBar().showMessage(f"Loaded boundary: {path}")
        except Exception as e: QMessageBox.warning(self, "Shapefile unavailable", f"Install geopandas.\n{e}")

    # --------------------------------------------------- mouse interaction --
    def _nav_active(self):
        m = getattr(self.nav, "mode", "")
        return bool(getattr(m, "value", m))  # zoom / pan active -> don't treat clicks as picks

    def on_plot_hover(self, event):
        if self._grid is None or event.inaxes is None or event.xdata is None or event.ydata is None:
            self.cursor_label.setText(""); return
        x, y, arr = self._grid
        try:
            ix = int(np.argmin(np.abs(x.astype(float) - event.xdata)))
            iy = int(np.argmin(np.abs(y.astype(float) - event.ydata)))
            v = arr[iy, ix]
            vs = "masked" if v is np.ma.masked else f"{float(v):.5g}"
            self.cursor_label.setText(f"x={x[ix]:.5g}  y={y[iy]:.5g}  value={vs}")
        except Exception:
            self.cursor_label.setText("")

    def on_plot_click(self, event):
        """Add a grid point to a persistent multi-location time-series comparison."""
        if (event.button != 1 or self._nav_active() or event.inaxes is None
                or event.xdata is None or event.ydata is None or self.ds is None or not self.var_name):
            return
        try:
            da = self.selected_data()
            if da.ndim != 2: return
            ydim, xdim = da.dims[-2], da.dims[-1]
            xcoord = self.ds[xdim] if xdim in self.ds.variables else None
            ycoord = self.ds[ydim] if ydim in self.ds.variables else None
            xv = np.asarray(xcoord.values) if xcoord is not None else np.arange(da.sizes[xdim])
            yv = np.asarray(ycoord.values) if ycoord is not None else np.arange(da.sizes[ydim])
            if xv.ndim == 1 and yv.ndim == 1:
                ix = int(np.nanargmin(np.abs(xv.astype(float) - float(event.xdata))))
                iy = int(np.nanargmin(np.abs(yv.astype(float) - float(event.ydata))))
                map_x, map_y = float(xv[ix]), float(yv[iy])
            else:
                if xv.ndim == 1: xv = np.broadcast_to(xv[None, :], (da.sizes[ydim], da.sizes[xdim]))
                if yv.ndim == 1: yv = np.broadcast_to(yv[:, None], (da.sizes[ydim], da.sizes[xdim]))
                distance = (xv.astype(float) - float(event.xdata)) ** 2 + (yv.astype(float) - float(event.ydata)) ** 2
                iy, ix = np.unravel_index(np.nanargmin(distance), distance.shape)
                map_x, map_y = float(xv[iy, ix]), float(yv[iy, ix])
            key = (int(iy), int(ix))
            if key not in self.selected_points:
                colors = ["tab:blue", "tab:orange", "tab:green", "tab:red", "tab:purple",
                          "tab:brown", "tab:pink", "tab:gray", "tab:olive", "tab:cyan"]
                self.selected_points[key] = {
                    "ix": int(ix), "iy": int(iy), "xdim": xdim, "ydim": ydim,
                    "xval": xv[ix] if xv.ndim == 1 else xv[iy, ix],
                    "yval": yv[iy] if yv.ndim == 1 else yv[iy, ix],
                    "map_x": map_x, "map_y": map_y, "color": colors[len(self.selected_points) % len(colors)],
                }
            point = self.selected_points[key]
            self.redraw()
            self.update_multi_timeseries()
            self.statusBar().showMessage(
                f"Selected {len(self.selected_points)} point(s): {xdim}={point['xval']} | {ydim}={point['yval']}", 10000)
        except Exception as e:
            self.statusBar().showMessage(f"Point selection error: {e}", 8000)

    # ---------------------------------------------------------- time series --
    def _dispose_ts_dialog(self):
        dialog = self.ts_dialog
        self.ts_dialog = self.ts_fig = self.ts_canvas = self.ts_ax = None
        if dialog is not None:
            try:
                dialog.close(); dialog.deleteLater()
            except RuntimeError:
                pass

    def clear_selected_points(self, redraw=True, status=True):
        """Clear selected points and safely dispose of the comparison window."""
        self.selected_points.clear()
        self._dispose_ts_dialog()
        if redraw and self.ds is not None and not self._closed:
            self.redraw()
        if status and not self._closed:
            self.statusBar().showMessage("Cleared selected time-series points", 3000)

    def _extract_point_series(self, point):
        source = self.ds[self.var_name]

        def is_time_dimension(dim):
            if dim.lower() in TIME_NAMES: return True
            coord = source.coords[dim] if dim in source.coords else None
            return bool(coord is not None and (
                str(coord.attrs.get("standard_name", "")).lower() == "time"
                or " since " in str(coord.attrs.get("units", "")).lower()))

        time_dim = next((d for d in source.dims if is_time_dimension(d)), None) or self.frame_dim
        xdim, ydim = point["xdim"], point["ydim"]
        if time_dim is None or time_dim not in source.dims or time_dim in (xdim, ydim):
            raise ValueError("This variable has no usable time dimension.")
        indexers = {xdim: point["ix"], ydim: point["iy"]}
        for dim, (slider, _l) in self.dim_sliders.items():
            if dim not in (xdim, ydim, time_dim): indexers[dim] = int(slider.value())
        if self.frame_dim and self.frame_dim not in (xdim, ydim, time_dim):
            indexers[self.frame_dim] = int(self.frame_slider.value())
        series = source.isel(indexers).squeeze(drop=True)
        if time_dim not in series.dims:
            raise ValueError("The selected dimensions removed the time axis.")
        series = series.transpose(time_dim)
        vals = np.asarray(series.values, dtype=float).squeeze()
        if vals.ndim != 1:
            raise ValueError(f"Expected a 1-D series, got shape {vals.shape}.")
        times = np.asarray(series[time_dim].values) if time_dim in series.coords else np.arange(vals.size)
        return time_dim, times, vals

    def _ts_finished(self, dialog):
        if self.ts_dialog is dialog:  # user closed the window; keep the selected points
            self.ts_dialog = self.ts_fig = self.ts_canvas = self.ts_ax = None
        try: dialog.deleteLater()
        except RuntimeError: pass

    def update_multi_timeseries(self):
        """Create or refresh the shared comparison chart for all clicked points."""
        if not self.selected_points: return
        if self.ts_dialog is None:
            dlg = QDialog(self)
            dlg.setWindowTitle(f"{self.var_name} — multi-point time series")
            dlg.resize(1050, 650)
            layout = QVBoxLayout(dlg)
            self.ts_fig = Figure(figsize=(11, 6), constrained_layout=True)
            self.ts_canvas = FigureCanvas(self.ts_fig)
            bar = QHBoxLayout()
            bar.addWidget(NavigationToolbar2QT(self.ts_canvas, dlg), 1)
            export_btn = QPushButton("Export points CSV")
            export_btn.setToolTip("Save the time series of all selected points to a CSV file")
            export_btn.clicked.connect(self.export_points_csv)
            bar.addWidget(export_btn)
            layout.addLayout(bar)
            layout.addWidget(self.ts_canvas, 1)
            dlg.finished.connect(lambda *_, d=dlg: self._ts_finished(d))
            self.ts_dialog = dlg
        if not self.ts_dialog.isVisible(): self.ts_dialog.show()
        self.ts_fig.clear()
        self.ts_ax = self.ts_fig.add_subplot(111)
        units = self.ds[self.var_name].attrs.get("units", "")
        title = self.ds[self.var_name].attrs.get("long_name", self.var_name)
        xlabel = "Time"
        for point in self.selected_points.values():
            try:
                time_dim, times, vals = self._extract_point_series(point)
                xlabel = time_dim
                label = f"{point['ydim']}={point['yval']}, {point['xdim']}={point['xval']}"
                self.ts_ax.plot(times, np.ma.masked_invalid(vals), color=point["color"], linewidth=1.6, label=label)
            except Exception as e:
                self.statusBar().showMessage(f"Time series error: {e}", 6000)
        self.ts_ax.set_title(f"{title} — selected grid points")
        self.ts_ax.set_xlabel(xlabel)
        self.ts_ax.set_ylabel(f"{self.var_name} ({units})" if units else self.var_name)
        self.ts_ax.grid(True, alpha=0.3)
        if self.ts_ax.get_legend_handles_labels()[0]: self.ts_ax.legend(loc="best", fontsize="small")
        self.ts_fig.autofmt_xdate()
        self.ts_canvas.draw_idle()
        self.ts_dialog.raise_(); self.ts_dialog.activateWindow()

    def export_points_csv(self):
        """Write the time series of every selected point to one CSV (time + one column per point)."""
        if not self.selected_points or self.ds is None or not self.var_name:
            QMessageBox.information(self, "Export points", "Click one or more points on the map first.")
            return
        default = f"{self.var_name}_points.csv"
        path, _ = QFileDialog.getSaveFileName(self.ts_dialog or self, "Export selected points",
                                              default, "CSV (*.csv)")
        if not path: return
        try:
            import csv
            columns, times, time_name = [], None, "time"
            for point in self.selected_points.values():
                time_name, t, vals = self._extract_point_series(point)
                if times is None: times = t
                n = min(len(times), len(vals))
                header = (f"{self.var_name}[{point['ydim']}={point['yval']},"
                          f"{point['xdim']}={point['xval']}]")
                columns.append((header, vals[:n]))
            n = min(len(c[1]) for c in columns)

            def fmt_time(v):
                if np.issubdtype(np.asarray(v).dtype, np.datetime64):
                    return str(np.datetime_as_string(v, unit="s"))
                return str(v)

            with open(path, "w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow([time_name] + [c[0] for c in columns])
                for i in range(n):
                    w.writerow([fmt_time(times[i])] +
                               ["" if not np.isfinite(c[1][i]) else repr(float(c[1][i])) for c in columns])
            self.statusBar().showMessage(f"Saved {len(columns)} point(s), {n} rows to {path}", 8000)
        except Exception as e:
            QMessageBox.warning(self, "Points CSV export failed", str(e))

    # ----------------------------------------------------------------- info --
    def populate_info(self):
        if self.ds is None: return
        mode = "on-demand (file kept open)" if self.lazy else "loaded in memory (file closed)"
        lines = [f"Files: {', '.join(self.file_paths)}", f"Data access: {mode}", "", "Global attributes:"]
        lines.extend(f"  {k}: {v}" for k, v in self.ds.attrs.items())
        lines += ["", "Dimensions:"]
        lines.extend(f"  {k}: {v}" for k, v in self.ds.sizes.items())
        lines += ["", "Variables:"]
        for name, da in self.ds.variables.items():
            lines.append(f"  {name} {da.dims} shape={da.shape} dtype={da.dtype}")
            for k, v in da.attrs.items(): lines.append(f"      {k}: {v}")
        self.info.setPlainText("\n".join(lines))

    # ------------------------------------------------------------- shutdown --
    def shutdown(self):
        """Idempotent, ordered teardown: GUI callbacks first, native handles last."""
        if self._closed: return
        self._closed = True
        self.timer.stop(); self.playing = False
        for cid in (self._map_click_cid, self._map_move_cid):
            try: self.canvas.mpl_disconnect(cid)
            except Exception: pass
        self._dispose_ts_dialog()
        self.selected_points.clear()
        self._release_dataset()
        self.shapefile = None

    def closeEvent(self, event):
        try: self.shutdown()
        finally: event.accept()


# --------------------------------------------------------------------------- #
def main(argv=None):
    parser = argparse.ArgumentParser(description="NetCDF / GRIB / Zarr quick-look viewer")
    parser.add_argument("files", nargs="*", help="data files to open")
    parser.add_argument("--lazy", action="store_true", help="never preload data into memory")
    parser.add_argument("--max-mb", type=float, default=DEFAULT_MAX_MB,
                        help=f"preload files up to this decoded size in MB (default {DEFAULT_MAX_MB})")
    parser.add_argument("--no-fast-exit", action="store_true", help="do not hard-exit after cleanup")
    args, qt_args = parser.parse_known_args(sys.argv[1:] if argv is None else argv)

    app = QApplication([sys.argv[0], *qt_args])
    app.setApplicationName(APP_NAME)
    app.setQuitOnLastWindowClosed(True)

    # Let Ctrl+C quit cleanly: Python only runs signal handlers while it has control,
    # so a periodic no-op timer wakes the interpreter inside the Qt event loop.
    signal.signal(signal.SIGINT, lambda *_: app.quit())
    wake = QTimer(); wake.timeout.connect(lambda: None); wake.start(250)

    max_bytes = None if args.lazy else int(args.max_mb * 1024 ** 2)
    win = NetCDFViewer(args.files, max_bytes=max_bytes)
    win.show()
    code = app.exec()

    # Deterministic teardown before the interpreter starts finalising libraries.
    wake.stop()
    win.shutdown()
    win.deleteLater()
    app.processEvents()
    del win
    gc.collect()
    if not args.no_fast_exit:
        # Everything is released; skip interpreter finalisation, where the
        # netCDF4/HDF5/Qt destructor-order crash used to happen.
        sys.stdout.flush(); sys.stderr.flush()
        os._exit(code)
    return code


if __name__ == "__main__":
    sys.exit(main())
