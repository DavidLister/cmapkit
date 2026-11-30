"""Draw the figures of hdrmaps in docs/img.

Usage:

    python tools/hdrmaps_figures.py [--out DIR]

hdrmaps_gallery.png shows every shipped map as a colour bar in normal
vision, grouped by family (cmapkit.hdrmaps.names), with its length L in
normal vision. hdrmaps_abs.png shows the absolute maps beside references,
as hdrmaps.png shows the hdr maps, and hdrmaps_order.png the order maps
beside coolwarm and bwr, each beside its path in the plane of L* and the
heat index.

hdrmaps.png draws each map 1024 pixels long, one pixel per entry of the
tables that hdrmaps.colormap gives; hdrmaps_ripple.png draws it 2048 long.

hdrmaps.png shows the shipped maps and three references as colour bars,
each as a group of four: normal vision and simulated protan, deutan and
tritan vision (Machado et al. 2009, at full severity). In both figures the
maps of cmapkit are labelled in bold.

hdrmaps_ripple.png shows, for each map, a band in which the data rise
steadily from left to right and carry a sine of constant amplitude, 0.01 of
the range. The band is divided into ten strips in which the period of the
sine halves from 1024 pixels at the top to 2 at the bottom; the sines are
in cosine phase, so that the last alternates between its greatest and least
values from pixel to pixel. In the lower half of each strip but the last,
the sine of the strip fades out as that of the next strip fades in, so that
one strip passes into the next without an edge. The colour difference by
which the map shows the sine at a point is its speed there times the
amplitude (docs/hdrmaps.md, section 4), so a uniform map shows the sine
equally plainly across the band, and the strength of the sine at one place
against another is the ratio of the map's speeds there. A long map shows
the sine more plainly than a short one throughout. The eye is most
sensitive to the sine at the middle periods. In the strips of shortest
period it averages the sine away, as it averages the noise of an image, and
sees the mean colour; in those of longest period the sine is a slow change
that it hardly notices. The periods at which this happens depend on the
display and the viewing distance. The figure is drawn one image pixel to
one screen pixel and should be viewed at full size.
"""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cmapkit.hdrmaps import names, path_map  # noqa: E402
from cmapkit.space import Observer, linear_to_srgb, srgb_to_linear  # noqa: E402

MAPS = ["hdr-10", "hdr-20", "grey", "cividis", "viridis", "turbo"]
ABS_MAPS = ["abs", "abs-20", "abs-10", "grey", "cividis", "viridis"]
OWN = tuple(names())             # the maps of cmapkit, labelled in bold
OBSERVERS = ["normal", "protan", "deutan", "tritan"]

WIDTH = 1024                     # pixels across a map: one per entry of hdrmaps.colormap
RIPPLE_WIDTH = 2048              # pixels across a band of the ripple figure
AMPLITUDE = 0.01                 # of the data range, so that one sine spans 0.02
PERIODS = tuple(2 ** k for k in range(10, 0, -1))  # 1024 to 2 pixels, one strip each


def lut(name, n=WIDTH):
    """n colours of the map at equal steps. matplotlib's tables hold 256
    entries; they are interpolated linearly, so that no map is drawn in
    steps of several pixels."""
    if name in names():
        return path_map(name)(np.linspace(0, 1, n))
    import matplotlib
    cmap = matplotlib.colormaps["gray" if name == "grey" else name]
    table = cmap(np.linspace(0, 1, cmap.N))[:, :3]
    s = np.linspace(0, cmap.N - 1, n)
    return np.stack([np.interp(s, np.arange(cmap.N), table[:, k]) for k in range(3)], -1)


def simulate(rgb, kind):
    if kind == "normal":
        return rgb
    lin = srgb_to_linear(np.clip(rgb, 0, 1)) @ Observer(kind).matrix().T
    return linear_to_srgb(np.clip(lin, 0, 1))


def ripple_data(width, height, amplitude=AMPLITUDE, periods=PERIODS):
    """Data in [0, 1]: a ramp across the width with a sine of constant
    amplitude along it, in strips of shorter period down the height. In the
    lower half of each strip but the last, the sine of the strip fades
    linearly to 0 and that of the next strip rises from 0 to `amplitude`,
    so that the bottom row of a strip is the top row of the next."""
    x = np.arange(width)[None]
    ramp = 2 * amplitude + (1 - 4 * amplitude) * x / (width - 1)
    rows = np.arange(height)
    k = rows * len(periods) // height                  # strip of each row
    start = -(-np.arange(len(periods)) * height // len(periods))  # first row of each
    end = np.append(start[1:], height)
    h = (end - start)[k]
    pos = (rows - start[k] + 1) / h                    # (0, 1] down the strip
    rise = np.clip(2 * pos - 1, 0, 1)
    rise[k == len(periods) - 1] = 0
    p = np.asarray(periods, float)
    nxt = p[np.minimum(k + 1, len(p) - 1)]
    sine = (1 - rise)[:, None] * np.cos(2 * np.pi * x / p[k][:, None])
    added = rise[:, None] * np.cos(2 * np.pi * x / nxt[:, None])
    return ramp + amplitude * (sine + added)


def _pixel_figure(width, height):
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(width / 100, height / 100), dpi=100)
    fig.patch.set_facecolor("white")
    return fig


def _axes(fig, x, y, w, h, W, H):
    """Axes at pixel position (x, y from the top left), size (w, h)."""
    ax = fig.add_axes([x / W, 1 - (y + h) / H, w / W, h / H])
    ax.set_axis_off()
    return ax


def ripple_figure(path, width=RIPPLE_WIDTH, band=200, gap=14, label=90):
    W = label + width + 10
    H = gap + len(MAPS) * (band + gap)
    fig = _pixel_figure(W, H)
    t = ripple_data(width, band)
    for k, name in enumerate(MAPS):
        table = lut(name, width)
        idx = np.clip(np.round(t * (len(table) - 1)), 0, len(table) - 1).astype(int)
        y = gap + k * (band + gap)
        ax = _axes(fig, label, y, width, band, W, H)
        ax.imshow(table[idx], interpolation="nearest", aspect="auto")
        fig.text((label - 10) / W, 1 - (y + band / 2) / H, name, ha="right", va="center",
                 fontsize=11, fontweight="bold" if name in OWN else "normal")
    fig.savefig(path, dpi=100)


def bars_figure(path, maps=None, width=WIDTH, height=24, gap=18, label=150):
    """For each map, a group of four bars: normal vision, then simulated
    protan, deutan and tritan vision."""
    names = maps or [m for m in MAPS if m != "grey"]
    W = label + width + 10
    group = len(OBSERVERS) * height
    H = gap + len(names) * (group + gap)
    fig = _pixel_figure(W, H)
    for r, name in enumerate(names):
        y0 = gap + r * (group + gap)
        table = lut(name, width)
        fig.text(6 / W, 1 - (y0 + group / 2) / H, name, ha="left", va="center", fontsize=12,
                 fontweight="bold" if name in OWN else "normal")
        for c, kind in enumerate(OBSERVERS):
            y = y0 + c * height
            ax = _axes(fig, label, y, width, height, W, H)
            ax.imshow(simulate(table, kind)[None], interpolation="nearest", aspect="auto")
            fig.text((label - 6) / W, 1 - (y + height / 2) / H, kind, ha="right",
                     va="center", fontsize=9, color="#555555")
    fig.savefig(path, dpi=100)


GALLERY = [[("neo", "Neo: common maps lengthened"),
            ("absolute", "Absolute: values readable from the colour")],
           [("order", "Order: colours that show which value is higher"),
            ("hdr", "HDR: paths through a large MCCP palette")]]


def gallery_figure(path, width=560, height=22, gap=7, label=170, head=34, column_gap=40):
    """Every shipped map as a bar in normal vision, by family, in two columns,
    with its length in normal vision."""
    def rows(column):
        return sum(head + len(names(f)) * (height + gap) for f, _ in column)
    W = 2 * (label + width) + column_gap
    H = max(rows(c) for c in GALLERY) + 10
    fig = _pixel_figure(W, H)
    for c, column in enumerate(GALLERY):
        x, y = c * (label + width + column_gap), 0
        for family, title in column:
            fig.text((x + 2) / W, 1 - (y + head - 9) / H, title, ha="left", va="baseline",
                     fontsize=12, color="#222222")
            y += head
            for name in names(family):
                ax = _axes(fig, x + label, y, width, height, W, H)
                ax.imshow(lut(name, width)[None], interpolation="nearest", aspect="auto")
                fig.text((x + label - 8) / W, 1 - (y + height / 2) / H,
                         f"{name} (L={path_map(name).length:.0f})", ha="right",
                         va="center", fontsize=10, fontweight="bold", color="#222222")
                y += height + gap
    fig.savefig(path, dpi=100)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=str(Path(__file__).resolve().parents[1] / "docs/img"))
    args = ap.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    out = Path(args.out)
    gallery_figure(out / "hdrmaps_gallery.png")
    bars_figure(out / "hdrmaps.png")
    bars_figure(out / "hdrmaps_abs.png", ABS_MAPS)
    import absolute_maps as am
    am.order_figure(out / "hdrmaps_order.png", ["heatB", "heatB-n", "warm", "warm-band",
                                                "warm20-n", "coolwarm", "bwr"])
    ripple_figure(out / "hdrmaps_ripple.png")
    print("wrote the figures of hdrmaps in", out)


if __name__ == "__main__":
    main()
