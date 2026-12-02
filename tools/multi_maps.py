"""Figures and trials of the multi-diverging maps of cmapkit.multi.

Usage:

    python tools/multi_maps.py gallery [--out docs/img]
    python tools/multi_maps.py search [--bounds 2] [--out FILE]
    python tools/multi_maps.py mccp [--out FILE]
    python tools/multi_maps.py figures [--bounds 2] [--hues FILE] [--out DIR]
    python tools/multi_maps.py optimise [--bounds 2] [--hues FILE] [--out FILE]
    python tools/multi_maps.py around [--bounds 2] [--hues FILE] [--out FILE]

gallery draws docs/img/multi_maps.png: the maps of multi.multimap with its
default settings, in normal and simulated deutan vision, and two test
fields through them. search finds, for each scheme of multi.build, the
hues of the segments and pivot tints that make the worst observer's
ambiguous share least (multi.search_hues). mccp chooses the colours of the
MCCP maps (multi.mccp_colours) for one to six bounds. The other commands
are the trials reported to the author: figures draws each scheme at
emphasis 1 and 3; optimise lengthens each scheme by readable.lengthen;
around lengthens the light scheme with each point anchored near the
analytic curve. The trials found the analytic light scheme the best by
eye, and the optimised maps duller.
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from cmapkit import multi  # noqa: E402
from cmapkit.hdrmaps.measure import OBSERVERS  # noqa: E402
from cmapkit.space import linear_to_srgb, srgb_to_linear  # noqa: E402

BOUNDS = {1: [0.0], 2: [0.0, 1.0], 3: [-1.0, 0.0, 1.0], 4: [-1.0, 0.0, 1.0, 2.0]}


def simulate(rgb, kind):
    m = OBSERVERS[kind].matrix()
    return np.clip(linear_to_srgb(np.clip(srgb_to_linear(rgb) @ m.T, 0, 1)), 0, 1)


def field(bounds, n=300):
    """A test field: a ramp across the bounds with ripples, bumps and a
    long tail on each side."""
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    lo, hi = bounds[0], bounds[-1]
    span = max(hi - lo, 1.0)
    f = lo + (hi - lo) * (x + 0.6) / 1.2
    f += 0.15 * span * np.sin(5 * np.pi * y) * np.exp(-4 * x ** 2)
    f += 2.5 * span * np.exp(-((x - 0.75) ** 2 + (y - 0.5) ** 2) / 0.02)
    f -= 2.5 * span * np.exp(-((x + 0.75) ** 2 + (y + 0.5) ** 2) / 0.02)
    f += 0.04 * span * np.sin(40 * np.pi * y)
    return f


def figures(hues, n_bounds, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    bounds = BOUNDS[n_bounds]
    data = field(bounds)
    kinds = list(OBSERVERS)
    rows = [(s, e) for s in multi.SCHEMES for e in (1.0, 3.0)]
    fig = plt.figure(figsize=(16, 3.0 * len(rows)))
    gs = fig.add_gridspec(len(rows), 4, width_ratios=[3.2, 1, 1, 1], wspace=0.25, hspace=0.45)
    for r, (scheme, e) in enumerate(rows):
        h = hues.get(scheme, {})
        m = multi.build(n_bounds, scheme, hues=h.get("hues"), tints=h.get("tints"), emphasis=e)
        a = multi.ambiguity(m, tolerances=(10.0,))
        sub = gs[r, 0].subgridspec(len(kinds), 1, hspace=0.15)
        x = np.linspace(0, 1, 600)
        for i, k in enumerate(kinds):
            ax = fig.add_subplot(sub[i])
            strip = simulate(m(x), k)[None]
            ax.imshow(np.repeat(strip, 12, 0), aspect="auto", extent=(0, 1, 0, 1))
            # Ambiguous zones at a tolerance of 10, as a bar beneath.
            amb = _ambiguous_mask(m, k, 10.0, x)
            ax.fill_between(x, -0.35, -0.05, where=amb, color="k", step="mid")
            ax.set_ylim(-0.4, 1)
            for p in m.pivots:
                ax.axvline(p, color="k", lw=0.6, ls=":")
            ax.set_yticks([])
            ax.set_xticks([])
            r_ = a[k]
            amb = 100 * r_["ambiguous"][10.0]
            ax.text(1.01, 0.5, f"{k}: L {r_['length']:.0f}, amb {amb:.0f}%",
                    transform=ax.transAxes, va="center", fontsize=8)
            if i == 0:
                hs = np.round(m.settings["hues"]).astype(int).tolist()
                ax.set_title(f"{scheme}, emphasis {e:g}; hues {hs}, "
                             f"tints {np.round(m.settings['tints']).astype(int).tolist()}",
                             fontsize=9, loc="left")
        cmap = m.colormap()
        for c, (mode, kind) in enumerate([("range", "normal"), ("saturate", "normal"),
                                          ("saturate", "deutan")]):
            ax = fig.add_subplot(gs[r, c + 1])
            norm = m.norm(bounds, mode=mode, scale=1.0)
            rgb = cmap(norm(data))[..., :3]
            ax.imshow(simulate(rgb.reshape(-1, 3), kind).reshape(rgb.shape))
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_title(f"{mode}, {kind}", fontsize=8)
            if c == 1:
                sm = matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap)
                sm.set_array(data)
                cb = fig.colorbar(sm, ax=ax, fraction=0.046, pad=0.02, extend="both")
                cb.set_ticks(sorted(set(bounds + [bounds[0] - 2, bounds[-1] + 2])))
                cb.ax.tick_params(labelsize=7)
    path = Path(out) / f"multi_maps_{n_bounds}.png"
    fig.savefig(path, dpi=80, bbox_inches="tight")
    print(path)


def _ambiguous_mask(m, kind, tol, x):
    from cmapkit.space import Space
    from cmapkit.hdrmaps.paths import PATH_VIEW
    idx = np.clip(np.round(x * (len(m.lut) - 1)), 0, len(m.lut) - 1).astype(int)
    seg = m.segment[idx]
    u = Space(PATH_VIEW, (OBSERVERS[kind],)).coords(m.lut[idx])[0]
    d = np.linalg.norm(u[:, None] - u[None], axis=-1)
    return np.where(seg[:, None] != seg[None], d, np.inf).min(axis=1) < tol


J_RANGE = (25.0, 95.0)


def _optimise_one(job):
    """Lengthen the uniform prototype of a scheme by readable.lengthen, with
    the lightness turning at the places of multi.flips and the whole map
    locatable to `tol` (which keeps the segments apart down to it)."""
    sys.path.insert(0, str(ROOT / "tools"))
    import absolute_maps as am
    scheme, n_bounds, h, tol = job
    m0 = multi.build(n_bounds, scheme, hues=h.get("hues"), tints=h.get("tints"), j_range=J_RANGE)
    settings = dict(tolerance=tol, peak=multi.flips(scheme, m0.pivots), j_range=J_RANGE)
    x = m0.lut
    for m, turn in ((40, 90.0), (60, 30.0)):
        x, info, kw = am.lengthened(x, [m], dict(settings, turn=turn), rounds=40)
    piv = [round(p * 59) / 59 for p in m0.pivots]
    short = {k: float(info[k]) for k in ("step_dev", "locate", "light", "slow")}
    return dict(scheme=scheme, tolerance=tol, points=np.round(x, 6).tolist(), pivots=piv,
                length=float(info["length"]), shortfalls=short, step=float(info["step"]))


def optimise(hues, n_bounds, out, tolerances=(10.0, 20.0)):
    from multiprocessing import Pool
    jobs = [(s, n_bounds, hues.get(s, {}), t) for s in multi.SCHEMES for t in tolerances]
    res = []
    with Pool(len(jobs)) as pool:
        for r in pool.imap_unordered(_optimise_one, jobs):
            print(r["scheme"], r["tolerance"], f"length {r['length']:.0f}", r["shortfalls"],
                  flush=True)
            res.append(r)
    Path(out).write_text(json.dumps(res))


def _around_one(job):
    """Lengthen the uniform light-pivot prototype by readable.lengthen with
    each point held within `anchor` of its place (in sRGB), the lightness
    turning at the places of multi.flips, and no locating condition."""
    sys.path.insert(0, str(ROOT / "tools"))
    import absolute_maps as am
    from cmapkit.hdrmaps.curve import resample_equal
    n_bounds, h, anchor, m = job
    m0 = multi.build(n_bounds, "light", hues=h.get("hues"), tints=h.get("tints"),
                     j_range=J_RANGE)
    x = resample_equal(m0.lut, m)
    settings = dict(am.COMMON, peak=multi.flips("light", m0.pivots), j_range=J_RANGE,
                    turn=30.0, anchor=anchor)
    last = 0.0
    for k in range(40):
        x, info = am.readable.lengthen(x, tolerance=0.0, iters=60, **settings)
        if k > 3 and info["length"] < 1.001 * last:
            break
        last = info["length"]
    piv = [round(p * (m - 1)) / (m - 1) for p in m0.pivots]
    short = {k: float(info[k]) for k in ("step_dev", "light", "slow")}
    return dict(n_bounds=n_bounds, anchor=anchor, points=np.round(x, 6).tolist(), pivots=piv,
                length=float(info["length"]), shortfalls=short)


def around(hues, n_bounds, out, anchors=(0.05, 0.1, 0.2), m=60):
    from multiprocessing import Pool
    jobs = [(n_bounds, hues.get("light", {}), a, m) for a in anchors]
    res = []
    with Pool(len(jobs)) as pool:
        for r in pool.imap_unordered(_around_one, jobs):
            print(r["anchor"], f"length {r['length']:.0f}", r["shortfalls"], flush=True)
            res.append(r)
    Path(out).write_text(json.dumps(sorted(res, key=lambda r: r["anchor"])))


def speed_figure(maps, path, bounds):
    """Each map of `maps` (label, MultiMap) as colour bars for the four
    observers, its speed along the bar for each, and the test field in
    normal and deutan vision."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    data = field(bounds)
    kinds = list(OBSERVERS)
    colours = {"normal": "k", "protan": "tab:red", "deutan": "tab:green", "tritan": "tab:blue"}
    fig, axs = plt.subplots(len(maps), 4, figsize=(17, 2.3 * len(maps)),
                            gridspec_kw=dict(width_ratios=[3, 3, 1, 1], wspace=0.12,
                                             hspace=0.45))
    x = np.linspace(0, 1, 600)
    for (label, m), ax in zip(maps, np.atleast_2d(axs)):
        strip = np.concatenate([np.repeat(simulate(m(x), k)[None], 6, 0) for k in kinds])
        ax[0].imshow(strip, aspect="auto", extent=(0, 1, 0, 1))
        ax[0].set_yticks([])
        ax[0].set_xticks([])
        ax[0].set_title(label, fontsize=8, loc="left")
        xs, v = multi.speed(m)
        for k in kinds:
            ax[1].plot(xs, v[k], color=colours[k], lw=0.9, label=k)
        for p in m.pivots:
            ax[0].axvline(p, color="k", lw=0.6, ls=":")
            ax[1].axvline(p, color="0.6", lw=0.6, ls=":")
        ax[1].set_yscale("log")
        ax[1].set_xlim(0, 1)
        ax[1].tick_params(labelsize=7)
        ax[1].set_ylabel("speed", fontsize=7)
        a = multi.ambiguity(m, tolerances=(10.0,))
        ax[1].set_title("  ".join(f"{k[:3]} L {r['length']:.0f}, "
                                  f"amb {100 * r['ambiguous'][10.0]:.0f}%"
                                  for k, r in a.items()), fontsize=7, loc="left")
        cm = m.colormap()
        for c, kind in enumerate(["normal", "deutan"]):
            rgb = cm(m.norm(bounds, mode="saturate")(data))[..., :3]
            ax[c + 2].imshow(simulate(rgb.reshape(-1, 3), kind).reshape(rgb.shape))
            ax[c + 2].set_xticks([])
            ax[c + 2].set_yticks([])
            ax[c + 2].set_title(kind, fontsize=7)
    np.atleast_2d(axs)[0, 1].legend(fontsize=6, ncol=4, loc="upper center")
    fig.savefig(path, dpi=80, bbox_inches="tight")
    print(path)


def _mccp_one(job):
    nb, pivots, turn = job
    seg, piv = multi.mccp_colours(nb, pivots=pivots, verbose=True, turn=turn,
                                  j_pivot=multi.J_PIVOT["mccp"], j_max=multi.J_MAX)
    return dict(n_bounds=nb, pivots_from=pivots, turn=turn, segments=np.round(seg, 6).tolist(),
                pivots=np.round(piv, 6).tolist())


def mccp(out, counts=(1, 2, 3, 4, 5, 6), pivots=("search",), turn=0.0):
    """Segment and pivot colours from MCCP for each number of bounds, with
    the pivot tints searched or from MCCP (multi.mccp_colours)."""
    from multiprocessing import Pool
    jobs = [(nb, pv, turn) for nb in counts for pv in pivots]
    with Pool(len(jobs)) as pool:
        res = pool.map(_mccp_one, jobs)
    Path(out).write_text(json.dumps(res, indent=1))


def gallery(out):
    """docs/img/multi_maps.png: every default map of multi.multimap as a bar
    in normal vision above a thinner bar in simulated deutan vision, with
    two test fields."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = [("hues", nb) for nb in sorted(multi.LIGHT_HUES)]
    rows += [("mccp", nb) for nb in sorted(multi.MCCP_COLOURS)]
    fig = plt.figure(figsize=(13, 0.62 * len(rows) + 0.6))
    gs = fig.add_gridspec(len(rows), 2, width_ratios=[2.2, 1], wspace=0.08, hspace=0.55)
    x = np.linspace(0, 1, 800)
    for r, (colours, nb) in enumerate(rows):
        cmap, norm = multi.multimap(list(range(nb)), colours=colours)
        ax = fig.add_subplot(gs[r, 0])
        rgb = cmap(x)[:, :3]
        strip = np.concatenate([np.repeat(rgb[None], 8, 0),
                                np.ones((1, len(x), 3)),
                                np.repeat(simulate(rgb, "deutan")[None], 4, 0)])
        ax.imshow(strip, aspect="auto", extent=(0, 1, 0, 1))
        for p in norm.pivots:
            ax.plot([p, p], [1.0, 1.25], color="k", lw=0.8, clip_on=False)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_title(f"colours='{colours}', {nb} bound{'s' if nb > 1 else ''}", fontsize=8,
                     loc="left", pad=2)
    examples = [("hues", [0.0, 1.0]), ("mccp", [-1.0, 0.0, 1.0])]
    sub = gs[:, 1].subgridspec(2, 1, hspace=0.25)
    for k, (colours, bounds) in enumerate(examples):
        ax = fig.add_subplot(sub[k])
        cmap, norm = multi.multimap(bounds, colours=colours, mode="saturate")
        im = ax.imshow(field(bounds), cmap=cmap, norm=norm)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(f"multimap({bounds}, colours='{colours}', mode='saturate')", fontsize=8)
        cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.02, extend="both")
        cb.set_ticks(sorted(set(bounds + [bounds[0] - 2, bounds[-1] + 2])))
        cb.ax.tick_params(labelsize=7)
    path = Path(out) / "multi_maps.png"
    fig.savefig(path, dpi=90, bbox_inches="tight")
    print(path)


def _pairs_solve(job):
    from cmapkit.mccp import palette
    nb, rho = job
    rgb = palette(2 * nb, mode="image", pair_scale=multi.pair_scale(nb, rho)).rgb
    return (nb, rho), rgb


def _pairs_arrange(job):
    (nb, rho), rgb, same = job
    segs, score = multi.arrange_pairs(rgb, nb, same_lightness=same)
    return dict(n_bounds=nb, rho=rho, same_lightness=same, score=score,
                segments=[np.round(np.asarray(c), 6).tolist() for c in segs])


def pairs(out, counts=(1, 2, 3, 4, 5, 6), rhos=(0.25, 0.4, 0.6)):
    """MCCP turn pairs (multi.pair_scale, multi.arrange_pairs) for each number
    of bounds and pair ratio rho, with the pairs free in lightness and held
    to one lightness."""
    from multiprocessing import Pool
    with Pool(24) as pool:
        solved = pool.map(_pairs_solve, [(nb, r) for nb in counts for r in rhos])
        jobs = [(key, rgb, same) for key, rgb in solved for same in (False, True)]
        res = pool.map(_pairs_arrange, jobs)
    Path(out).write_text(json.dumps(res, indent=1))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["gallery", "search", "figures", "optimise", "around",
                                   "mccp", "pairs"])
    p.add_argument("--bounds", type=int, default=2)
    p.add_argument("--hues", default=None)
    p.add_argument("--out", default=".")
    p.add_argument("--emphasis", type=float, default=3.0)
    args = p.parse_args()
    if args.cmd == "search":
        res = {}
        for s in multi.SCHEMES:
            h, t, v = multi.search_hues(args.bounds, s, emphasis=args.emphasis, starts=3)
            res[s] = dict(hues=h, tints=t, score=v)
            print(s, res[s], flush=True)
        Path(args.out).write_text(json.dumps(res, indent=1))
    elif args.cmd == "pairs":
        pairs(args.out)
    elif args.cmd == "gallery":
        gallery(args.out)
    elif args.cmd == "mccp":
        mccp(args.out)
    elif args.cmd == "around":
        hues = json.loads(Path(args.hues).read_text()) if args.hues else {}
        around(hues, args.bounds, args.out)
    elif args.cmd == "optimise":
        hues = json.loads(Path(args.hues).read_text()) if args.hues else {}
        optimise(hues, args.bounds, args.out)
    else:
        hues = json.loads(Path(args.hues).read_text()) if args.hues else {}
        figures(hues, args.bounds, args.out)


if __name__ == "__main__":
    main()
