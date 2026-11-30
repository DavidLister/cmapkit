"""Build, measure and draw the exploratory maps of docs/absolute-maps.md.

Usage:

    python tools/absolute_maps.py build [NAME ...]    # docs/data/absolute_maps.json
    python tools/absolute_maps.py table [--tables DIR]
    python tools/absolute_maps.py order               # section 8 of the note
    python tools/absolute_maps.py sweep               # section 8.3 of the note
    python tools/absolute_maps.py figures [--out DIR]
    python tools/absolute_maps.py variants            # section 6.4 of the note
    python tools/absolute_maps.py bounds              # section 4 of the note
    python tools/absolute_maps.py ship                # cmapkit/hdrmaps/data/readable.json

build makes each candidate map from a helix of rising lightness
(readable.helix) or another start (start_of), resampled to M points at equal
steps and lengthened by rounds of readable.lengthen. It stores the points of each map
with the measures of readable.readability. The maps named are built in
parallel; a map that starts from another waits for it. The recipes after
heatB-n are those of docs/order-maps.md, whose trials and figures are made
by tools/order_maps.py. The result is a local optimum and, as with
tools/make_hdrmaps.py, depends on the platform and the version of scipy.
The maps of docs/absolute-maps.md take a few minutes together; every recipe,
some tens of minutes.

variants repeats the trials of section 6.4 (normal vision alone, a larger
lightness share, a narrower band, a margin) in parallel and prints their
lengths; it takes some minutes and stores nothing.

bounds prints, for each observer, the spread of the sRGB gamut about its
best plane, its diameter, and the bound (5) of the note on the length of a
curve of thickness delta0, from the volume of the points within delta0 / 2
of the gamut, counted on a grid.

table prints the table of section 6 of the note. batlow (Crameri) and
CET-L20 (Kovesi) are included if a directory holding their published tables
is given, as for tools/hdrmaps_table.py.

figures draws, in docs/img:

- absolute_maps.png: each map as four colour bars, in normal vision and in
  simulated protan, deutan and tritan vision;
- absolute_maps_lookup.png: for each map and observer, the places s on the
  bar whose colour is within a tolerance of 5, 10 and 20 of the colour at t;
- absolute_maps_tradeoff.png: the length of each map against its locating
  tolerance, and its mean reading error against the tolerance;
- absolute_maps_order.png: the maps of section 8 and some references as
  colour bars, each beside its path in the plane of L* and the heat index.

order prints the table of section 8: the length, the locating tolerance and
the order cues of each map. sweep repeats the trials of section 8.3 (some
minutes, in parallel) and stores them in docs/data/order_sweep.json, from
which figures draws absolute_maps_order_sweep.png.

ship copies the built maps into the package, as the families "neo" and
"hdr" of cmapkit.hdrmaps (FAMILIES), and turns end for end each map that is
stored reversed.

The maps of cmapkit are labelled in bold.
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

from cmapkit.hdrmaps import path_map, readable  # noqa: E402
from cmapkit.hdrmaps.curve import resample_equal  # noqa: E402
from cmapkit.hdrmaps.measure import OBSERVERS, assess  # noqa: E402
from cmapkit.hdrmaps.paths import PathMap  # noqa: E402

DATA = ROOT / "docs/data/absolute_maps.json"

# name: the helix of the start (or the name of the map to start from, which
# must be built first), the number of points, and the settings of
# readable.lengthen. The tolerance is delta0 of the note; None stands for
# infinity (a distance-monotone map). A helix of many turns does not meet
# the conditions and the optimiser does not recover from it, so loc5 is made
# from loc10 instead.
COMMON = dict(rise=0.05, band=0.3, least_step=0.7, penalty=50.0)
RECIPES = {
    "mono": dict(tolerance=None, m=40, start=dict(turns=-3, chroma=0.6, hue=30)),
    "loc20": dict(tolerance=20.0, m=60, start=dict(turns=-2, chroma=0.9, hue=150)),
    "loc10": dict(tolerance=10.0, m=60, start=dict(turns=3, chroma=0.6, hue=150)),
    "loc5": dict(tolerance=5.0, m=100, start="loc10"),
    # Maps whose colours show order (section 8 of the note): the heat index
    # of Ou et al. (2004) rises with lightness (heatA: dark and cool to
    # light and warm) or falls as lightness rises (heatB, which is used
    # reversed, light and cool to dark and warm), for every observer, or for
    # normal vision alone (-n). The starts are the best of several tried
    # (section 8.3).
    "heatA": dict(tolerance=None, m=40, start=dict(turns=-0.5, chroma=0.6, hue=250),
                  settings=dict(warmth=0.02)),
    "heatA-n": dict(tolerance=None, m=40, start="mpl:cividis",
                    settings=dict(warmth=0.01, warm_kinds=("normal",))),
    "heatB": dict(tolerance=None, m=40, start=dict(turns=0.7, chroma=0.6, hue=10),
                  settings=dict(warmth=-0.02), reverse=True),
    "heatB-n": dict(tolerance=None, m=40, start=dict(turns=-0.5, chroma=0.6, hue=30),
                    settings=dict(warmth=-0.01, warm_kinds=("normal",)), reverse=True),
    # The maps of docs/order-maps.md, chosen from the trials of
    # tools/order_maps.py. heatA-n is kept as first built, since it has been
    # judged by eye; its neighbours start from it. Warmth alone (warm-*): the
    # lightness is free (rise None) or held in a band. Order for normal
    # vision alone (-u): the locating, corner and lightness conditions are
    # dropped for the other observers, whose steps stay in the band.
    "heatA-n2": dict(tolerance=None, m=60, start="heatA-n",
                     settings=dict(warmth=0.01, warm_kinds=("normal",))),
    "heatA-mid": dict(tolerance=None, m=40, start="heatA-n",
                      settings=dict(warmth=0.01, warm_kinds=("normal",), j_range=(30, 92))),
    "heatA-pd": dict(tolerance=None, m=40, start="heatA-n",
                     settings=dict(warmth=dict(normal=0.01, protan=0.0025, deutan=0.0025))),
    "heatP-n": dict(tolerance=None, m=40, start="mpl:plasma",
                    settings=dict(warmth=0.01, warm_kinds=("normal",))),
    # The same with the turn at each point limited to 30 degrees (-s, -mids,
    # -pds): the maps above gain a part of their length by turns of 90
    # degrees at alternate points, which the reading error does not reward.
    "heatA-s": dict(tolerance=None, m=60, start="heatA-n",
                    settings=dict(warmth=0.01, warm_kinds=("normal",), turn=30.0)),
    "heatA-mids": dict(tolerance=None, m=40, start="heatA-n",
                       settings=dict(warmth=0.01, warm_kinds=("normal",), turn=30.0,
                                     j_range=(30, 92))),
    "heatA-pds": dict(tolerance=None, m=40, start="heatA-n",
                      settings=dict(warmth=dict(normal=0.01, protan=0.0025, deutan=0.0025),
                                    turn=30.0)),
    "heatA-u": dict(tolerance=None, m=40, start="heatA-n",
                    settings=dict(warmth=0.01, warm_kinds=("normal",),
                                  order_kinds=("normal",))),
    "mono-u": dict(tolerance=None, m=40, start="mono", settings=dict(order_kinds=("normal",))),
    "loc20-u": dict(tolerance=20.0, m=60, start=dict(turns=-3, chroma=0.6, hue=30),
                    settings=dict(order_kinds=("normal",))),
    # Two scales: the lightness rises over every four steps and may fall
    # within them (the start is a helix with a wave of lightness).
    "wave-u": dict(tolerance=10.0, m=80,
                   start=dict(turns=2.5, waves=10, amplitude=5, chroma=0.7, hue=30),
                   settings=dict(span=4, rise=0.1, order_kinds=("normal",))),
    "warm-n": dict(tolerance=None, m=40, start="mpl:bwr",
                   settings=dict(rise=None, warmth=0.005, warm_kinds=("normal",))),
    "warm": dict(tolerance=None, m=40, start="mpl:bwr", settings=dict(rise=None, warmth=0.005)),
    "warm-band": dict(tolerance=None, m=40, start="mpl:coolwarm",
                      settings=dict(rise=None, warmth=0.01, warm_kinds=("normal",),
                                    j_range=(55, 65))),
    "warm20-n": dict(tolerance=20.0, m=60, start="mpl:RdYlBu_r",
                     settings=dict(rise=None, warmth=0.01, warm_kinds=("normal",))),
    # Lengthened versions of common maps (docs/neo-maps.md): each starts from
    # the map of matplotlib and is held to the conditions of the readable
    # maps (distance-monotone and rising in lightness for every observer).
    # "turns" gives the greatest turn at each stage of "m": the curve is
    # first lengthened with free turns at 40 points and then smoothed and
    # lengthened with turns of at most 30 degrees at 60. turbo and jet, whose
    # lightness rises and falls, keep their form with the lightness free and
    # a locating tolerance of 20.
    **{f"neo-{n}": dict(tolerance=None, m=[40, 60], turns=[90.0, 30.0], start=f"mpl:{n}")
       for n in ("viridis", "cividis", "plasma", "magma", "inferno")},
    "neo-turbo": dict(tolerance=20.0, m=60, start="mpl:turbo",
                      settings=dict(rise=None, turn=30.0)),
    "neo-jet": dict(tolerance=20.0, m=60, start="mpl:jet", settings=dict(rise=None, turn=30.0)),
    # Diverging maps: the lightness rises to the place of its peak in the
    # original and falls after it, the range of J' of the original is kept,
    # and the map is locatable to 20. Light-to-dark sequential maps, on which
    # darker and warmer both stand for more, are built rising in lightness
    # from the reversed original, with the original's range of J', and are
    # stored reversed. The peaks and ranges are those of the originals at
    # equal steps of colour difference in normal vision.
    **{f"neo-{n}": dict(tolerance=20.0, m=[40, 60], turns=[90.0, 30.0], start=f"mpl:{n}",
                        settings=dict(peak=peak, j_range=j))
       for n, peak, j in [("coolwarm", 0.495, (48.7, 91.2)), ("bwr", 0.555, (44.8, 99.8)),
                          ("RdBu", 0.515, (32.2, 97.9)), ("RdYlBu", 0.455, (39.8, 98.7)),
                          ("PuOr", 0.455, (25.4, 97.9))]},
    **{f"neo-{n}": dict(tolerance=None, m=[40, 60], turns=[90.0, 30.0], start=f"mpl:{n}!",
                        settings=dict(j_range=j), reverse=True)
       for n, j in [("YlOrRd", (39.2, 99.0)), ("OrRd", (38.5, 98.3)), ("PuRd", (33.8, 97.6)),
                    ("RdPu", (31.9, 98.5))]},
}
NEO = [n for n in RECIPES if n.startswith("neo-")]

OWN = tuple(RECIPES) + ("path10", "path20", "hdr-10", "hdr-20", "hdr-u", "hdr-u20", "hdr-u10")
MATPLOTLIB = {"grey": "gray", "cividis": "cividis", "viridis": "viridis",
              "cubehelix": "cubehelix", "turbo": "turbo", "plasma": "plasma", "OrRd": "OrRd"}
PUBLISHED = {"batlow": "crameri_batlow", "CET-L20": "cet_L20_gouldian"}
TOLERANCES = (5.0, 10.0, 20.0)


def start_of(spec, data=None):
    """The curve from which a map is lengthened, as sRGB (n, 3). `spec` is
    one of: the name of a stored map; "mpl:NAME", a map of matplotlib, or
    "mpl:NAME!", the same reversed; a list of colours, the corners of a
    polyline; a dict with the key "waves", the settings of `wave`; any other
    dict, the settings of readable.helix."""
    if isinstance(spec, str) and spec.startswith("mpl:"):
        import matplotlib
        name = spec[4:].rstrip("!")
        t = matplotlib.colormaps[name](np.linspace(0, 1, 256))[:, :3]
        return t[::-1] if spec.endswith("!") else t
    if isinstance(spec, str):
        if not data or spec not in data["maps"]:
            data = json.loads(DATA.read_text())
        return np.asarray(data["maps"][spec]["points"], float)
    if isinstance(spec, (list, tuple)):
        return np.asarray(spec, float)
    if "waves" in spec:
        return wave(**spec)
    return readable.helix(m=200, **spec)


def wave(turns, waves, amplitude, chroma=0.6, hue=0.0, low=0.03, high=0.97, m=400):
    """A helix about the grey axis, as readable.helix, whose lightness is a
    rising trend with `waves` waves of the given amplitude (in the first
    coordinate, J' / K_L) upon it: a start for the maps of two scales."""
    from cmapkit.hdrmaps.paths import PATH_VIEW
    from cmapkit.space import CAM16UCS, linear_to_srgb
    ucs = CAM16UCS(PATH_VIEW)
    j0, j1 = ucs(np.array([[low] * 3, [high] * 3]))[:, 0]
    t = np.linspace(0, 1, m)
    j = np.clip(j0 + amplitude + (j1 - j0 - 2 * amplitude) * t
                - amplitude * np.cos(2 * np.pi * waves * t), j0, j1)
    ang = np.radians(hue) + 2 * np.pi * turns * t
    ray = np.stack([np.zeros(m), np.cos(ang), np.sin(ang)], -1)
    base = np.stack([j, np.zeros(m), np.zeros(m)], -1)
    lo, hi = np.zeros(m), np.full(m, 80.0)
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        ok = readable._in_gamut(ucs, base + mid[:, None] * ray)
        lo, hi = np.where(ok, mid, lo), np.where(ok, hi, mid)
    return linear_to_srgb(ucs.to_linear(base + (chroma * lo)[:, None] * ray))


def lengthened(start, stages, settings, rounds=40, seconds=None, report=None):
    """The curve `start` resampled to each number of points of `stages` in
    turn and lengthened by rounds of readable.lengthen under `settings`
    (over COMMON; "tolerance" None or absent stands for infinity), until a
    round gains less than a thousandth or `seconds` have passed. Returns
    (x, info, settings used)."""
    kw = dict(COMMON, **settings)
    tol = kw.pop("tolerance", None)
    t0 = time.time()
    x = start
    for m in stages:
        x, last = resample_equal(x, m), 0.0
        for k in range(rounds):
            x, info = readable.lengthen(x, tolerance=np.inf if tol is None else tol, iters=60,
                                        **kw)
            if report:
                report(k, info)
            if (k > 3 and info["length"] < 1.001 * last) or (
                    seconds and time.time() - t0 > seconds):
                break
            last = info["length"]
    return x, info, kw


def _build_one(job):
    name, start, rounds = job
    r = RECIPES[name]
    t0 = time.time()
    stages = r["m"] if isinstance(r["m"], list) else [r["m"]]
    turns = r.get("turns", [None] * len(stages))
    x = start
    for m, turn in zip(stages, turns):
        settings = dict(r.get("settings", {}), tolerance=r["tolerance"])
        if turn is not None:
            settings["turn"] = turn
        x, info, kw = lengthened(
            x, [m], settings, rounds,
            report=lambda k, info: print(f"{name} round {k}: length {info['length']:.1f}",
                                         flush=True))
    short = {k: info[k] for k in ("step_dev", "locate", "light", "slow")}
    if max(short.values()) > 0.02 * info["step"]:
        return name, f"{name}: the conditions are not met: {short}"
    return name, dict(
        points=np.round(x, 6).tolist(), reverse=r.get("reverse", False),
        recipe=dict(r, settings=kw), shortfalls=short,
        measures=readable.readability(PathMap(x).lut, TOLERANCES),
        seconds=round(time.time() - t0))


def build(names, rounds=40, out=DATA):
    """Build the named maps (all of RECIPES if none is named) and store
    them. Maps whose starts are at hand are built in parallel; a map that
    starts from another of those named waits for it."""
    from multiprocessing import Pool
    data = json.loads(out.read_text()) if out.exists() else {"maps": {}}
    todo = list(names or RECIPES)
    failed = []
    while todo:
        ready = [n for n in todo if RECIPES[n]["start"] not in todo]
        jobs = [(n, start_of(RECIPES[n]["start"], data), rounds) for n in ready]
        with Pool(min(len(jobs), 24)) as pool:
            for name, entry in pool.imap_unordered(_build_one, jobs):
                if isinstance(entry, str):
                    failed.append(entry)
                    continue
                data["maps"][name] = entry
                out.write_text(json.dumps(_plain(data), indent=1) + "\n")
        todo = [n for n in todo if n not in ready]
    print("wrote", out)
    if failed:
        raise SystemExit("\n".join(failed))


# label: start (a helix, or the name of a stored map), points, settings of
# readable.lengthen over COMMON; "normal" drops the other observers and
# their conditions. A list of point counts refines the curve in stages.
HELIX = dict(turns=-1, chroma=0.6, hue=30)
VARIANTS = {
    "normal vision alone, unlimited": (dict(turns=1, chroma=0.6, hue=270), [40],
                                       dict(normal=True)),
    "normal vision alone, delta0 20": (dict(turns=3, chroma=0.6, hue=270), [60, 120],
                                       dict(normal=True, tolerance=20.0)),
    "rise 0.5": (HELIX, [40], dict(rise=0.5)),
    "rise 0.7": (HELIX, [40], dict(rise=0.7)),
    "band 0.2": ("mono", [40], dict(band=0.2)),
    "margin 0.05": ("mono", [40], dict(growth=0.05)),
    "margin 0.1": ("mono", [40], dict(growth=0.1)),
    "margin 0.2": ("mono", [40], dict(growth=0.2)),
}


def _variant(label, rounds=40):
    from dataclasses import replace
    from cmapkit.hdrmaps.paths import PATH_VIEW
    start, stages, settings = VARIANTS[label]
    kw = dict(COMMON, **settings)
    if kw.pop("normal", False):
        kw = dict(rise=kw["rise"], penalty=kw["penalty"], observers=(),
                  tolerance=kw.get("tolerance", np.inf))
    x = (np.asarray(json.loads(DATA.read_text())["maps"][start]["points"], float)
         if isinstance(start, str) else readable.helix(m=200, **start))
    for m in stages:
        x, last = resample_equal(x, m), 0.0
        for k in range(rounds):
            x, info = readable.lengthen(x, iters=60, **kw)
            if k > 3 and abs(info["length"] - last) < 0.001 * last:
                break
            last = info["length"]
    lut = PathMap(x).lut
    r = readable.readability(lut, (10.0,))
    standard = readable.readability(lut, (10.0,), view=replace(PATH_VIEW, lightness_weight=1.0))
    return (f"{label}: L normal {r['normal']['length']:.0f}, least "
            f"{min(v['length'] for v in r.values()):.0f}; locating tolerance normal "
            f"{_tol(r['normal']['locating_tolerance'])}, least "
            f"{_tol(min(v['locating_tolerance'] for v in r.values()))}, least under a "
            f"lightness weight of 1.0 "
            f"{_tol(min(v['locating_tolerance'] for v in standard.values()))}; greatest "
            f"fall of J' {max(v['lightness']['fall'] for v in r.values()):.1f}")


def variants():
    from multiprocessing import Pool
    with Pool(len(VARIANTS)) as pool:
        for line in pool.imap(_variant, VARIANTS):
            print(line, flush=True)


def bounds(n=128, tolerances=(5.0, 10.0, 20.0, 40.0)):
    from scipy import ndimage
    from scipy.spatial import ConvexHull
    from scipy.spatial.distance import pdist
    from cmapkit.hdrmaps.paths import PATH_VIEW
    from cmapkit.space import Space
    g = np.linspace(0, 1, n)
    rgb = np.stack(np.meshgrid(g, g, g, indexing="ij"), -1).reshape(-1, 3)
    for name, u in zip(OBSERVERS, Space(PATH_VIEW, tuple(OBSERVERS.values())).coords(rgb)):
        c = u - u.mean(0)
        sd = np.sqrt(np.linalg.eigvalsh(c.T @ c / len(c))[0])
        coarse = u.reshape(n, n, n, 3)[::6, ::6, ::6].reshape(-1, 3)
        diam = pdist(coarse[ConvexHull(coarse).vertices]).max()
        out = []
        for delta in tolerances:
            h, r = delta / 8, delta / 2
            idx = np.floor((u - (u.min(0) - r - h)) / h).astype(int)
            occ = np.zeros(idx.max(0) + int(r / h) + 3, bool)
            occ[tuple(idx.T)] = True
            vol = (ndimage.distance_transform_edt(~occ) * h <= r).sum() * h ** 3
            out.append(f"delta0 {delta:g}: L <= {vol / (np.pi * r * r):.0f}")
        print(f"{name}: spread about the best plane {sd:.1f}, diameter {diam:.0f}; "
              + "; ".join(out), flush=True)


def _plain(v):
    """v with infinities (a locating tolerance without limit) as None, so
    that the file is valid JSON."""
    if isinstance(v, dict):
        return {k: _plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_plain(x) for x in v]
    return None if isinstance(v, float) and v == np.inf else v


# The families of the shipped maps, in the order of cmapkit.hdrmaps.names:
# for each, the shipped name and the recipe it is built by, and the note
# that describes the family. loc5, which is nearly loc10 (it was refined
# from it), is not shipped, and neither are the maps of docs/order-maps.md:
# each is matched within 2, or exceeded, in effective length by a neo map of similar
# appearance (docs/neo-maps.md, Section 5.4).
NEO_GROUPS = {
    "sequential": ["neo-viridis", "neo-cividis", "neo-plasma", "neo-magma", "neo-inferno",
                   "neo-turbo", "neo-jet"],
    "diverging": ["neo-coolwarm", "neo-bwr", "neo-RdBu", "neo-RdYlBu", "neo-PuOr"],
    "light to dark": ["neo-YlOrRd", "neo-OrRd", "neo-PuRd", "neo-RdPu"],
}
FAMILIES = {
    "neo": ({n: n for g in NEO_GROUPS.values() for n in g}, "docs/neo-maps.md"),
    # The hdr maps with unique colours: hdr-u, in which no colour recurs, and
    # hdr-u20 and hdr-u10, in which none recurs within a colour difference of
    # 20 or 10. They join hdr-10 and hdr-20 (data/maps.json) in the family.
    "hdr": ({"hdr-u": "mono", "hdr-u20": "loc20", "hdr-u10": "loc10"}, "docs/absolute-maps.md"),
}
SHIPPED = ROOT / "cmapkit/hdrmaps/data/readable.json"
PATHS = {"path10": "hdr-10", "path20": "hdr-20"}      # the names of the shipped hdr maps


def ship(out=SHIPPED):
    """Copy the built maps of FAMILIES into the package, under their shipped
    names."""
    data = json.loads(DATA.read_text())["maps"]
    missing = [r for names, _ in FAMILIES.values() for r in names.values() if r not in data]
    if missing:
        raise SystemExit(f"Not built: {missing}")
    maps = {}
    for family, (names, note) in FAMILIES.items():
        for name, recipe in names.items():
            e = data[recipe]
            points = e["points"][::-1] if e.get("reverse") else e["points"]
            maps[name] = dict(family=family, note=note, recipe_name=recipe, points=points,
                              reversed=bool(e.get("reverse")), recipe=e["recipe"],
                              shortfalls=e["shortfalls"], measures=e["measures"])
    out.write_text(json.dumps({"made_by": "tools/absolute_maps.py ship", "maps": maps},
                              separators=(",", ":")) + "\n")
    print(f"wrote {len(maps)} maps to {out}")


def candidate(name, n=None):
    """The table of a candidate map, at equal steps of colour difference in
    normal vision; n entries, or the 4096 of PathMap."""
    entry = json.loads(DATA.read_text())["maps"][name]
    m = PathMap(np.asarray(entry["points"], float))
    lut = m.lut if n is None else m(np.linspace(0, 1, n))
    return lut[::-1] if entry.get("reverse") else lut


def table_of(name, n=1024, tables=None):
    """n colours of a map at equal steps of the data. With n None, a map of
    cmapkit gives its 4096 entries and a map of matplotlib 1024; a published
    table (batlow, CET-L20) is returned at its own length whatever n is."""
    if name in RECIPES:
        return candidate(name, n)
    if name in ("path10", "path20", "hdr-10", "hdr-20", "hdr-u", "hdr-u20", "hdr-u10"):
        return path_map(name).lut if n is None else path_map(name)(np.linspace(0, 1, n))
    n = n or 1024
    if name in PUBLISHED:
        return np.load(Path(tables) / f"{PUBLISHED[name]}.npy")[:, :3]
    import matplotlib
    cmap = matplotlib.colormaps[MATPLOTLIB.get(name, name)]
    t = cmap(np.linspace(0, 1, cmap.N))[:, :3]
    s = np.linspace(0, cmap.N - 1, n)
    return np.stack([np.interp(s, np.arange(cmap.N), t[:, k]) for k in range(3)], -1)


READABLE = ["mono", "loc20", "loc10", "loc5"]           # the maps of sections 5 and 6
ORDERED = ["heatA", "heatA-n", "heatB", "heatB-n"]       # the maps of section 8
ORDER_MAPS = ORDERED + ["mono", "grey", "cividis", "plasma", "viridis", "OrRd", "path10"]


def _names(tables=None):
    names = [n for n in MATPLOTLIB if n not in ("plasma", "OrRd")]
    if tables:
        names[3:3] = [n for n, f in PUBLISHED.items() if (Path(tables) / f"{f}.npy").exists()]
    return names + ["path10", "path20"] + READABLE


def _tol(v):
    return "none" if v == np.inf else f"{v:.1f}"


def table(tables=None):
    print("| Map | L normal | L least | δ0 normal | δ0 least | δ0 apart | Ē(5) | Ē(10) | Ē(20) "
          "| p95/p5 | J' fall | least share |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for name in _names(tables):
        lut = table_of(name, None, tables)
        r = readable.readability(lut, TOLERANCES)
        a = assess(lut)
        err = [max(v["error"][t][1] for v in r.values()) for t in TOLERANCES]
        print(f"| {name} | {a['normal']['length']:.0f} "
              f"| {min(v['length'] for v in a.values()):.0f} "
              f"| {_tol(r['normal']['locating_tolerance'])} "
              f"| {_tol(min(v['locating_tolerance'] for v in r.values()))} "
              f"| {_tol(min(v['locating_tolerance_apart'] for v in r.values()))} | "
              + " | ".join(f"{100 * e:.1f}" for e in err)
              + f" | {max(v['speed_p95_p5'] for v in a.values()):.2f}"
              + f" | {max(0.0, max(v['lightness']['fall'] for v in r.values())):.1f}"
              + f" | {min(v['lightness']['least_share'] for v in r.values()):.2f} |")


FIGURE_MAPS = READABLE + ["grey", "cividis", "viridis", "cubehelix", "turbo", "path10",
                               "path20"]
INK, MUTED = "#222222", "#666666"
SHADES = ("#c9d7e6", "#7fa3c7", "#1f4e79")      # tolerance 20, 10 and 5: one hue


def _weight(name):
    return "bold" if name in OWN else "normal"


def bars_figure(path, width=1024, height=22, gap=16, label=150):
    from hdrmaps_figures import _axes, _pixel_figure, simulate
    W = label + width + 10
    group = len(OBSERVERS) * height
    H = gap + len(FIGURE_MAPS) * (group + gap)
    fig = _pixel_figure(W, H)
    for r, name in enumerate(FIGURE_MAPS):
        y0 = gap + r * (group + gap)
        lut = table_of(name, width)
        fig.text(6 / W, 1 - (y0 + group / 2) / H, name, ha="left", va="center", fontsize=12,
                 fontweight=_weight(name), color=INK)
        for c, kind in enumerate(OBSERVERS):
            y = y0 + c * height
            ax = _axes(fig, label, y, width, height, W, H)
            ax.imshow(simulate(lut, kind)[None], interpolation="nearest", aspect="auto")
            fig.text((label - 6) / W, 1 - (y + height / 2) / H, kind, ha="right",
                     va="center", fontsize=9, color=MUTED)
    fig.savefig(path, dpi=100)


def lookup_figure(path, samples=300, cell=150, gap=14, left=70, top=64, bottom=46):
    """For each map (columns) and observer (rows), the set of (t, s) with
    d(s, t) within 20, 10 and 5: the places s that the colour at t may be
    taken for."""
    from hdrmaps_figures import _pixel_figure
    from matplotlib.patches import Patch
    n, k = len(FIGURE_MAPS), len(OBSERVERS)
    W = left + n * (cell + gap)
    H = top + k * (cell + gap) + bottom
    fig = _pixel_figure(W, H)
    t = np.linspace(0, 1, samples)
    for c, name in enumerate(FIGURE_MAPS):
        u = readable.coordinates(table_of(name, None), samples=samples)
        x = left + c * (cell + gap)
        fig.text((x + cell / 2) / W, 1 - (top - 26) / H, name, ha="center", va="bottom",
                 fontsize=11, fontweight=_weight(name), color=INK)
        bar = fig.add_axes([x / W, 1 - (top - 6) / H, cell / W, 14 / H])
        bar.imshow(table_of(name, cell)[None], aspect="auto", interpolation="nearest")
        bar.set_axis_off()
        for r, kind in enumerate(OBSERVERS):
            y = top + r * (cell + gap)
            ax = fig.add_axes([x / W, 1 - (y + cell) / H, cell / W, cell / H])
            d = readable.distance_matrix(u[r]).T        # rows s, columns t
            ax.contourf(t, t, d, levels=[0, 5, 10, 20], colors=SHADES[::-1])
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            ax.set_xticks([0, 0.5, 1], ["0", "0.5", "1"])
            ax.set_yticks([0, 0.5, 1], ["0", "0.5", "1"])
            ax.get_xticklabels()[0].set_ha("left")
            ax.get_xticklabels()[2].set_ha("right")
            ax.tick_params(length=2, labelsize=7, colors=MUTED,
                           labelbottom=r == k - 1, labelleft=c == 0)
            for s in ax.spines.values():
                s.set_color("#bbbbbb")
            if c == 0:
                fig.text(8 / W, 1 - (y + cell / 2) / H, kind, rotation=90, ha="left",
                         va="center", fontsize=10, color=INK)
    fig.text((left + n * (cell + gap) / 2) / W, 20 / H,
             "value shown, t (across); places s on the bar whose colour is within the "
             "tolerance of the colour at t (up)", ha="center", va="center", fontsize=10,
             color=INK)
    fig.legend(handles=[Patch(color=c, label=f"within {d}") for c, d in zip(SHADES, (20, 10, 5))],
               loc="lower right", ncols=3, frameon=False, fontsize=9,
               bbox_to_anchor=(1 - 10 / W, 2 / H))
    fig.savefig(path, dpi=100)


def _spread(values, gap):
    """Positions near `values` (in the units in which they are drawn), in
    the same order, no two closer than `gap`: for labels that would overlap."""
    order = np.argsort(values)
    out = np.array(values, float)
    for a, b in zip(order[:-1], order[1:]):
        out[b] = max(out[b], out[a] + gap)
    out -= np.mean(out - np.asarray(values, float))         # share the shift
    return out


def tradeoff_figure(path, tables=None):
    """Left: length against locating tolerance, each the least over the four
    observers. Right: the mean reading error of the worst observer against
    the tolerance."""
    import matplotlib.pyplot as plt
    names = _names(tables)
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 5.2), dpi=100)
    fig.patch.set_facecolor("white")
    cap = 150.0                       # where maps without a limit are drawn
    deltas = np.geomspace(1.5, 40, 25)
    pts, ends = {}, {}
    for name in names:
        u = readable.coordinates(table_of(name, None, tables), samples=500)
        dm = [readable.distance_matrix(x) for x in u]
        length = min(np.linalg.norm(np.diff(x, axis=0), axis=1).sum() for x in u)
        pts[name] = (min(min(readable.locating_tolerance(d) for d in dm), cap), length)
        err = 100 * np.array([max(readable.reading_error(d, x)[1] for d in dm) for x in deltas])
        ends[name] = err[-1]
        own = name in OWN
        b.plot(deltas, err, color="#1f4e79" if own else "#999999", lw=2 if own else 1.2,
               ls="-" if own else "--", zorder=3 if own else 2)
    fam = [pts[n] for n in READABLE]
    a.plot(*zip(*sorted(fam)), color="#1f4e79", lw=1, zorder=2)
    # Labels: those of the maps without a limit share a column, spread apart.
    free = [n for n in names if pts[n][0] == cap]
    ys = _spread([pts[n][1] for n in free], 13.0)
    for name in names:
        own = name in OWN
        x, y = pts[name]
        a.plot(x, y, "o" if own else "s", ms=7 if own else 6,
               color="#1f4e79" if own else "#999999", zorder=3)
        ly = ys[free.index(name)] if name in free else y
        a.annotate(name, (x, y), xytext=(x * 1.12, ly + (0 if name in free else 6)),
                   fontsize=9, fontweight=_weight(name), color=INK, va="center")
    ly = np.exp(_spread(np.log([ends[n] for n in names]), 0.16))
    for name, y in zip(names, ly):
        b.annotate(name, (deltas[-1], ends[name]), xytext=(deltas[-1] * 1.12, y), fontsize=8,
                   fontweight=_weight(name), color=INK, va="center",
                   arrowprops=dict(arrowstyle="-", color="#bbbbbb", lw=0.6, shrinkA=0,
                                   shrinkB=0))
    a.set_xscale("log")
    a.set_xlim(0.4, 260)
    a.set_xticks([1, 3, 10, 30, cap], ["1", "3", "10", "30", "none"])
    a.axvline(90, color="#bbbbbb", lw=0.8, ls=":")
    a.set_xlabel("locating tolerance, least over the four observers")
    a.set_ylabel("length, least over the four observers")
    a.set_ylim(0, 540)
    b.set_xscale("log")
    b.set_yscale("log")
    b.set_xlim(1.5, 75)
    b.set_xticks([2, 5, 10, 20, 40], ["2", "5", "10", "20", "40"])
    b.set_yticks([1, 2, 5, 10, 20, 50], ["1", "2", "5", "10", "20", "50"])
    b.set_xlabel("tolerance of the match, δ")
    b.set_ylabel("mean reading error of the worst observer, % of range")
    for ax in (a, b):
        ax.grid(color="#e6e6e6", lw=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=100)


SWEEP = ROOT / "docs/data/order_sweep.json"
SWEEP_STARTS = {
    "A": [dict(turns=-0.5, chroma=0.6, hue=250), dict(turns=-0.7, chroma=0.6, hue=270),
          "mpl:cividis", "mpl:plasma"],
    "B": [dict(turns=-0.5, chroma=0.6, hue=30), dict(turns=0.5, chroma=0.6, hue=30),
          dict(turns=0.7, chroma=0.6, hue=10), "mpl:YlOrRd_r"],
}
SWEEP_WARMTH = (0.0025, 0.005, 0.01, 0.02, 0.03, 0.04)


def _sweep_one(job, rounds=60):
    design, k, w = job
    x = resample_equal(start_of(SWEEP_STARTS[design][k]), 40)
    sign = 1 if design == "A" else -1
    last = 0.0
    for r in range(rounds):
        x, info = readable.lengthen(x, tolerance=np.inf, warmth=sign * w, iters=60, **COMMON)
        if r > 5 and info["length"] < 1.001 * last:
            break
        last = info["length"]
    lut = PathMap(x).lut
    a, c = assess(lut), readable.order_cues(lut)
    short = max(info[q] for q in ("step_dev", "locate", "light", "slow"))
    return dict(design=design, start=k, warmth=w, met=bool(short < 0.02 * info["step"]),
                length=a["normal"]["length"], least=min(v["length"] for v in a.values()),
                heat_rise=min(sign * v["dH"] for v in c.values()))


def sweep():
    """The trials of section 8.3: a map lengthened for each design, start
    and required rise of the heat index per step. The results are stored in
    docs/data/order_sweep.json, and for each design and rise the longest
    map whose conditions are met is printed."""
    from multiprocessing import Pool
    jobs = [(d, k, w) for d in SWEEP_STARTS for k in range(len(SWEEP_STARTS[d]))
            for w in SWEEP_WARMTH]
    with Pool(min(len(jobs), 24)) as pool:
        rows = pool.map(_sweep_one, jobs)
    SWEEP.write_text(json.dumps(rows, indent=1) + "\n")
    for d in SWEEP_STARTS:
        for w in SWEEP_WARMTH:
            ok = [r for r in rows if r["design"] == d and r["warmth"] == w and r["met"]]
            best = max(ok, key=lambda r: r["least"]) if ok else None
            print(d, w, "none met" if best is None else
                  f"length {best['length']:.0f}, least {best['least']:.0f}, "
                  f"heat rise least {best['heat_rise']:.2f}")


def sweep_figure(path):
    """Least length over the observers against the least rise of the heat
    index, for the maps of the sweep whose conditions are met (the best of
    the starts at each setting), and for references."""
    import matplotlib.pyplot as plt
    rows = json.loads(SWEEP.read_text())
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    for d, mark, text in (("A", "o-", "lightness and heat rise together (A)"),
                          ("B", "s-", "heat rises as lightness falls (B)")):
        pts = []
        for w in SWEEP_WARMTH:
            ok = [r for r in rows if r["design"] == d and r["warmth"] == w and r["met"]]
            if ok:
                b = max(ok, key=lambda r: r["least"])
                pts.append((b["heat_rise"], b["least"]))
        ax.plot(*np.array(pts).T, mark, color=INK if d == "A" else MUTED, ms=5, lw=1.2,
                label=text)
    for name in ("grey", "cividis", "plasma", "viridis", "OrRd", "mono", "heatA-n", "heatB-n"):
        lut = table_of(name, None)
        a, c = assess(lut), readable.order_cues(lut)
        sign = np.sign(c["normal"]["dH"]) or 1.0
        x = min(sign * v["dH"] for v in c.values())
        mono = max(v["H_back"] for v in c.values()) < 0.1
        ax.plot(x, min(v["length"] for v in a.values()), "D" if mono else "x",
                color="#1f4e79", ms=5)
        ax.annotate(name, (x, min(v["length"] for v in a.values())), xytext=(4, 3),
                    textcoords="offset points", fontsize=8, color=INK,
                    fontweight=_weight(name))
    ax.set_xlabel("least rise of the heat index over the observers")
    ax.set_ylabel("least length over the observers")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="upper right", frameon=False)
    ax.set_title("Maps of monotone lightness, distance-monotone; references: diamond if the\n"
                 "heat index is monotone for every observer (less than 10 % back), cross if not",
                 fontsize=9, color=INK)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def order_table(names=None):
    """The table of section 8: length, locating tolerance, and the order
    cues (readable.order_cues) of each map, worst over the observers."""
    names = names or ORDER_MAPS
    print("| Map | L normal | L least | δ0 least | L* back | heat back | heat change "
          "normal | heat change least |")
    print("|---|---|---|---|---|---|---|---|")
    for name in names:
        lut = table_of(name, None)
        a = assess(lut)
        r = readable.readability(lut, (10.0,))
        c = readable.order_cues(lut)
        sign = np.sign(c["normal"]["dH"])
        print(f"| {name} | {a['normal']['length']:.0f} "
              f"| {min(v['length'] for v in a.values()):.0f} "
              f"| {_tol(min(v['locating_tolerance'] for v in r.values()))} "
              f"| {max(v['L_back'] for v in c.values()):.2f} "
              f"| {max(v['H_back'] for v in c.values()):.2f} "
              f"| {c['normal']['dH']:+.2f} "
              f"| {min(sign * v['dH'] for v in c.values()) * sign:+.2f} |")


def order_figure(path, names=None, width=1024, height=22, gap=16, label=150, cue=230):
    """For each map of `names` (ORDER_MAPS if None), four colour bars
    (normal and simulated protan, deutan and tritan vision) and, at the
    right, the path of the map in the plane of L* (across) and the heat
    index (up), drawn in the map's own colours for normal vision and in grey
    for the others."""
    from matplotlib.collections import LineCollection
    from hdrmaps_figures import _axes, _pixel_figure, simulate
    names = names or ORDER_MAPS
    W = label + width + 20 + cue + 10
    group = len(OBSERVERS) * height
    H = gap + len(names) * (group + gap) + 30
    fig = _pixel_figure(W, H)
    for r, name in enumerate(names):
        y0 = gap + r * (group + gap)
        lut = table_of(name, width)
        fig.text(6 / W, 1 - (y0 + group / 2) / H, name, ha="left", va="center", fontsize=12,
                 fontweight=_weight(name), color=INK)
        for c, kind in enumerate(OBSERVERS):
            y = y0 + c * height
            ax = _axes(fig, label, y, width, height, W, H)
            ax.imshow(simulate(lut, kind)[None], interpolation="nearest", aspect="auto")
            fig.text((label - 6) / W, 1 - (y + height / 2) / H, kind, ha="right",
                     va="center", fontsize=9, color=MUTED)
        ax = fig.add_axes([(label + width + 20) / W, 1 - (y0 + group) / H, cue / W, group / H])
        for kind in list(OBSERVERS)[::-1]:
            seen = simulate(lut, kind)
            pts = np.stack([readable.lab(seen)[:, 0], readable.heat(seen)], -1)
            if kind == "normal":
                seg = np.stack([pts[:-1], pts[1:]], 1)
                ax.add_collection(LineCollection(seg, colors=lut[:-1], linewidths=2.5))
                ax.plot(*pts[-1], "o", ms=4, color=INK)
            else:
                ax.plot(*pts.T, color="#9a9a9a", lw=0.8)
        ax.set_xlim(0, 100)
        ax.set_ylim(-1.8, 2.6)
        ax.tick_params(labelsize=7, colors=MUTED, length=2)
        if r < len(names) - 1:
            ax.set_xticklabels([])
        else:
            ax.set_xlabel("L*", fontsize=9, color=MUTED)
        ax.set_ylabel("heat", fontsize=8, color=MUTED, labelpad=1)
    fig.savefig(path, dpi=100)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("command", choices=["build", "table", "order", "sweep", "figures",
                                        "variants", "bounds", "ship"])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--tables", default=None)
    ap.add_argument("--out", default=str(ROOT / "docs/img"))
    args = ap.parse_args()
    if args.command == "build":
        build(args.names)
    elif args.command == "table":
        table(args.tables)
    elif args.command == "order":
        order_table()
    elif args.command == "sweep":
        sweep()
    elif args.command == "variants":
        variants()
    elif args.command == "bounds":
        bounds()
    elif args.command == "ship":
        ship()
    else:
        import matplotlib
        matplotlib.use("Agg")
        out = Path(args.out)
        bars_figure(out / "absolute_maps.png")
        lookup_figure(out / "absolute_maps_lookup.png")
        tradeoff_figure(out / "absolute_maps_tradeoff.png", args.tables)
        order_figure(out / "absolute_maps_order.png")
        if SWEEP.exists():
            sweep_figure(out / "absolute_maps_order_sweep.png")
        print("wrote the figures in", out)


if __name__ == "__main__":
    main()
