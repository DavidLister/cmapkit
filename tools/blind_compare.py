"""Blind comparison of colour maps by preference, two at a time.

Usage:

    python tools/blind_compare.py IMAGE_OR_DIR [...] --candidates A,B,C[,...]
                                  [--log FILE] [--trials N] [--crop PIXELS]
                                  [--scale sqrt|linear|log] [--height ROWS]
                                  [--maps DIR] [--seed N] [--peek]
    python tools/blind_compare.py --tally [--log FILE]

Each trial shows one image through two of the candidate maps, side by side
and without names. The image is drawn at random from those given (a
directory stands for the images in it), the pair of maps is drawn at random
from the pairs shown least often so far, and the side of each map is drawn
at random. The observer chooses the left image, the right image, or neither,
and the choice is added to the log, a CSV file, at once. The names of the
maps appear only in the tally.

A candidate is named as in tools/compare_images.py: a map shipped with
cmapkit (path10), an experimental map of docs/data/absolute_maps.json
(heatA-n; the suffix " (exp.)" of the viewer may be left off), a map of
matplotlib named in that tool's BUILTIN list or any other matplotlib name
(cividis), or a lookup table in a directory given with --maps.

With --crop N each trial shows a region of N by N image pixels, placed at
random and the same for both maps, pixel for pixel if it fits the pane;
otherwise the whole image is fitted to the window. An image fitted to the
window is resampled after the map has been applied, which averages
neighbouring colours and hides fine alternations of colour in a map; --crop,
with a region smaller than half the window, is to be preferred where those
are in question. The images are scaled as in the viewer (square root by
default), and every table is brought to 1024 entries, so that a map of 256
entries is not known by its steps.

The names of the maps are shown only when the session is finished, since the
tally of a session in progress would name the pair just seen; --peek allows
the tally at any time. An observer who knows the maps may still recognise
them: the comparison is blind as to labels only. A choice is accepted once
the pair has been shown for 0.4 s, and a key held down is not repeated.

The log has one row per trial: time, image, left, right, choice (left,
right or none), chosen, rejected, seconds (from the display of the pair to
the choice), scale, crop, crop_x, crop_y. Rows are appended, so that
sessions accumulate in one file; --tally prints the tally of a log without
opening a window.

The tally gives, for each map, the trials it was shown in, its wins, losses
and trials without preference, the share of wins among the decided trials
with its Wilson interval (95 %), and its strength in the model of Bradley
and Terry (1952), in which map i is preferred to map j with probability
p_i / (p_i + p_j). The strengths are fitted with a trial without preference
counted as half a win for each map, and with one imagined trial of each map
against a map of mean strength, half won, so that a map that has won or
lost every trial has a finite strength; they are scaled to a geometric mean
of 1. The shares of wins compare maps fairly only if each was shown against
the same opponents equally often, which the choice of pairs brings about in
a long session; the strengths allow for unequal opponents. The log may hold
several sessions; if their candidates do not overlap, the strengths of the
two sets are not comparable.

Few trials say little. The tally therefore gives the ratio of the greatest
strength to the least together with the values that this ratio takes by
chance: its median and 90th percentile over simulated sessions with the same
pairs in which each choice is made by the toss of a coin. A ratio within
that range is no evidence of a preference. The intervals of the shares are
one for each map and are not corrected for their number. A question between
two maps is best put in a session with those two alone: of 40 decided
trials 27 for one map, or of 60 trials 39, are significant at 5 per cent
(two-sided).

Keys:

    Left arrow, 1 or f     prefer the left image
    Right arrow, 2 or j    prefer the right image
    Space, 0 or n          no preference
    u                      take back the last choice of this session (its row
                           is removed; the pair is not shown again)
    t                      show the tally (with --peek), or the number of trials
    q or Escape            finish: show the tally and quit
"""

import argparse
import csv
import itertools
import math
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

FIELDS = ["time", "image", "left", "right", "choice", "chosen", "rejected", "seconds",
          "scale", "crop", "crop_x", "crop_y"]
SUFFIX = " (exp.)"


# The log and the tally.

def read_log(path):
    """The rows of a log as dicts; an empty list if there is no file."""
    path = Path(path)
    if not path.exists():
        return []
    with path.open(newline="") as f:
        return [r for r in csv.DictReader(f) if r.get("choice") in ("left", "right", "none")]


def append_row(path, row):
    path = Path(path)
    new = not path.exists() or path.stat().st_size == 0
    if not new:
        with path.open(newline="") as f:
            if next(csv.reader(f), None) != FIELDS:
                raise SystemExit(f"{path} is not a log of this tool (its columns differ); "
                                 "another file is to be named with --log.")
    with path.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)


def drop_last_row(path):
    """Remove the last row of the log; True if there was one."""
    path = Path(path)
    if not path.exists():
        return False
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return False
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows[:-1])
    return True


def wilson(wins, n, z=1.96):
    """The Wilson interval (low, high) for a share of `wins` in n trials."""
    if n == 0:
        return 0.0, 1.0
    p = wins / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def bradley_terry(names, wins, prior=0.5, iters=500):
    """Strengths p (dict name -> p, geometric mean 1) of the model of
    Bradley and Terry from wins[i][j], the number of times names[i] was
    preferred to names[j] (halves allowed). Each map is given `prior` wins
    and `prior` losses against an imagined map of strength 1. The iteration
    is that of Zermelo (1929), as given by Hunter (2004)."""
    w = np.asarray(wins, float)
    n = len(names)
    p = np.ones(n)
    total = w.sum(1) + prior
    games = w + w.T
    for _ in range(iters):
        denom = (games / (p[:, None] + p[None])).sum(1) + 2 * prior / (p + 1.0)
        new = total / np.maximum(denom, 1e-12)
        if np.allclose(new, p, rtol=1e-10, atol=0):
            p = new
            break
        p = new
    p = p / np.exp(np.log(p).mean()) if n else p
    return dict(zip(names, p.tolist()))


def tally(rows):
    """The tally of the rows of a log: (names, table, wins), in which table
    is a list of dicts (map, shown, wins, losses, none, share, low, high,
    strength), strongest first, and wins[i][j] counts the preferences of
    names[i] over names[j], a trial without preference adding a half each
    way."""
    names = sorted({r[k] for r in rows for k in ("left", "right")})
    index = {n: i for i, n in enumerate(names)}
    w = np.zeros((len(names), len(names)))
    count = {n: dict(shown=0, wins=0, losses=0, none=0) for n in names}
    for r in rows:
        a, b = r["left"], r["right"]
        count[a]["shown"] += 1
        count[b]["shown"] += 1
        if r["choice"] == "none":
            count[a]["none"] += 1
            count[b]["none"] += 1
            w[index[a], index[b]] += 0.5
            w[index[b], index[a]] += 0.5
        else:
            win, lose = (a, b) if r["choice"] == "left" else (b, a)
            count[win]["wins"] += 1
            count[lose]["losses"] += 1
            w[index[win], index[lose]] += 1
    strength = bradley_terry(names, w)
    table = []
    for n in names:
        c = count[n]
        decided = c["wins"] + c["losses"]
        low, high = wilson(c["wins"], decided)
        table.append(dict(map=n, **c, share=c["wins"] / decided if decided else float("nan"),
                          low=low, high=high, strength=strength[n]))
    table.sort(key=lambda t: -t["strength"])
    return names, table, w


def chance_ratio(rows, sessions=300, seed=0):
    """The ratio of the greatest Bradley-Terry strength to the least in
    sessions with the pairs of `rows` and every choice made at random:
    (median, 90th percentile) over `sessions` simulated sessions."""
    rng = np.random.default_rng(seed)
    names = sorted({r[k] for r in rows for k in ("left", "right")})
    index = {n: i for i, n in enumerate(names)}
    a = np.array([index[r["left"]] for r in rows])
    b = np.array([index[r["right"]] for r in rows])
    ratios = []
    for _ in range(sessions):
        first = rng.random(len(rows)) < 0.5
        w = np.zeros((len(names), len(names)))
        np.add.at(w, (np.where(first, a, b), np.where(first, b, a)), 1.0)
        p = np.array(list(bradley_terry(names, w, iters=200).values()))
        ratios.append(p.max() / p.min())
    return float(np.median(ratios)), float(np.percentile(ratios, 90))


def format_tally(rows):
    """The tally as text: the table of `tally`, the count of each pair, and
    the share of choices of the left image."""
    if not rows:
        return "No trials are recorded."
    names, table, w = tally(rows)
    width = max(len(n) for n in names + ["map"])
    lines = [f"{len(rows)} trials.", "",
             f"{'map':<{width}}  shown  wins  losses  none  share of wins (95 %)   strength"]
    for t in table:
        share = ("     -              " if math.isnan(t["share"]) else
                 f"{t['share']:5.2f} ({t['low']:.2f} to {t['high']:.2f})")
        lines.append(f"{t['map']:<{width}}  {t['shown']:5d}  {t['wins']:4d}  {t['losses']:6d}  "
                     f"{t['none']:4d}  {share}   {t['strength']:8.2f}")
    if len(names) > 1:
        ratio = table[0]["strength"] / table[-1]["strength"]
        mid, high = chance_ratio(rows)
        lines += ["", f"Greatest strength over least: {ratio:.1f}.   With these pairs and "
                      f"choices made at random: median {mid:.1f}, 90th percentile {high:.1f}."]
    lines += ["", "Pairs (preferences for the first, for the second, none):"]
    index = {n: i for i, n in enumerate(names)}
    for a, b in itertools.combinations(names, 2):
        both = [r for r in rows if {r["left"], r["right"]} == {a, b}]
        if both:
            none = sum(r["choice"] == "none" for r in both)
            wa = int(round(w[index[a], index[b]] - 0.5 * none))
            wb = int(round(w[index[b], index[a]] - 0.5 * none))
            lines.append(f"  {a}  against  {b}:  {wa}, {wb}, {none}")
    decided = [r for r in rows if r["choice"] != "none"]
    if decided:
        left = sum(r["choice"] == "left" for r in decided)
        lo, hi = wilson(left, len(decided))
        lines += ["", f"The left image was chosen in {left} of {len(decided)} decided trials "
                      f"({left / len(decided):.2f}; 95 % interval {lo:.2f} to {hi:.2f})."]
    return "\n".join(lines)


# The choice of trials.

def next_pair(names, rows, rng):
    """Two of `names`, as (left, right): a pair drawn at random from those
    shown least often in `rows`, with the sides drawn at random."""
    shown = {frozenset(p): 0 for p in itertools.combinations(names, 2)}
    for r in rows:
        key = frozenset((r["left"], r["right"]))
        if key in shown:
            shown[key] += 1
    least = min(shown.values())
    pairs = sorted(tuple(sorted(p)) for p, c in shown.items() if c == least)
    a, b = pairs[rng.integers(len(pairs))]
    return (a, b) if rng.random() < 0.5 else (b, a)


def find_images(paths):
    from compare_images import IMAGES
    suffixes = {p[1:] for p in IMAGES}
    out = []
    for p in map(Path, paths):
        if p.is_dir():
            out += sorted(f for f in p.iterdir() if f.is_file() and f.suffix.lower() in suffixes)
        else:
            out.append(p)
    return out


def resolve(candidates, maps):
    """Tables for the candidate names: dict name -> table. A name is looked
    up as given, then with the suffix of the experimental maps, then in
    matplotlib."""
    out = {}
    for name in candidates:
        if name in maps:
            out[name] = maps[name]
        elif name + SUFFIX in maps:
            out[name] = maps[name + SUFFIX]
        else:
            import matplotlib
            try:
                cm = matplotlib.colormaps[name]
            except KeyError:
                known = ", ".join(k.removesuffix(SUFFIX) for k in maps)
                raise SystemExit(f"Unknown map {name!r}. Known: {known}, and the maps of "
                                 "matplotlib.") from None
            n = cm.N if hasattr(cm, "colors") else 1024
            out[name] = cm(np.linspace(0, 1, n))[:, :3].astype(np.float32)
    if len(out) < 2:
        raise SystemExit("At least two different candidate maps are needed.")
    return {k: _resampled(v) for k, v in out.items()}


def _resampled(lut, n=1024):
    """The table at n entries, by linear interpolation, so that tables of
    different sizes show no difference of quantisation."""
    lut = np.asarray(lut, np.float32)
    if len(lut) == n:
        return lut
    s = np.linspace(0, len(lut) - 1, n)
    return np.stack([np.interp(s, np.arange(len(lut)), lut[:, c]) for c in range(3)],
                    -1).astype(np.float32)


# The window.

class Blind:
    def __init__(self, images, tables, log, trials=None, crop=None, scale="sqrt", height=None,
                 seed=None, peek=False):
        from matplotlib.backends.qt_compat import QtCore, QtGui, QtWidgets
        self.QtCore, self.QtGui, self.QtWidgets = QtCore, QtGui, QtWidgets
        self.images, self.tables, self.log = list(images), tables, Path(log)
        self.trials, self.crop, self.scale, self.height = trials, crop, scale, height
        self.peek = peek
        self.rng = np.random.default_rng(seed)
        self.names = list(tables)
        self.done = 0
        self.renderers = {}
        self.current = None

        self.win = win = QtWidgets.QMainWindow()
        win.setWindowTitle("Blind comparison of colour maps")
        central = QtWidgets.QWidget()
        central.setStyleSheet("background-color: #262626; color: #dddddd;")
        lay = QtWidgets.QVBoxLayout(central)
        row = QtWidgets.QHBoxLayout()
        self.panes = []
        for _ in range(2):
            pane = QtWidgets.QLabel()
            pane.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            pane.setMinimumSize(200, 200)
            pane.setSizePolicy(QtWidgets.QSizePolicy.Policy.Ignored,
                               QtWidgets.QSizePolicy.Policy.Ignored)
            row.addWidget(pane, 1)
            self.panes.append(pane)
        lay.addLayout(row, 1)
        buttons = QtWidgets.QHBoxLayout()
        style = "QPushButton { background-color: #444444; color: #eeeeee; padding: 8px 18px; }"
        for text, slot in [("Left  (←, 1, f)", lambda: self.choose("left")),
                           ("No preference  (space, 0, n)", lambda: self.choose("none")),
                           ("Right  (→, 2, j)", lambda: self.choose("right"))]:
            b = QtWidgets.QPushButton(text)
            b.setStyleSheet(style)
            b.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
            b.clicked.connect(slot)
            buttons.addWidget(b, 1)
        lay.addLayout(buttons)
        extra = QtWidgets.QHBoxLayout()
        self.note = QtWidgets.QLabel("")
        extra.addWidget(self.note, 1)
        for text, slot in [("Take back  (u)", self.undo), ("Tally  (t)", self.show_tally),
                           ("Finish  (q)", self.finish)]:
            b = QtWidgets.QPushButton(text)
            b.setStyleSheet(style)
            b.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
            b.clicked.connect(slot)
            extra.addWidget(b)
        lay.addLayout(extra)
        win.setCentralWidget(central)
        win.resize(1700, 950)

        K = QtCore.Qt.Key
        keys = {K.Key_Left: "left", K.Key_1: "left", K.Key_F: "left",
                K.Key_Right: "right", K.Key_2: "right", K.Key_J: "right",
                K.Key_Space: "none", K.Key_0: "none", K.Key_N: "none"}
        outer = self

        class Filter(QtCore.QObject):
            def eventFilter(self, obj, event):
                if event.type() == QtCore.QEvent.Type.KeyPress and outer.win.isActiveWindow():
                    if event.isAutoRepeat():
                        return True
                    key = event.key()
                    if key in keys:
                        outer.choose(keys[key])
                    elif key == K.Key_U:
                        outer.undo()
                    elif key == K.Key_T:
                        outer.show_tally()
                    elif key in (K.Key_Q, K.Key_Escape):
                        outer.finish()
                    else:
                        return False
                    return True
                if event.type() == QtCore.QEvent.Type.Resize and obj is outer.win:
                    QtCore.QTimer.singleShot(0, outer.show_pixmaps)
                return False

        self.filter = Filter()
        win.installEventFilter(self.filter)
        self.next_trial()

    # Trials.

    def renderer(self, path):
        from compare_images import Renderer, load_raw
        if path not in self.renderers:
            raw = load_raw(path, self.height)
            if raw.ndim != 2 or min(raw.shape) < 2 or np.ptp(raw) == 0:
                raise ValueError("not a two-dimensional image with some variation")
            if len(self.renderers) >= 4:             # keep memory bounded
                self.renderers.pop(next(iter(self.renderers)))
            self.renderers[path] = Renderer(raw, self.scale)
        return self.renderers[path]

    def next_trial(self):
        if self.trials is not None and self.done >= self.trials:
            self.finish()
            return
        left, right = next_pair(self.names, read_log(self.log), self.rng)
        render = None
        while self.images and render is None:
            path = self.images[self.rng.integers(len(self.images))]
            try:
                render = self.renderer(path)
            except Exception as e:               # an unreadable file is left out
                print(f"left out {path}: {e}", file=sys.stderr)
                self.images.remove(path)
        if render is None:
            print("None of the images could be read.", file=sys.stderr)
            if self.current is None and self.done == 0:
                raise SystemExit(1)
            self.finish()
            return
        h, w = render.raw.shape
        if self.crop:
            n = self.crop
            x0 = int(self.rng.integers(max(w - n, 0) + 1))
            y0 = int(self.rng.integers(max(h - n, 0) + 1))
            box = (y0, x0, min(n, h), min(n, w))
        else:
            box = (0, 0, h, w)
        y0, x0, hh, ww = box
        rgb = [np.ascontiguousarray(render.image(k, self.tables[k], 0.0)[y0:y0 + hh, x0:x0 + ww])
               for k in (left, right)]
        self.current = dict(image=path, left=left, right=right, box=box, rgb=rgb,
                            shown=time.monotonic())
        self.show_pixmaps()
        total = "" if self.trials is None else f" of {self.trials}"
        self.note.setText(f"Trial {self.done + 1}{total}.   Which image is preferred?")

    def show_pixmaps(self):
        if self.current is None:
            return
        QtGui, Qt = self.QtGui, self.QtCore.Qt
        for pane, a in zip(self.panes, self.current["rgb"]):
            h, w = a.shape[:2]
            image = QtGui.QImage(a.data, w, h, 3 * w, QtGui.QImage.Format.Format_RGB888)
            pix = QtGui.QPixmap.fromImage(image)
            size = pane.size()
            if w > size.width() or h > size.height() or not self.crop:
                pix = pix.scaled(size, Qt.AspectRatioMode.KeepAspectRatio,
                                 Qt.TransformationMode.SmoothTransformation)
            pane.setPixmap(pix)

    def choose(self, choice, least=0.4):
        c = self.current
        if c is None or time.monotonic() - c["shown"] < least:
            return
        chosen = {"left": c["left"], "right": c["right"], "none": ""}[choice]
        rejected = {"left": c["right"], "right": c["left"], "none": ""}[choice]
        y0, x0, _, _ = c["box"]
        append_row(self.log, dict(
            time=datetime.now().isoformat(timespec="seconds"), image=str(c["image"]),
            left=c["left"], right=c["right"], choice=choice, chosen=chosen, rejected=rejected,
            seconds=f"{time.monotonic() - c['shown']:.1f}", scale=self.scale,
            crop=self.crop or "", crop_x=x0 if self.crop else "", crop_y=y0 if self.crop else ""))
        self.done += 1
        self.next_trial()

    def undo(self):
        if self.done > 0 and drop_last_row(self.log):
            self.done -= 1
            self.note.setText(f"The last choice was taken back.   Trial {self.done + 1}.")

    def show_tally(self, final=False):
        QtWidgets, QtGui = self.QtWidgets, self.QtGui
        if not (final or self.peek):
            self.note.setText(f"{len(read_log(self.log))} trials are recorded in the log, "
                              f"{self.done} in this session.   The tally is shown at the end.")
            return
        box = QtWidgets.QDialog(self.win)
        box.setWindowTitle("Tally")
        lay = QtWidgets.QVBoxLayout(box)
        text = QtWidgets.QPlainTextEdit(format_tally(read_log(self.log)) + f"\n\nLog: {self.log}")
        text.setReadOnly(True)
        text.setFont(QtGui.QFontDatabase.systemFont(QtGui.QFontDatabase.SystemFont.FixedFont))
        lay.addWidget(text)
        close = QtWidgets.QPushButton("Close")
        close.clicked.connect(box.accept)
        lay.addWidget(close)
        box.resize(900, 520)
        self.tally_box = box
        box.exec()

    def finish(self):
        if self.current is None:
            return
        self.current = None
        for pane in self.panes:
            pane.clear()
        self.note.setText("Finished.")
        print(format_tally(read_log(self.log)))
        print(f"\nLog: {self.log}")
        self.show_tally(final=True)
        self.win.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog=__doc__.split("\n\n", 2)[2])
    parser.add_argument("images", nargs="*", help="images, or directories of images")
    parser.add_argument("--candidates", default=None,
                        help="names of the maps to compare, separated by commas")
    parser.add_argument("--log", default="blind_compare.csv",
                        help="CSV file to which the choices are appended "
                             "(default: blind_compare.csv in the present directory)")
    parser.add_argument("--trials", type=int, default=None,
                        help="finish after this many trials (default: until q)")
    parser.add_argument("--crop", type=int, default=None,
                        help="show a random region of this many pixels square at full scale")
    parser.add_argument("--scale", choices=["sqrt", "linear", "log"], default="sqrt")
    parser.add_argument("--height", type=int, default=None,
                        help="use only the first ROWS rows of each image")
    parser.add_argument("--maps", action="append", default=[],
                        help="directory of lookup tables (.npy, n x 3); may be repeated")
    parser.add_argument("--seed", type=int, default=None, help="seed of the random choices")
    parser.add_argument("--peek", action="store_true",
                        help="allow the tally, which names the maps, during the session")
    parser.add_argument("--tally", action="store_true",
                        help="print the tally of the log and exit")
    args = parser.parse_args(argv)

    if args.tally:
        print(format_tally(read_log(args.log)))
        return
    if not args.images or not args.candidates:
        parser.error("images and --candidates are needed (or --tally)")
    images = find_images(args.images)
    if not images:
        raise SystemExit("No images were found.")

    import matplotlib
    matplotlib.use("QtAgg")
    from matplotlib.backends.qt_compat import QtWidgets
    from compare_images import load_maps
    own, other = load_maps(args.maps)
    names = list(dict.fromkeys(n.strip() for n in args.candidates.split(",") if n.strip()))
    tables = resolve(names, {**own, **other})
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    blind = Blind(images, tables, args.log, trials=args.trials, crop=args.crop, scale=args.scale,
                  height=args.height, seed=args.seed, peek=args.peek)
    blind.win.show()
    app.exec()


if __name__ == "__main__":
    main()
