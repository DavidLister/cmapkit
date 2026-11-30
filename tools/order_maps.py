"""Trials, tables and figures of docs/order-maps.md.

Usage:

    python tools/order_maps.py trials [GROUP ...] [--seconds S]
    python tools/order_maps.py show [GROUP ...]
    python tools/order_maps.py table
    python tools/order_maps.py turns
    python tools/order_maps.py cues
    python tools/order_maps.py figures [--out DIR]

The maps of the note are recipes of tools/absolute_maps.py and are built by
its `build` command. This tool repeats the trials from which the recipes
were chosen and draws the figures of the note.

trials lengthens each start of the named groups of TRIALS (all of them if
none is named) under its settings, in parallel, and stores the measures of
each result in docs/data/order_trials.json; a trial is cut off after
--seconds (default 300, and 600 for the group `two`). The groups are

    warm      warmth alone: lightness free, held in a band, or rising to a peak
    family    the neighbourhood of heatA-n
    rate      heatA-n at several rates of rise of the heat index
    normal    order for normal vision alone, uniform steps for every observer
    two       maps of two scales: lightness rising over a span of steps
    observers the heat index rising for some observers and for all, from heatA
    turn      the turn at each point limited to 30, 45 or 60 degrees

and take from a few minutes to half an hour each on 24 cores.

show prints the stored results. table prints the table of section 8 of the
note, turns that of section 5.1 (the turns of each polyline and its
effective length), and cues that of section 7.2 (contrast against a
background, and chroma).

figures draws, in docs/img, order_maps_warm.png, order_maps_family.png and
order_maps_other.png (colour bars beside the path in the plane of L* and
the heat index, as tools/absolute_maps.py draws them), order_maps_rate.png
(length and effective length against the change of the heat index, from
the stored trials) and order_maps_ripple.png (a ramp with a ripple, shown
through some of the maps).
"""

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import absolute_maps as am  # noqa: E402
from cmapkit.hdrmaps import readable  # noqa: E402
from cmapkit.hdrmaps.measure import OBSERVERS, assess  # noqa: E402
from cmapkit.hdrmaps.paths import PathMap  # noqa: E402

STORE = ROOT / "docs/data/order_trials.json"
N = ("normal",)
ALL = ("normal", "protan", "deutan", "tritan")
BASE = dict(warmth=0.01, warm_kinds=N)            # the settings of heatA-n


def _trials():
    """The groups of trials: dict group -> list of (label, start, stages,
    settings over absolute_maps.COMMON). Starts are those of
    absolute_maps.start_of."""
    g = {k: [] for k in ("warm", "family", "rate", "normal", "two", "observers", "turn")}

    def add(group, label, start, stages, **settings):
        g[group].append((f"{group}/{label}", start, stages, settings))

    # Warmth alone. The starts run from blue to red: three diverging maps
    # of matplotlib, two arcs of constant lightness (through purple, and
    # through green and yellow), and polylines whose lightness rises and
    # falls in other ways.
    starts = {"coolwarm": "mpl:coolwarm", "bwr": "mpl:bwr", "RdYlBu": "mpl:RdYlBu_r",
              "arcP": dict(turns=0.35, chroma=0.7, hue=260, low=0.5, high=0.5),
              "arcG": dict(turns=-0.6, chroma=0.7, hue=260, low=0.5, high=0.5),
              "seismic": "mpl:seismic", "berlin": "mpl:berlin", "vanimo": "mpl:vanimo",
              "managua": "mpl:managua!",
              "P1": [[0.0, 0.9, 0.9], [0.1, 0.3, 0.9], [0.5, 0.2, 0.6], [0.9, 0.1, 0.2]],
              "P2": [[0, 0.05, 0.3], [0.1, 0.3, 0.9], [0.8, 0.75, 0.9], [1, 0.6, 0.6],
                     [0.9, 0.1, 0.1], [0.4, 0, 0]],
              "P3": [[0.7, 1, 1], [0.1, 0.3, 0.9], [0.15, 0.1, 0.2], [0.8, 0.1, 0.1],
                     [1, 0.8, 0.5]]}
    for name, st in starts.items():
        for who, kinds in (("n", N), ("all", ALL)):
            add("warm", f"free/{name}/{who}", st, [40], rise=None, warmth=0.005, warm_kinds=kinds)
            if name in ("coolwarm", "bwr", "RdYlBu", "arcP", "arcG"):
                add("warm", f"free-w0.02/{name}/{who}", st, [40], rise=None, warmth=0.02,
                    warm_kinds=kinds)
                add("warm", f"band10/{name}/{who}", st, [40], rise=None, warmth=0.01,
                    warm_kinds=kinds, j_range=(55, 65))
                add("warm", f"peak/{name}/{who}", st, [40], rise=0.05, peak=0.5, warmth=0.01,
                    warm_kinds=kinds)
                add("warm", f"tol20/{name}/{who}", st, [60], rise=None, warmth=0.01,
                    warm_kinds=kinds, tolerance=20.0)
            if name in ("coolwarm", "bwr", "RdYlBu"):
                add("warm", f"band6/{name}/{who}", st, [40], rise=None, warmth=0.01,
                    warm_kinds=kinds, j_range=(57, 63))
                add("warm", f"band2/{name}/{who}", st, [40], rise=None, warmth=0.01,
                    warm_kinds=kinds, j_range=(59, 61))

    # The neighbourhood of heatA-n: one setting changed at a time.
    for st in ("plasma", "inferno", "viridis", "magma", "hot", "turbo"):
        add("family", f"start-{st}", f"mpl:{st}", [40], **BASE)
    for k, h in enumerate([dict(turns=-0.5, chroma=0.6, hue=250),
                           dict(turns=-0.7, chroma=0.6, hue=270),
                           dict(turns=0.5, chroma=0.6, hue=250),
                           dict(turns=-1.5, chroma=0.6, hue=250),
                           dict(turns=1.5, chroma=0.6, hue=250),
                           dict(turns=-1.5, chroma=0.9, hue=270)]):
        add("family", f"start-helix{k}", h, [40], **BASE)
    add("family", "points60", "heatA-n", [60], **BASE)
    add("family", "points80", "heatA-n", [80], **BASE)
    for lo, hi in ((18, 100), (25, 95), (30, 92), (35, 90), (40, 88)):
        add("family", f"J{lo}-{hi}", "heatA-n", [40], j_range=(lo, hi), **BASE)
        add("family", f"J{lo}-{hi}-cividis", "mpl:cividis", [40], j_range=(lo, hi), **BASE)
    for r in (0.15, 0.3):
        add("family", f"rise{r}", "heatA-n", [40], rise=r, **BASE)
    for b, q in ((0.2, 0.7), (0.5, 0.5), (0.5, 0.7), (None, 0.5)):
        add("family", f"band{b}-least{q}", "heatA-n", [40], band=b, least_step=q, **BASE)
    for w in (0.0025, 0.005):
        add("family", f"pd{w}", "heatA-n", [40], warmth=dict(normal=0.01, protan=w, deutan=w))
        add("family", f"pd{w}-cividis", "mpl:cividis", [40],
            warmth=dict(normal=0.01, protan=w, deutan=w))
        add("family", f"pdt{w}", "heatA-n", [40],
            warmth=dict(normal=0.01, protan=w, deutan=w, tritan=w))
    add("family", "normal-tritan", "heatA-n", [40], warmth=0.01, warm_kinds=("normal", "tritan"))
    for tol in (40.0, 20.0, 10.0):
        add("family", f"tol{tol:.0f}", "heatA-n", [60], tolerance=tol, **BASE)

    for w in (0.0025, 0.005, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06):
        for name, st in (("cividis", "mpl:cividis"), ("plasma", "mpl:plasma"),
                         ("heatA-n", "heatA-n"), ("inferno", "mpl:inferno"),
                         ("helix", dict(turns=-0.7, chroma=0.6, hue=270)),
                         ("helix15", dict(turns=-1.5, chroma=0.9, hue=270))):
            add("rate", f"{w}/{name}", st, [40], warmth=w, warm_kinds=N)

    # Order for normal vision alone; the steps of the others stay in the band.
    for tol in (None, 40.0, 20.0, 10.0):
        m = [40] if tol is None else [60]
        t = "none" if tol is None else f"{tol:.0f}"
        for name, st in (("mono", "mono"), ("helix3", dict(turns=-3, chroma=0.6, hue=30)),
                         ("helix1", dict(turns=1, chroma=0.6, hue=270)),
                         ("helix2", dict(turns=2, chroma=0.9, hue=150))):
            add("normal", f"light/{t}/{name}", st, m, tolerance=tol, order_kinds=N)
        for name, st in (("heatA-n", "heatA-n"), ("cividis", "mpl:cividis"),
                         ("plasma", "mpl:plasma"),
                         ("helix", dict(turns=-1.5, chroma=0.6, hue=250))):
            add("normal", f"heat/{t}/{name}", st, m, tolerance=tol, order_kinds=N, **BASE)
        for name in ("bwr", "coolwarm"):
            add("normal", f"warm/{t}/{name}", f"mpl:{name}", m, tolerance=tol, order_kinds=N,
                rise=None, warmth=0.005, warm_kinds=N)

    # Which observers limit a map whose heat index rises for several: from
    # heatA, of low chroma, and from heatA-pd.
    small = dict(protan=0.0025, deutan=0.0025, tritan=0.0025)
    for label, kinds in (("all", ALL), ("no-tritan", ("normal", "protan", "deutan")),
                         ("no-protan-deutan", ("normal", "tritan")), ("normal", N)):
        add("observers", f"heatA/{label}", "heatA", [40],
            warmth={k: 0.01 if k == "normal" else small[k] for k in kinds})
    add("observers", "heatA-pd/all", "heatA-pd", [40], warmth=dict(small, normal=0.01))

    # A limit on the turn at each point, in place of 90 degrees.
    for turn in (30.0, 45.0, 60.0):
        t = f"{turn:.0f}"
        for name, st, m in (("cividis", "mpl:cividis", 40), ("heatA-n", "heatA-n", 40),
                            ("heatA-n-60", "heatA-n", 60), ("plasma", "mpl:plasma", 40),
                            ("heatP-n", "heatP-n", 40), ("heatA-n2", "heatA-n2", 60)):
            add("turn", f"{t}/heat/{name}", st, [m], turn=turn, **BASE)
        add("turn", f"{t}/heat-mid/heatA-n", "heatA-n", [40], turn=turn, j_range=(30, 92), **BASE)
        add("turn", f"{t}/heat-pd/heatA-n", "heatA-n", [40], turn=turn,
            warmth=dict(normal=0.01, protan=0.0025, deutan=0.0025))
        add("turn", f"{t}/light/mono", "mono", [40], turn=turn)
        add("turn", f"{t}/light/helix3", dict(turns=-3, chroma=0.6, hue=30), [40], turn=turn)
        add("turn", f"{t}/light-normal/mono", "mono", [40], turn=turn, order_kinds=N)
        add("turn", f"{t}/light-normal-20/helix3", dict(turns=-3, chroma=0.6, hue=30), [60],
            turn=turn, tolerance=20.0, order_kinds=N)
        add("turn", f"{t}/warm/bwr", "mpl:bwr", [40], turn=turn, rise=None, warmth=0.005,
            warm_kinds=N)

    for r in (0.2, 0.3):
        add("normal", f"light/20/helix3-rise{r}", dict(turns=-3, chroma=0.6, hue=30), [60],
            tolerance=20.0, order_kinds=N, rise=r)
    add("normal", "heat-pd/none/heatA-n", "heatA-n", [40], order_kinds=N,
        warmth=dict(normal=0.01, protan=0.0025, deutan=0.0025))

    # Two scales: the lightness rises over every `span` steps and may fall
    # within them; the map is locatable up to a tolerance of 10, for every
    # observer or for normal vision alone.
    waves = [dict(turns=2, waves=10, amplitude=8),
             dict(turns=2.5, waves=10, amplitude=5, chroma=0.7, hue=30),
             dict(turns=3, waves=6, amplitude=6),
             dict(turns=-2.5, waves=5, amplitude=10, chroma=0.7, hue=30)]
    for span in (4, 8):
        for k, st in enumerate(waves):
            add("two", f"all/span{span}/wave{k}", st, [80], tolerance=10.0, span=span, rise=0.1)
            add("two", f"normal/span{span}/wave{k}", st, [80], tolerance=10.0, span=span,
                rise=0.1, order_kinds=N)
    return g


TRIALS = _trials()


def measures(lut):
    """The measures of the note for a table lut (n, 3): lists run over the
    observers normal, protan, deutan, tritan. The change of the heat index
    is signed so that it is positive for normal vision."""
    a = assess(lut)
    r = readable.readability(lut, (3.0, 5.0, 10.0, 20.0))
    c = readable.order_cues(lut)
    sh = readable.shares(lut)
    sign = np.sign(c["normal"]["dH"]) or 1.0
    obs = list(OBSERVERS)

    def tol(key):
        return [None if r[o][key] == np.inf else round(r[o][key], 1) for o in obs]

    return dict(
        L=[round(a[o]["length"], 1) for o in obs],
        tol=tol("locating_tolerance"), tol_apart=tol("locating_tolerance_apart"),
        E10=[round(100 * r[o]["error"][10.0][1], 1) for o in obs],
        eff3=[round(r[o]["effective"][3.0], 1) for o in obs],
        eff5=[round(r[o]["effective"][5.0], 1) for o in obs],
        eff10=[round(r[o]["effective"][10.0], 1) for o in obs],
        L_back=[round(c[o]["L_back"], 2) for o in obs],
        H_back=[round(c[o]["H_back"], 2) for o in obs],
        L_scale=[round(c[o]["L_scale"], 2) for o in obs],
        H_scale=[None if np.isnan(c[o]["H_scale"]) else round(c[o]["H_scale"], 2) for o in obs],
        H_range=[round(float(np.ptp(readable.heat(readable._seen(
            readable._resample(lut, 600), OBSERVERS[o])))), 2) for o in obs],
        dL=[round(c[o]["dL"], 1) for o in obs], dH=[round(float(sign * c[o]["dH"]), 2) for o in obs],
        p95=round(max(v["speed_p95_p5"] for v in a.values()), 2),
        light=[round(sh[o]["light"], 2) for o in obs],
        least_light=[round(sh[o]["least_light"], 2) for o in obs],
        heat=[round(sh[o]["heat"], 2) for o in obs],
        J=[round(r["normal"]["lightness"]["low"], 1), round(r["normal"]["lightness"]["high"], 1)])


def _trial(job):
    label, start, stages, settings, seconds = job
    t0 = time.time()
    try:
        x, info, _ = am.lengthened(am.start_of(start), stages, settings, seconds=seconds)
        short = max(info[q] for q in ("step_dev", "locate", "light", "slow"))
        return dict(label=label, met=bool(short < 0.02 * info["step"]),
                    shortfall=round(short / info["step"], 3), seconds=round(time.time() - t0),
                    **measures(PathMap(x).lut))
    except Exception as e:                       # a start the optimiser cannot use
        return dict(label=label, error=repr(e))


def trials(groups, seconds=None):
    from multiprocessing import Pool
    rows = {r["label"]: r for r in (json.loads(STORE.read_text()) if STORE.exists() else [])}
    jobs = [j + (seconds or (600.0 if g == "two" else 300.0),)
            for g in groups or TRIALS for j in TRIALS[g]]
    with Pool(min(24, len(jobs))) as pool:
        for r in pool.imap_unordered(_trial, jobs):
            rows[r["label"]] = r
            print(_line(r), flush=True)
            STORE.write_text(json.dumps(sorted(rows.values(), key=lambda r: r["label"]),
                                        indent=0) + "\n")
    print("wrote", STORE)


def _line(r):
    if "error" in r:
        return f"{r['label']}: {r['error']}"
    return (f"{r['label']:44s} {'met' if r['met'] else 'NOT'}  L {r['L']}  tol {r['tol']}  "
            f"H back {r['H_back']}  dH {r['dH']}  L* back {r['L_back']}  J' {r['J']}")


def show(groups):
    for r in json.loads(STORE.read_text()):
        if not groups or r["label"].split("/")[0] in groups:
            print(_line(r))


# The maps of the note, in the order of its table, and the figures.

WARM = ["warm-n", "warm", "warm-band", "warm20-n", "coolwarm", "bwr"]
FAMILY = ["heatA-n", "heatA-n2", "heatA-mid", "heatA-pd", "heatA-s", "heatA-mids", "heatA-pds",
          "heatP-n", "heatA", "cividis", "plasma"]
OTHER = ["mono", "mono-u", "heatA-u", "loc20", "loc20-u", "wave-u", "path10"]
TABLE = (["grey", "cividis", "plasma", "coolwarm", "bwr", "mono", "loc20", "loc10", "heatA",
          "heatA-n"] + [n for n in am.RECIPES if n not in am.READABLE + am.ORDERED + am.NEO]
         + ["path10"])


def _have(name):
    """Whether a map can be drawn: a recipe must have been built."""
    return name not in am.RECIPES or name in json.loads(am.DATA.read_text())["maps"]


def table(names=None):
    print("| Map | L normal | L least | Le normal | Le least | δ0 normal | δ0 least | L* back "
          "| L* scale | H back normal | H back p, d | H back tritan | ΔH normal | ΔH least "
          "| light share | p95/p5 |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for name in names or TABLE:
        if not _have(name):
            continue
        m = measures(am.table_of(name, None))
        t = [np.inf if v is None else v for v in m["tol"]]
        # "–": the heat index does not vary; "∘": it varies with no net change.
        hb = ["–" if r <= 0.1 else "∘" if abs(d) < 0.25 else f"{b:.2f}" for b, r, d in
              ((m["H_back"][0], m["H_range"][0], m["dH"][0]),
               max(zip(m["H_back"][1:3], m["H_range"][1:3], m["dH"][1:3])),
               (m["H_back"][3], m["H_range"][3], m["dH"][3]))]
        print(f"| {name} | {m['L'][0]:.0f} | {min(m['L']):.0f} | {m['eff5'][0]:.0f} "
              f"| {min(m['eff5']):.0f} | {am._tol(t[0])} "
              f"| {am._tol(min(t))} | {max(m['L_back']):.2f} | {np.nanmax(m['L_scale']):.2f} "
              f"| {hb[0]} | {hb[1]} | {hb[2]} "
              f"| {m['dH'][0]:+.2f} | {min(m['dH']):+.2f} | {m['light'][0]:.2f} "
              f"| {m['p95']:.2f} |")


TURNS = ["cividis", "heatA-n", "heatA-n2", "heatA-mid", "heatA-pd", "heatP-n", "heatA-s",
         "heatA-mids", "heatA-pds", "mono"]


def turns(names=None):
    """The table of section 5.1: for each map, the number of points of its
    polyline, the mean step, the median turn at the points and the share of
    points turning through more than 80 degrees (normal vision), then the
    length and the effective lengths at tolerances of 3, 5 and 10, each for
    normal vision with the least over the observers in parentheses."""
    from cmapkit.hdrmaps.paths import PATH_VIEW
    from cmapkit.space import Observer, Space
    space = Space(PATH_VIEW, (Observer(),))
    print("| Map | points | step | median turn | points turning more than 80° | L | L_e(3) "
          "| L_e(5) | L_e(10) |")
    print("|---|---|---|---|---|---|---|---|---|")
    for name in names or TURNS:
        if not _have(name):
            continue
        m = measures(am.table_of(name, None))
        row = [name, "", "", "", ""]
        if name in am.RECIPES:
            u = space.coords(am.start_of(name))[0]
            d = np.diff(u, axis=0)
            n = np.linalg.norm(d, axis=1)
            angle = np.degrees(np.arccos(np.clip((d[:-1] * d[1:]).sum(1) / n[:-1] / n[1:],
                                                 -1, 1)))
            row = [name, str(len(u)), f"{n.mean():.1f}", f"{np.median(angle):.0f}°",
                   f"{np.mean(angle > 80):.2f}"]
        row += [f"{m[k][0]:.0f} ({min(m[k]):.0f})" for k in ("L", "eff3", "eff5", "eff10")]
        print("| " + " | ".join(row) + " |")


BACKGROUNDS = {"dark": [0.15, 0.15, 0.15], "white": [1.0, 1.0, 1.0]}
CUES = ["grey", "cividis", "plasma", "inferno", "OrRd", "coolwarm", "mono", "heatA-n",
        "heatA-s", "heatA-mids", "heatP-n", "warm-n", "heatB-n", "path10"]


def cues(names=None):
    """The table of section 7.2: for normal vision, the colour difference
    from a dark grey and from a white background (its least value, its
    change from the first colour to the last, the share that runs back) and
    the CIELAB chroma (change and share back)."""
    print("| Map | dark: least | change | back | white: least | change | back "
          "| chroma change | back |")
    print("|---|---|---|---|---|---|---|---|---|")
    for name in names or CUES:
        if not _have(name):
            continue
        lut = am.table_of(name, None)
        row = [name]
        for b in BACKGROUNDS.values():
            c = readable.contrast_cue(lut, b)["normal"]
            row += [f"{c['low']:.0f}", f"{c['change']:+.0f}", f"{c['back']:.2f}"]
        lab = readable.lab(readable._resample(lut, 600))
        change, back = readable._cue(np.hypot(lab[:, 1], lab[:, 2]))
        print("| " + " | ".join(row + [f"{change:+.0f}", f"{back:.2f}"]) + " |")


def rate_figure(path):
    """Length (left) and effective length at a tolerance of 5 (right), in
    normal vision, against the change of the heat index in normal vision,
    for the trials of the groups `rate`, `family` and `turn` whose
    conditions were met and whose heat index rises for normal vision, and
    for a set of named maps."""
    import matplotlib.pyplot as plt
    rows = [r for r in json.loads(STORE.read_text())
            if r.get("met") and "eff5" in r and (
                r["label"].split("/")[0] in ("rate", "family")
                or r["label"].startswith("turn/") and "/heat" in r["label"])]
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6), sharey=True)
    for ax, key, text in ((axes[0], "L", "length"),
                          (axes[1], "eff5", "effective length at a tolerance of 5")):
        for turned, mark, label in ((False, ".", "trials, turns of up to 90°"),
                                    (True, "+", "trials, turns of up to 30°, 45° or 60°")):
            pick = [r for r in rows if r["label"].startswith("turn/") == turned]
            ax.plot([r["dH"][0] for r in pick], [r[key][0] for r in pick], mark,
                    color="#9a9a9a", ms=5, label=label)
        pts = {}
        for name in ("grey", "cividis", "plasma", "viridis", "inferno", "mono", "heatA",
                     "heatA-n", "heatA-n2", "heatA-pd", "heatP-n", "heatA-s", "heatA-pds"):
            if _have(name):
                m = measures(am.table_of(name, None))
                pts[name] = (m["dH"][0], m[key][0])
        # The maps near a change of 2 are labelled in a column at the right.
        crowd = [n for n, (x, _) in pts.items() if 1.8 < x < 2.2]
        ys = am._spread([pts[n][1] for n in crowd], 6.5)
        for name, (x, y) in pts.items():
            own = name in am.OWN
            ax.plot(x, y, "o" if own else "s", color="#1f4e79" if own else "#666666", ms=5,
                    zorder=3)
            if name in crowd:
                ax.annotate(name, (x, y), xytext=(3.0, ys[crowd.index(name)]), fontsize=8,
                            color=am.INK, fontweight=am._weight(name), va="center",
                            arrowprops=dict(arrowstyle="-", color="#888888", lw=0.6,
                                            shrinkA=0, shrinkB=3))
            else:
                ax.annotate(name, (x, y), xytext=(4, 3), textcoords="offset points",
                            fontsize=8, color=am.INK, fontweight=am._weight(name))
        ax.set_xlim(-0.15, 3.5)
        ax.set_xlabel("change of the heat index, normal vision")
        ax.set_title(text + ", normal vision", fontsize=10, color=am.INK)
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("length")
    axes[0].legend(fontsize=8, frameon=False, loc="upper center")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def ripple_figure(path, names, width=1400, band=200, gap=12, label=110):
    """The ripple of tools/hdrmaps_figures.py (a ramp with a sine of
    constant amplitude, in strips of shorter period downward) through each
    map of `names`."""
    from hdrmaps_figures import _axes, _pixel_figure, ripple_data
    data = np.clip(ripple_data(width, band), 0, 1)
    W, H = label + width + 10, gap + len(names) * (band + gap)
    fig = _pixel_figure(W, H)
    for r, name in enumerate(names):
        lut = am.table_of(name, 4096)
        y = gap + r * (band + gap)
        ax = _axes(fig, label, y, width, band, W, H)
        ax.imshow(lut[np.round(data * (len(lut) - 1)).astype(int)], interpolation="nearest",
                  aspect="auto")
        fig.text(6 / W, 1 - (y + band / 2) / H, name, ha="left", va="center", fontsize=11,
                 fontweight=am._weight(name), color=am.INK)
    fig.savefig(path, dpi=100)


def figures(out):
    import matplotlib
    matplotlib.use("Agg")
    have = lambda names: [n for n in names if _have(n)]
    am.order_figure(out / "order_maps_warm.png", have(WARM))
    am.order_figure(out / "order_maps_family.png", have(FAMILY))
    am.order_figure(out / "order_maps_other.png", have(OTHER))
    if STORE.exists():
        rate_figure(out / "order_maps_rate.png")
    ripple_figure(out / "order_maps_ripple.png",
                  have(["cividis", "heatA-n", "heatA-s", "mono", "loc20", "loc20-u", "wave-u",
                        "path10"]))
    print("wrote the figures in", out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("command", choices=["trials", "show", "table", "turns", "cues", "figures"])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--seconds", type=float, default=None)
    ap.add_argument("--out", default=str(ROOT / "docs/img"))
    args = ap.parse_args()
    if args.command == "trials":
        trials(args.names, args.seconds)
    elif args.command == "show":
        show(args.names)
    elif args.command == "table":
        table(args.names)
    elif args.command == "cues":
        cues(args.names)
    elif args.command == "turns":
        turns(args.names)
    else:
        figures(Path(args.out))


if __name__ == "__main__":
    main()
