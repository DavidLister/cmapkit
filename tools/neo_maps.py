"""Table and figures of docs/neo-maps.md: lengthened versions of common maps.

Usage:

    python tools/absolute_maps.py build neo-viridis ...   # build the maps
    python tools/neo_maps.py table
    python tools/neo_maps.py figures [--out DIR]

The maps are the recipes of tools/absolute_maps.py whose names begin with
"neo-". table prints, for each map and its original, the measures of the
table of docs/order-maps.md.

figures draws, in docs/img, one figure for each group of NEO_GROUPS:
neo_maps.png for the sequential maps, neo_maps_diverging.png and
neo_maps_light.png. In each, every original stands above its neo version,
and each map is drawn as colour bars in normal and simulated
colour-deficient vision beside its path in the plane of L* and the heat
index. figures also draws neo_maps_ripple.png, a ramp with a ripple shown
through each sequential map.
"""

import argparse
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import absolute_maps as am  # noqa: E402
import order_maps as om  # noqa: E402

PAIRS = [(n[4:], n) for g in am.NEO_GROUPS.values() for n in g]
FILES = {"sequential": "neo_maps.png", "diverging": "neo_maps_diverging.png",
         "light to dark": "neo_maps_light.png"}


def _names(group):
    return [m for n in am.NEO_GROUPS[group] for m in (n[4:], n)]


def table():
    """The table of the note: for each map and its original, the lengths,
    the effective lengths at a tolerance of 5, the spread of the step and
    the range of J'."""
    print("| Map | L normal | L least | Le normal | Le least | Gain in Le least "
          "| p95/p5 | J' range | δ0 least |")
    print("|---|---|---|---|---|---|---|---|---|")
    for old, new in PAIRS:
        a, b = om.measures(am.table_of(old, None)), om.measures(am.table_of(new, None))
        for name, m in ((old, a), (new, b)):
            gain = (f"{min(b['eff5']) / min(a['eff5']) - 1:+.0%}" if name == new else "")
            tol = min(np.inf if v is None else v for v in m["tol"])
            print(f"| {name} | {m['L'][0]:.0f} | {min(m['L']):.0f} | {m['eff5'][0]:.0f} "
                  f"| {min(m['eff5']):.0f} | {gain} | {m['p95']:.2f} "
                  f"| {m['J'][0]:.0f} to {m['J'][1]:.0f} | {am._tol(tol)} |")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=["table", "figures"])
    ap.add_argument("--out", type=Path, default=ROOT / "docs/img")
    args = ap.parse_args()
    if args.command == "table":
        table()
    else:
        import matplotlib
        matplotlib.use("Agg")
        for group, f in FILES.items():
            am.order_figure(args.out / f, _names(group))
        om.ripple_figure(args.out / "neo_maps_ripple.png", _names("sequential"))
        print("wrote the figures in", args.out)


if __name__ == "__main__":
    main()
