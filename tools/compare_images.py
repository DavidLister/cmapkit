"""Compare colour maps on one image, with a split loupe.

Usage:

    python tools/compare_images.py [IMAGE] [--maps DIR] [--height ROWS]

The window holds a browser of the file system on the left and the image on
the right. An image is opened by choosing it in the browser, with File, Open
(Ctrl+O), or by naming it on the command line; Page Down and Page Up open the
next and the previous image of the same directory. An image is a raw image
(a 16-bit TIFF from the microscope, or any grey image); a colour image is
reduced to its mean of the three channels. It is scaled to [0, 1] (square
root by default, which makes shot noise equal at every level; also linear
or logarithmic) and shown through two colour maps, A and B, chosen from the
lists at the top of the window. Each list gives first the maps of cmapkit
(those shipped with cmapkit.hdrmaps, and any experimental maps stored in
docs/data/absolute_maps.json), then, below a dividing line, the maps of
matplotlib named in BUILTIN and every lookup table (an .npy array of sRGB
values, n x 3, in [0, 1]) in the directories given with --maps.

The whole image is shown through A. Under the pointer a loupe shows the
region about the pointer, divided down the middle: A on the left and B on
the right, both of the same region, so that features run continuously across
the division. Below the image are, for A and for B, the histogram of the
scaled data with each bar in the colour the map gives it, above the map
itself; a line on each marks the value under the pointer.

Each map may be shown without blur (the default), with a fixed Gaussian
blur, or with the blur at which it shows the noise at T colour differences
per noise standard deviation (cmapkit.hdrmaps.noise): a long map then gets
more blur than a short one. The matched blur needs an estimate of the noise,
which is not available for every image (a drawing without noise, or a very
small image); the status bar says so when it is missing.

Keys (with the pointer over the figure):

    w              exchange A and B
    m              show A or B in the main view
    scroll wheel   magnify or reduce in the loupe (starts at 1:1)
    +, -           larger or smaller loupe
    Page Down, Up  next or previous image in the directory
    Ctrl+O         open an image
"""

import argparse
import sys
from pathlib import Path

import numpy as np

# Run from a checkout without installing: the package is one level up.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

BUILTIN = ["gray", "viridis", "cividis", "magma", "inferno", "plasma", "turbo", "jet"]
IMAGES = ("*.tif", "*.tiff", "*.png", "*.jpg", "*.jpeg", "*.bmp", "*.gif", "*.webp",
          "*.pgm", "*.ppm")
EXPERIMENTAL = Path(__file__).resolve().parents[1] / "docs/data/absolute_maps.json"


# Data and maps.

def load_raw(path, height=None):
    path = Path(path)
    if path.suffix.lower() in {".tif", ".tiff"}:
        import tifffile
        a = tifffile.imread(path)
    else:
        from PIL import Image
        im = Image.open(path)
        # Grey images keep their depth (16-bit PNG, 32-bit integer or float);
        # others are taken as RGB and averaged below.
        a = np.asarray(im if im.mode in ("L", "I", "I;16", "I;16B", "F") else im.convert("RGB"))
    a = np.asarray(a, float)
    if a.ndim == 3:
        a = a.mean(-1)
    return a[:height] if height else a


def load_maps(dirs):
    """The maps of cmapkit, and the others: two dicts, name -> sRGB table."""
    import matplotlib.pyplot as plt
    from cmapkit.hdrmaps import names, path_map
    own, other = {}, {}
    for name in names():
        own[name] = path_map(name).lut.astype(np.float32)
    if EXPERIMENTAL.exists():
        import json
        from cmapkit.hdrmaps.paths import PathMap
        for name, entry in json.loads(EXPERIMENTAL.read_text())["maps"].items():
            lut = PathMap(np.asarray(entry["points"], float)).lut.astype(np.float32)
            own[f"{name} (exp.)"] = lut[::-1] if entry.get("reverse") else lut
    for name in BUILTIN:
        cm = plt.get_cmap(name)
        n = cm.N if hasattr(cm, "colors") else 1024
        other[name] = cm(np.linspace(0, 1, n))[:, :3].astype(np.float32)
    for d in dirs:
        for f in sorted(Path(d).glob("*.npy")):
            lut = np.load(f).astype(np.float32)
            if lut.max() > 1.5:
                lut = lut / 255.0
            other[f.stem] = lut[:, :3]
    return own, other


def crop(img, y0, x0, h, w, fill=128):
    """img[y0:y0+h, x0:x0+w], padded with grey where it leaves the image."""
    out = np.full((h, w, 3), fill, np.uint8)
    H, W = img.shape[:2]
    ya, yb, xa, xb = max(y0, 0), min(y0 + h, H), max(x0, 0), min(x0 + w, W)
    if ya < yb and xa < xb:
        out[ya - y0:yb - y0, xa - x0:xb - x0] = img[ya:yb, xa:xb]
    return out


class Renderer:
    """Scaled data at each blur, and the images and histograms of the maps,
    computed when first asked for and kept."""

    def __init__(self, raw, kind="sqrt"):
        from cmapkit.hdrmaps import scale
        from cmapkit.hdrmaps.noise import noise_sd
        self.raw, self.kind = raw, kind
        self.t = {0.0: scale(raw, kind).astype(np.float32)}
        try:
            self.sigma0 = noise_sd(self.t[0.0])
        except ValueError:
            self.sigma0 = None
        self.images = {}

    def data(self, blur):
        blur = round(float(blur), 2)
        if blur not in self.t:
            # The blur is applied to the scaled data, in which the noise model
            # of cmapkit.hdrmaps.noise holds, as in cmapkit.hdrmaps.render.
            from scipy.ndimage import gaussian_filter
            self.t[blur] = gaussian_filter(self.t[0.0], blur)
        return self.t[blur]

    def image(self, name, lut, blur):
        key = (name, round(float(blur), 2))
        if key not in self.images:
            t = self.data(blur)
            idx = (t * (len(lut) - 1) + 0.5).astype(np.int32)
            self.images[key] = (lut[idx] * 255 + 0.5).astype(np.uint8)
            if len(self.images) > 12:        # keep memory bounded
                self.images.pop(next(iter(self.images)))
        return self.images[key]


# The window.

class Viewer:
    def __init__(self, maps, start=None, height=None, size=440):
        from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
        from matplotlib.backends.qt_compat import QtCore, QtGui, QtWidgets
        from matplotlib.figure import Figure
        from matplotlib.lines import Line2D
        from matplotlib.patches import Rectangle
        from cmapkit.hdrmaps.noise import map_length

        self.QtCore, self.QtWidgets = QtCore, QtWidgets
        own, other = maps
        self.maps = {**own, **other}
        self.lengths = {k: map_length(v)[0] for k, v in self.maps.items()}
        self.render = None
        self.path, self.height = None, height
        self.size, self.zoom = size, 1.0
        self.main_is_a = True
        self.pointer = None
        self.background = None

        self.win = QtWidgets.QMainWindow()
        self.win.setWindowTitle("Compare colour maps")
        menu = self.win.menuBar().addMenu("&File")
        for text, key, slot in [("&Open...", QtGui.QKeySequence.StandardKey.Open, self.open_dialog),
                                ("&Next image", QtCore.Qt.Key.Key_PageDown, lambda: self.step(1)),
                                ("&Previous image", QtCore.Qt.Key.Key_PageUp,
                                 lambda: self.step(-1)),
                                ("&Quit", QtGui.QKeySequence.StandardKey.Quit, self.win.close)]:
            act = QtGui.QAction(text, self.win)
            act.setShortcut(QtGui.QKeySequence(key))
            act.setShortcutContext(QtCore.Qt.ShortcutContext.ApplicationShortcut)
            act.triggered.connect(slot)
            menu.addAction(act)

        # The file browser, in a dock on the left.
        self.files = QtWidgets.QFileSystemModel()
        self.files.setRootPath("")
        self.files.setNameFilters(list(IMAGES))
        self.files.setNameFilterDisables(False)          # hide, not grey out
        self.tree = QtWidgets.QTreeView()
        self.tree.setModel(self.files)
        for col in (1, 2, 3):
            self.tree.hideColumn(col)
        self.tree.setHeaderHidden(True)
        here = Path(start).resolve().parent if start else Path.cwd()
        index = self.files.index(str(here))
        self.tree.setCurrentIndex(index)
        self.tree.expand(index)
        QtCore.QTimer.singleShot(300, lambda: self.tree.scrollTo(
            self.files.index(str(here)), QtWidgets.QAbstractItemView.ScrollHint.PositionAtTop))
        self.tree.activated.connect(self.chose_file)
        self.tree.clicked.connect(self.chose_file)
        dock = QtWidgets.QDockWidget("Images", self.win)
        dock.setWidget(self.tree)
        dock.setFeatures(QtWidgets.QDockWidget.DockWidgetFeature.DockWidgetMovable
                         | QtWidgets.QDockWidget.DockWidgetFeature.DockWidgetFloatable)
        self.win.addDockWidget(QtCore.Qt.DockWidgetArea.LeftDockWidgetArea, dock)
        self.win.resizeDocks([dock], [300], QtCore.Qt.Orientation.Horizontal)

        # Controls. The maps of cmapkit come first, then a dividing line.
        central = QtWidgets.QWidget()
        lay = QtWidgets.QVBoxLayout(central)
        bar = QtWidgets.QHBoxLayout()
        self.box_a, self.box_b = QtWidgets.QComboBox(), QtWidgets.QComboBox()
        for box in (self.box_a, self.box_b):
            for group, names in enumerate((own, other)):
                if group and own:
                    box.insertSeparator(box.count())
                for k in names:
                    box.addItem(f"{k}   (L {self.lengths[k]:.0f})", k)
        first_own = next(iter(own), None)
        self.box_a.setCurrentIndex(self.box_a.findData("viridis") if "viridis" in other else 0)
        self.box_b.setCurrentIndex(self.box_b.findData(first_own) if first_own else 0)
        self.scale_kind = QtWidgets.QComboBox()
        self.scale_kind.addItems(["sqrt", "linear", "log"])
        self.blur_mode = QtWidgets.QComboBox()
        self.blur_mode.addItems(["no blur", "blur matched to noise", "fixed blur"])
        self.blur_mode.setCurrentIndex(0)
        self.spin_t = QtWidgets.QDoubleSpinBox(minimum=0.5, maximum=50, value=3.0, singleStep=0.5)
        self.spin_s = QtWidgets.QDoubleSpinBox(minimum=0.0, maximum=10, value=1.5, singleStep=0.25)
        for text, w in [("A", self.box_a), ("B", self.box_b), ("scale", self.scale_kind),
                        ("", self.blur_mode), ("T (dE per noise sd)", self.spin_t),
                        ("blur (px)", self.spin_s)]:
            if text:
                bar.addWidget(QtWidgets.QLabel(text))
            bar.addWidget(w)
        swap = QtWidgets.QPushButton("swap A, B")
        bar.addWidget(swap)
        bar.addStretch(1)
        lay.addLayout(bar)

        # Figure: the image across the top; histogram over map for A and B.
        self.fig = fig = Figure(figsize=(15, 11), facecolor="0.15")
        self.canvas = FigureCanvasQTAgg(fig)
        self.canvas.setFocusPolicy(QtCore.Qt.FocusPolicy.StrongFocus)
        lay.addWidget(self.canvas, 1)
        self.win.setCentralWidget(central)
        self.status = self.win.statusBar()

        gs = fig.add_gridspec(3, 2, height_ratios=[5.2, 1.2, 0.16], left=0.04, right=0.99,
                              top=0.99, bottom=0.035, hspace=0.04, wspace=0.08)
        self.ax = fig.add_subplot(gs[0, :])
        self.ax.set_axis_off()
        self.main = self.ax.imshow(np.zeros((2, 2, 3), np.uint8), interpolation="antialiased")
        self.hint = self.ax.text(0.5, 0.5, "Choose an image in the browser at the left,\n"
                                 "or open one with Ctrl+O.", color="0.8", fontsize=14,
                                 ha="center", va="center", transform=self.ax.transAxes)
        self.hist = [fig.add_subplot(gs[1, c]) for c in range(2)]
        self.cbar = [fig.add_subplot(gs[2, c], sharex=self.hist[c]) for c in range(2)]
        self.marks = []

        self.lax = lax = fig.add_axes([0, 0, 0.1, 0.1])
        lax.set_axis_off()
        lax.set_xlim(0, 1)
        lax.set_ylim(1, 0)
        box = dict(facecolor="black", alpha=0.6, edgecolor="none", pad=2)
        self.loupe = lax.imshow(np.zeros((2, 2, 3), np.uint8), extent=(0, 1, 1, 0),
                                aspect="auto", interpolation="nearest", animated=True)
        self.text_a = lax.text(0.01, 0.99, "", color="white", fontsize=9, va="top",
                               transform=lax.transAxes, bbox=box, animated=True)
        self.text_b = lax.text(0.99, 0.99, "", color="white", fontsize=9, va="top", ha="right",
                               transform=lax.transAxes, bbox=box, animated=True)
        self.text_z = lax.text(0.5, 0.01, "", color="white", fontsize=8, va="bottom", ha="center",
                               transform=lax.transAxes, bbox=box, animated=True)
        self.loupe_parts = [
            self.loupe,
            lax.add_line(Line2D([0.5, 0.5], [0, 1], color="white", lw=1.5, animated=True)),
            lax.add_patch(Rectangle((0, 0), 1, 1, fill=False, ec="white", lw=2,
                                    transform=lax.transAxes, animated=True)),
            self.text_a, self.text_b, self.text_z,
        ]
        lax.set_visible(False)

        c = self.canvas
        c.mpl_connect("draw_event", self.on_draw)
        c.mpl_connect("motion_notify_event", self.on_move)
        c.mpl_connect("axes_leave_event", self.on_leave)
        c.mpl_connect("figure_leave_event", self.on_leave)
        c.mpl_connect("scroll_event", self.on_scroll)
        c.mpl_connect("key_press_event", self.on_key)
        for w in (self.box_a, self.box_b, self.blur_mode):
            w.currentIndexChanged.connect(self.refresh)
        self.scale_kind.currentIndexChanged.connect(self.rescale)
        for w in (self.spin_t, self.spin_s):
            w.valueChanged.connect(self.refresh)
        swap.clicked.connect(self.swap)

        self.win.resize(1800, 1150)
        if start:
            self.load(start)
        else:
            self.refresh()

    # Images.

    def load(self, path, quiet=False):
        """Open the image at path; True if it could be read. A file that
        cannot be read is reported in a dialog, or with quiet in the status
        bar."""
        path = Path(path)
        try:
            raw = load_raw(path, self.height)
            if raw.ndim != 2 or min(raw.shape) < 2:
                raise ValueError(f"not a two-dimensional image: shape {raw.shape}")
            if np.ptp(raw) == 0:
                raise ValueError("the image is uniform")
            render = Renderer(raw, self.scale_kind.currentText())
        except Exception as e:                 # any unreadable file
            if quiet:
                self.status.showMessage(f"Skipped {path.name}: {e}")
            else:
                self.QtWidgets.QMessageBox.warning(self.win, "Cannot open image",
                                                   f"{path.name}:\n{e}")
            return False
        self.path, self.render = path, render
        self.win.setWindowTitle(f"Compare colour maps: {path.name}")
        self.tree.setCurrentIndex(self.files.index(str(path)))
        self.hint.set_visible(False)
        self.refresh()
        return True

    def rescale(self, *_):
        if self.render is not None:
            self.render = Renderer(self.render.raw, self.scale_kind.currentText())
        self.refresh()

    def chose_file(self, index):
        if not self.files.isDir(index):
            path = Path(self.files.filePath(index))
            if path != self.path:
                self.load(path)

    def open_dialog(self):
        here = str(self.path.parent) if self.path else str(Path.cwd())
        name, _ = self.QtWidgets.QFileDialog.getOpenFileName(
            self.win, "Open image", here, f"Images ({' '.join(IMAGES)});;All files (*)")
        if name:
            self.load(name)

    def step(self, k):
        """Open the next (k = 1) or previous (k = -1) image of the directory
        of the present one that can be read."""
        if self.path is None:
            return
        pats = {p[1:] for p in IMAGES}
        files = sorted(f for f in self.path.parent.iterdir()
                       if f.is_file() and f.suffix.lower() in pats)
        if self.path not in files:
            return
        i = files.index(self.path)
        for j in range(1, len(files)):
            if self.load(files[(i + k * j) % len(files)], quiet=True):
                return

    # State.

    def chosen(self):
        return self.box_a.currentData(), self.box_b.currentData()

    def blur_for(self, name):
        mode = self.blur_mode.currentIndex()
        if mode == 0:
            return 0.0
        if mode == 2:
            return self.spin_s.value()
        if self.render.sigma0 is None:
            return 0.0
        from cmapkit.hdrmaps.noise import blur_for_length
        return blur_for_length(self.render.sigma0, self.lengths[name], self.spin_t.value())

    def refresh(self, *_):
        QtWidgets = self.QtWidgets
        if self.render is None:
            self.status.showMessage("No image.   Ctrl+O opens one; Page Down and Page Up step "
                                    "through a directory.")
            self.canvas.draw_idle()
            return
        QtWidgets.QApplication.setOverrideCursor(self.QtCore.Qt.CursorShape.WaitCursor)
        try:
            names = self.chosen()
            self.blurs = [self.blur_for(k) for k in names]
            self.rgb = [self.render.image(k, self.maps[k], s) for k, s in zip(names, self.blurs)]
            self.t = [self.render.data(s) for s in self.blurs]
            self.main.set_data(self.rgb[0 if self.main_is_a else 1])
            self.main.set_extent((-0.5, self.rgb[0].shape[1] - 0.5, self.rgb[0].shape[0] - 0.5, -0.5))
            self.ax.set_xlim(-0.5, self.rgb[0].shape[1] - 0.5)
            self.ax.set_ylim(self.rgb[0].shape[0] - 0.5, -0.5)
            self.draw_panels(names)
            shown = "A" if self.main_is_a else "B"
            sd = self.render.sigma0
            noise = (f"Noise sd {sd:.4f} of the range, so D(0) = {1 / sd:.0f}." if sd else
                     "No estimate of the noise: the matched blur is not applied.")
            h, w = self.render.raw.shape
            self.status.showMessage(
                f"{self.path}   ({w} x {h}).   Main view: {shown}.   {noise}   "
                "Keys: w swap, m main view, scroll loupe zoom, +/- loupe size, "
                "PgDn/PgUp next/previous image.")
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()
        self.canvas.draw_idle()
        self.canvas.setFocus()

    def draw_panels(self, names):
        from matplotlib.lines import Line2D
        from cmapkit.hdrmaps.noise import kernel_gain
        self.marks = []
        bins = 256
        for c, (k, s, t) in enumerate(zip(names, self.blurs, self.t)):
            lut = self.maps[k]
            h, edges = np.histogram(t[::2, ::2], bins=bins, range=(0, 1))
            mid = 0.5 * (edges[:-1] + edges[1:])
            col = lut[np.clip((mid * (len(lut) - 1) + 0.5).astype(int), 0, len(lut) - 1)]
            ax = self.hist[c]
            ax.cla()
            ax.bar(mid, np.maximum(h, 0.8), width=1 / bins, color=col, log=True, linewidth=0)
            ax.set_xlim(0, 1)
            ax.set_facecolor("0.2")
            ax.tick_params(colors="0.75", labelsize=8, labelbottom=False)
            for sp in ax.spines.values():
                sp.set_color("0.4")
            sd = self.render.sigma0
            noise = (f",   noise shown at {self.lengths[k] * sd * kernel_gain(s):.1f} dE per sd"
                     if sd else "")
            ax.set_title(f"{'AB'[c]}: {k}   length {self.lengths[k]:.0f},   blur {s:.2f} px"
                         + noise,
                         color="0.9", fontsize=9, loc="left")
            cb = self.cbar[c]
            cb.cla()
            cb.imshow(lut[None], extent=(0, 1, 0, 1), aspect="auto", interpolation="nearest")
            cb.set_yticks([])
            cb.tick_params(colors="0.75", labelsize=8)
            how = {"sqrt": "square root of the signal", "log": "logarithm of the signal",
                   "linear": "signal"}[self.render.kind]
            cb.set_xlabel(f"scaled value ({how})", color="0.75", fontsize=8)
            for a in (ax, cb):
                self.marks.append(a.add_line(Line2D([0, 0], [0, 1], transform=a.get_xaxis_transform(),
                                                    color="white", lw=1.2, animated=True)))

    def swap(self):
        a, b = self.box_a.currentIndex(), self.box_b.currentIndex()
        for box, i in ((self.box_a, b), (self.box_b, a)):
            box.blockSignals(True)
            box.setCurrentIndex(i)
            box.blockSignals(False)
        self.refresh()

    # Drawing the loupe and the marks by blitting.

    def on_draw(self, event):
        self.background = self.canvas.copy_from_bbox(self.fig.bbox)
        self.blit()

    def blit(self):
        if self.background is None:
            return
        self.canvas.restore_region(self.background)
        if self.pointer is not None:
            self.place()
            for p in self.loupe_parts:
                self.lax.draw_artist(p)
            for m in self.marks:
                m.axes.draw_artist(m)
        self.canvas.blit(self.fig.bbox)

    def place(self):
        (px, py), (x, y) = self.pointer
        n = max(8, int(round(self.size / self.zoom)))     # image pixels across
        half = n // 2
        xi, yi = int(round(x)), int(round(y))
        x0, y0 = xi - half, yi - half
        A = crop(self.rgb[0], y0, x0, n, half)
        B = crop(self.rgb[1], y0, x0 + half, n, n - half)
        self.loupe.set_data(np.concatenate([A, B], axis=1))
        self.loupe.set_interpolation("nearest" if self.zoom >= 1 else "antialiased")
        a, b = self.chosen()
        self.text_a.set_text(f"A  {a}")
        self.text_b.set_text(f"B  {b}")
        ratio = f"{self.zoom:.3g}:1" if self.zoom >= 1 else f"1:{1 / self.zoom:.3g}"
        H0, W0 = self.rgb[0].shape[:2]
        inside = 0 <= yi < H0 and 0 <= xi < W0
        vals = [float(t[yi, xi]) for t in self.t] if inside else [np.nan, np.nan]
        self.text_z.set_text(f"{ratio}   x {xi}  y {yi}   value A {vals[0]:.3f}, B {vals[1]:.3f}")
        for m, v in zip(self.marks, [vals[0], vals[0], vals[1], vals[1]]):
            m.set_xdata([v, v])
        W, H = self.fig.bbox.width, self.fig.bbox.height
        s, gap = self.size, 24
        left = px + gap if px + gap + s <= W else px - gap - s
        bottom = py - gap - s if py - gap - s >= 0 else py + gap
        left, bottom = min(max(left, 0), W - s), min(max(bottom, 0), H - s)
        self.lax.set_position([left / W, bottom / H, s / W, s / H])

    # Events.

    def on_move(self, event):
        if self.render is not None and event.inaxes is self.ax and event.xdata is not None:
            self.pointer = ((event.x, event.y), (event.xdata, event.ydata))
        else:
            self.pointer = None
        self.blit()

    def on_leave(self, event):
        self.pointer = None
        self.blit()

    def on_scroll(self, event):
        # Steps of sqrt(2) in magnification, so that 1:1, 2:1, 4:1 ... recur.
        step = 0.5 if event.button == "up" else -0.5
        self.zoom = float(2.0 ** np.clip(round(np.log2(self.zoom) + step, 1), -3, 4))
        self.blit()

    def on_key(self, event):
        if event.key == "w":
            self.swap()
        elif event.key == "m":
            self.main_is_a = not self.main_is_a
            self.refresh()
        elif event.key in ("+", "="):
            self.size = min(self.size + 80, 1600)
            self.blit()
        elif event.key == "-":
            self.size = max(self.size - 80, 160)
            self.blit()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog=__doc__.split("\n\n", 2)[2])
    parser.add_argument("image", nargs="?", default=None,
                        help="raw image to open first (16-bit TIFF or grey image)")
    parser.add_argument("--maps", action="append", default=[],
                        help="directory of lookup tables (.npy, n x 3); may be repeated")
    parser.add_argument("--height", type=int, default=None,
                        help="use only the first ROWS rows of each image (to leave out a "
                             "data bar)")
    parser.add_argument("--size", type=int, default=440, help="loupe size in screen pixels")
    args = parser.parse_args(argv)

    import matplotlib
    matplotlib.use("QtAgg")
    from matplotlib.backends.qt_compat import QtWidgets
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    viewer = Viewer(load_maps(args.maps), start=args.image, height=args.height, size=args.size)
    viewer.win.show()
    app.exec()


if __name__ == "__main__":
    main()
