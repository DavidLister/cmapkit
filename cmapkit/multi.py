"""Multi-diverging colour maps.

A multi-diverging map serves data with N critical values b_1 < ... < b_N,
the bounds, which divide the line of the data into N + 1 segments; the
first runs to minus infinity and the last to plus infinity. The map is to
show from the colour alone in which segment a value lies, and the order of
values within a segment.

Let x in [0, 1] be the place on the colour bar. The bounds stand at the
places p_1 < ... < p_N, the pivots. The colour of segment k is built in
CAM16-UCS (under PATH_VIEW) from three profiles along the segment: the
lightness J', a chroma drawn towards a hue h_k of the segment, and a light
tint of each pivot. Three schemes of lightness are offered.

- light: every pivot is light, and each segment darkens away from its
  pivots, as a diverging map darkens away from its middle. An inner segment
  is light at both ends and darkest in its middle, and its hue turns by
  `turn` degrees across it so that its two halves differ.
- alternating: the pivots are light and dark in turn, and the lightness is
  monotone within each segment.
- monotone: the lightness rises over the whole map, and the pivots are
  marked by the change of hue alone.

The colour is continuous through each pivot. The pivots are given tints of
different hue so that the colours near one pivot differ from those near
another; with neutral pivots, values near 0 and near 1 would both be shown
in the same light grey.

The speed of the map, the colour difference per unit of x, is

    v(x) = V [1 + (e - 1) exp(-(d(x) / w)^2)],                    (1)

where d(x) is the distance from x to the nearest pivot, e = `emphasis` is
the ratio of the speed at a pivot to the speed far from one, w = `width`
is a fraction of the bar, and V is a constant. A second form,

    v(x) = V [1 + (e - 1) w / (d(x) + w)],                         (1a)

falls as 1 / d away from a pivot, so that the colour difference from the
pivot grows as the logarithm of the distance, log(1 + d / w), near it. As w
tends to 0 with (e - 1) w held, (1a) tends to a jump at the pivot. (1a) is
the default. With e = 1 the map is uniform. With e > 1 the colour leaves
a pivot faster, so that the part of the bar near a pivot in which the
segment of a value cannot be told is narrower, at the cost of speed
elsewhere.

The measure of segment identification (ambiguity), which is exploratory
and untested with readers, is the share of the bar at which the colour
lies within a colour difference delta of some colour of another segment,
for each observer. A value there cannot be
assigned to its segment by a reader who matches colours to within delta.
Near every pivot such a zone is unavoidable, since the colour is
continuous; its width is roughly 2 delta / (v sin theta), where theta is the
angle between the directions in which the two segments leave the pivot.

The data are carried to the bar by a piecewise mapping (norm): linear
between the bounds, and beyond the outer bounds either linear to the
limits of the data, as matplotlib's TwoSlopeNorm does, or saturating,

    s = d / (d + c),                                                (2)

where d is the distance of a value beyond the outer bound, c a scale in
the units of the data, and s the fraction of the outer part of the bar.
Under (2) every finite value has a colour, and the colour approaches the
end of the map as the value tends to infinity.

The function multimap gives the light scheme for one to four bounds, with
stored hues, as a matplotlib colormap and norm; its speed e and width w are
chosen at each call, since the speed only reparameterises a fixed curve:

    cmap, norm = cmapkit.multi.multimap([0, 1], speed=12)
    plt.imshow(data, cmap=cmap, norm=norm)
"""

from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np

from .hdrmaps.measure import OBSERVERS
from .hdrmaps.paths import PATH_VIEW
from .hdrmaps.readable import distance_matrix, locating_tolerance
from .space import CAM16UCS, Space, linear_to_srgb

SCHEMES = ("light", "alternating", "monotone")


def _in_gamut(ucs, u, eps=1e-6):
    with np.errstate(invalid="ignore"):
        lin = ucs.to_linear(u)
    return np.all((lin >= -eps) & (lin <= 1 + eps), axis=-1)


def clip_chroma(ucs, u, iters=30):
    """u (n, 3) in CAM16-UCS with a', b' scaled towards the grey axis, at
    constant J', until each colour lies in the sRGB gamut."""
    u = np.array(u, float)
    bad = ~_in_gamut(ucs, u)
    if not bad.any():
        return u
    v = u[bad]
    lo, hi = np.zeros(len(v)), np.ones(len(v))
    for _ in range(iters):
        mid = (lo + hi) / 2
        w = v.copy()
        w[:, 1:] *= mid[:, None]
        ok = _in_gamut(ucs, w)
        lo, hi = np.where(ok, mid, lo), np.where(ok, hi, mid)
    v[:, 1:] *= lo[:, None]
    u[bad] = v
    return u


def max_chroma(ucs, jp, h):
    """The greatest M' in the sRGB gamut at lightness J' and hue h (degrees)."""
    jp, h = np.broadcast_arrays(np.asarray(jp, float), np.asarray(h, float))
    hr = np.radians(h.ravel())
    u = np.stack([jp.ravel() / ucs.K_L, 120 * np.cos(hr), 120 * np.sin(hr)], -1)
    return np.hypot(*clip_chroma(ucs, u)[:, 1:].T).reshape(jp.shape)


def _levels(scheme, n_bounds, j_range, start):
    """J' at the low end, at each pivot and at the high end."""
    lo, hi = j_range
    if scheme == "light":
        piv = np.full(n_bounds, hi)
        return lo, piv, lo
    if scheme == "alternating":
        light = (np.arange(n_bounds) % 2 == 0) == (start == "light")
        piv = np.where(light, hi, lo)
        return (lo if light[0] else hi), piv, (lo if light[-1] else hi)
    if scheme == "monotone":
        piv = lo + (hi - lo) * np.arange(1, n_bounds + 1) / (n_bounds + 1)
        return lo, piv, hi
    raise ValueError(f"scheme must be one of {SCHEMES}, not {scheme!r}")


def default_hues(n_bounds):
    """Hues of the segments from blue (low) to red (high), through green
    and yellow, in CAM16 hue angle (degrees)."""
    return list(np.linspace(260.0, 25.0, n_bounds + 1))


@dataclass
class MultiMap:
    """A multi-diverging map: lut (n, 3) sRGB at equal steps of the bar,
    the pivots (places of the bounds on the bar), and the segment of each
    entry of the lut."""
    lut: np.ndarray
    pivots: np.ndarray
    segment: np.ndarray
    settings: dict = field(default_factory=dict)

    def __call__(self, x):
        idx = np.clip(np.round(np.asarray(x, float) * (len(self.lut) - 1)), 0,
                      len(self.lut) - 1).astype(int)
        return self.lut[idx]

    def colormap(self, name="multi"):
        from matplotlib.colors import ListedColormap
        return ListedColormap(self.lut, name=name)

    def norm(self, bounds, mode="range", scale=None, vmin=None, vmax=None):
        """A matplotlib norm that puts the bounds at the pivots of this map."""
        return multi_norm(bounds, self.pivots, mode, scale, vmin, vmax)


def _segment_curve(ucs, k, n_bounds, scheme, levels, hues, tint_ab, fill, turn, dip, m):
    """Dense colours (m, 3) in CAM16-UCS along segment k, from left to right."""
    lo_end, piv, hi_end = levels
    tau = np.linspace(0, 1, m)
    left_pivot, right_pivot = k > 0, k < n_bounds
    jl = piv[k - 1] if left_pivot else lo_end
    jr = piv[k] if right_pivot else hi_end
    if left_pivot and right_pivot:
        f = np.sin(np.pi * tau)
        h = hues[k] + turn * (tau - 0.5)
        if scheme == "light":
            jp = jl - (jl - dip) * np.sin(np.pi * tau)
        else:
            jp = jl + (jr - jl) * tau
    else:
        dist = 1 - tau if right_pivot else tau          # 0 at the pivot, 1 at the end
        f = np.sin(np.pi / 2 * dist)
        h = np.full(m, float(hues[k]))
        jp = jl + (jr - jl) * tau
    mmax = max_chroma(ucs, jp, h)
    hr = np.radians(h)
    ab = (fill * f * mmax)[:, None] * np.stack([np.cos(hr), np.sin(hr)], -1)
    if left_pivot:
        ab += (1 - tau)[:, None] * tint_ab[k - 1]
    if right_pivot:
        ab += tau[:, None] * tint_ab[k]
    u = np.column_stack([jp / ucs.K_L, ab])
    return clip_chroma(ucs, u)


def _speed_shape(xl, wk, left_pivot, right_pivot, emphasis, width, profile="inverse"):
    d = np.full_like(xl, np.inf)
    if left_pivot:
        d = np.minimum(d, xl)
    if right_pivot:
        d = np.minimum(d, wk - xl)
    if profile == "gauss":
        return 1 + (emphasis - 1) * np.exp(-(d / width) ** 2)
    if profile == "inverse":
        return 1 + (emphasis - 1) * width / (d + width)
    raise ValueError(f"profile must be 'inverse' or 'gauss', not {profile!r}")


def build(n_bounds=2, scheme="light", hues=None, tints=None, tint=8.0, j_range=(25.0, 95.0),
          dip=None, start="light", fill=0.85, turn=30.0, emphasis=1.0, width=0.03,
          profile="inverse", widths=None, view=PATH_VIEW, n=1024, dense=400):
    """Build a multi-diverging map with `n_bounds` bounds.

    scheme: 'light', 'alternating' or 'monotone' (module docstring).
    hues: the hue angles (degrees) of the N + 1 segments, from the low end.
    tints: the hue angles of the N pivot tints; tint: their M'. tint = 0
        gives neutral pivots.
    j_range: (low, high) J'. dip: the J' of the middle of an inner segment
        under 'light' (default: midway). start: 'light' or 'dark', the first
        pivot under 'alternating'.
    fill: the chroma of a segment as a fraction of the gamut's greatest.
    turn: the hue turn (degrees) across an inner segment.
    emphasis, width, profile: e, w and the form of the speed, equation (1)
        ('gauss') or (1a) ('inverse').
    widths: the shares of the bar given to the segments; by default they are
        chosen so that the speed far from the pivots is the same in every
        segment.
    """
    if n_bounds < 1:
        raise ValueError("A multi-diverging map needs at least one bound")
    ucs = CAM16UCS(view)
    hues = default_hues(n_bounds) if hues is None else list(hues)
    if len(hues) != n_bounds + 1:
        raise ValueError(f"{n_bounds} bounds need {n_bounds + 1} hues, not {len(hues)}")
    if tints is None:
        tints = [(hues[k] + hues[k + 1]) / 2 for k in range(n_bounds)]
    tr = np.radians(np.asarray(tints, float))
    tint_ab = tint * np.stack([np.cos(tr), np.sin(tr)], -1)
    levels = _levels(scheme, n_bounds, j_range, start)
    dip = (j_range[0] + j_range[1]) / 2 if dip is None else dip
    curves = [_segment_curve(ucs, k, n_bounds, scheme, levels, hues, tint_ab, fill, turn, dip,
                             dense) for k in range(n_bounds + 1)]
    m = _assemble(ucs, curves, emphasis, width, widths, n, profile)
    m.settings = dict(n_bounds=n_bounds, scheme=scheme, hues=[float(h) for h in hues],
                      tints=[float(t) for t in tints], tint=tint, j_range=tuple(j_range), dip=dip,
                      start=start, fill=fill, turn=turn, **m.settings)
    return m


def flips(scheme, pivots):
    """The places at which the lightness turns under a scheme (the `peak`
    of readable.lengthen): the pivots, and under 'light' the middle of each
    inner segment; None under 'monotone'."""
    p = list(pivots)
    if scheme == "monotone":
        return None
    if scheme == "alternating":
        return p
    return sorted(p + [(a + b) / 2 for a, b in zip(p[:-1], p[1:])])


def from_curve(rgb, pivots, emphasis=1.0, width=0.03, widths=None, view=PATH_VIEW, n=1024,
               per=50, profile="inverse"):
    """A MultiMap from a curve through the colours rgb (m, 3), joined by
    straight segments in CAM16-UCS, with the pivots at the given fractions
    of its length in normal vision (as for a map made by
    readable.lengthen, whose steps are equal). emphasis, width, profile, widths:
    as for build."""
    ucs = CAM16UCS(view)
    u = ucs(np.asarray(rgb, float))
    s = np.linspace(0, len(u) - 1, (len(u) - 1) * per + 1)
    dense = np.stack([np.interp(s, np.arange(len(u)), u[:, j]) for j in range(3)], -1)
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(dense, axis=0), axis=1))])
    cuts = np.concatenate([[0], np.asarray(pivots, float) * arc[-1], [arc[-1]]])
    curves = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        t = np.linspace(a, b, 400)
        curves.append(np.stack([np.interp(t, arc, dense[:, j]) for j in range(3)], -1))
    return _assemble(ucs, curves, emphasis, width, widths, n, profile)


def _assemble(ucs, curves, emphasis, width, widths, n, profile="inverse"):
    """The MultiMap of segments given as dense curves in CAM16-UCS, with the
    speed of equation (1)."""
    n_bounds = len(curves) - 1
    arcs = [np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
            for c in curves]
    L = np.array([a[-1] for a in arcs])
    sides = [(k > 0, k < n_bounds) for k in range(n_bounds + 1)]

    if widths is None:
        W = L / L.sum()
        for _ in range(30):
            G = np.array([_speed_shape(np.linspace(0, W[k], 4000), W[k], *sides[k], emphasis,
                                       width, profile).mean() for k in range(n_bounds + 1)])
            W_new = L / G
            W_new /= W_new.sum()
            if np.abs(W_new - W).max() < 1e-9:
                break
            W = W_new
    else:
        W = np.asarray(widths, float) / np.sum(widths)
    edges = np.concatenate([[0], np.cumsum(W)])
    edges[-1] = 1.0

    x = np.linspace(0, 1, n)
    seg = np.clip(np.searchsorted(edges, x, side="right") - 1, 0, n_bounds)
    u = np.empty((n, 3))
    for k in range(n_bounds + 1):
        xl = np.linspace(0, W[k], 8000)
        g = _speed_shape(xl, W[k], *sides[k], emphasis, width, profile)
        cum = np.concatenate([[0], np.cumsum((g[1:] + g[:-1]) / 2 * np.diff(xl))])
        sel = seg == k
        frac = np.interp(x[sel] - edges[k], xl, cum / cum[-1])
        target = frac * L[k]
        u[sel] = np.stack([np.interp(target, arcs[k], curves[k][:, j]) for j in range(3)], -1)
    lut = np.clip(linear_to_srgb(np.clip(ucs.to_linear(u), 0, 1)), 0, 1)
    settings = dict(emphasis=emphasis, width=width, profile=profile, widths=[float(w) for w in W],
                    segment_lengths=[float(v) for v in L])
    return MultiMap(lut, edges[1:-1].copy(), seg, settings)


def speed(m, samples=1024, smooth=5, view=PATH_VIEW, observers=tuple(OBSERVERS.values())):
    """The speed of a MultiMap along its bar for each observer: the colour
    difference per unit of the bar, from `samples` entries, averaged over
    `smooth` neighbouring steps. Returns (x, {kind: speed})."""
    x = np.linspace(0, 1, samples)
    us = Space(view, observers).coords(m(x))
    out = {}
    k = np.ones(smooth) / smooth
    for o, u in zip(observers, us):
        v = np.linalg.norm(np.diff(u, axis=0), axis=1) * (samples - 1)
        out[o.kind] = np.convolve(v, k, mode="same") / np.convolve(np.ones_like(v), k, mode="same")
    return (x[1:] + x[:-1]) / 2, out


def _jab(ucs, rgb):
    """sRGB (n, 3) to (J', a', b')."""
    u = ucs(np.atleast_2d(np.asarray(rgb, float)))
    return np.column_stack([u[:, 0] * ucs.K_L, u[:, 1:]])


def _turned(c, deg):
    """The colour (J', a', b') turned in hue by deg degrees."""
    r = np.radians(deg)
    a, b = c[1], c[2]
    return np.array([c[0], a * np.cos(r) - b * np.sin(r), a * np.sin(r) + b * np.cos(r)])


def pivot_colours(tints, tint=8.0, j=95.0, view=PATH_VIEW):
    """Light pivot colours (sRGB) of lightness J' = j and chroma M' = tint
    at the hue angles `tints` (degrees)."""
    ucs = CAM16UCS(view)
    h = np.radians(np.asarray(tints, float))
    u = np.column_stack([np.full(len(h), j / ucs.K_L), tint * np.cos(h), tint * np.sin(h)])
    return np.clip(linear_to_srgb(np.clip(ucs.to_linear(clip_chroma(ucs, u)), 0, 1)), 0, 1)


def build_from_colours(segments, pivots, turn=30.0, j_end=25.0, end_fill=0.85, emphasis=12.0,
                       width=0.004, profile="inverse", widths=None, view=PATH_VIEW, n=1024,
                       per=64, j_pivot=None, j_max=None):
    """A multi-diverging map through given colours: segments (N + 1, 3) and
    pivots (N, 3) in sRGB, from the low end.

    Each inner segment runs from its left pivot through its colour to its
    right pivot; with `turn` not zero it passes the colour turned in hue by
    -turn/2 and then +turn/2, so that its two halves differ in hue as well
    as in the tints they approach. A turn near a boundary between named
    hues (yellow and green, say) makes one segment look like two, so the
    MCCP colours of multimap are used with no turn. Each outer segment runs
    from its pivot through its colour to a dark shade of the same hue at
    the end, of lightness J' = j_end (or 10 below the colour, if that is
    darker) and chroma `end_fill` of the gamut's greatest. The corners are
    joined by a centripetal Catmull-Rom spline in CAM16-UCS, and the speed
    is that of build.

    j_pivot sets the lightness J' of every pivot, and j_max is the greatest
    J' of a segment colour; each keeps its hue and chroma as far as the
    gamut allows. Both soften a map whose light colours are glaring."""
    ucs = CAM16UCS(view)
    S, P = _jab(ucs, segments), _jab(ucs, pivots)
    if j_pivot is not None:
        P[:, 0] = j_pivot
    if j_max is not None:
        S[:, 0] = np.minimum(S[:, 0], j_max)
    for c in (S, P):
        u = c.copy()
        u[:, 0] /= ucs.K_L
        u = clip_chroma(ucs, u)
        c[:, 1:] = u[:, 1:]
    nb = len(P)
    if len(S) != nb + 1:
        raise ValueError(f"{nb} pivots need {nb + 1} segment colours, not {len(S)}")
    j_black = float(_jab(ucs, [[0.0, 0.0, 0.0]])[0, 0])

    def end(c):
        je = max(min(j_end, c[0] - 10.0), j_black + 2.0)
        h = np.degrees(np.arctan2(c[2], c[1]))
        mm = end_fill * float(max_chroma(ucs, je, h))
        return np.array([je, mm * np.cos(np.radians(h)), mm * np.sin(np.radians(h))])

    from .hdrmaps.paths import _catmull_rom
    curves = []
    for k in range(nb + 1):
        c = S[k]
        if k == 0:
            pts = [end(c), c, P[0]]
        elif k == nb:
            pts = [P[-1], c, end(c)]
        elif turn:
            pts = [P[k - 1], _turned(c, -turn / 2), _turned(c, turn / 2), P[k]]
        else:
            pts = [P[k - 1], c, P[k]]
        u = np.array(pts, float)
        u[:, 0] /= ucs.K_L
        curves.append(clip_chroma(ucs, _catmull_rom(u, per)))
    m = _assemble(ucs, curves, emphasis, width, widths, n, profile)
    m.settings = dict(segments=np.round(segments, 6).tolist(), pivots=np.round(pivots, 6).tolist(),
                      turn=turn, j_end=j_end, end_fill=end_fill, **m.settings)
    return m


def _score(m, tolerance=10.0, samples=300):
    v = np.array([r["ambiguous"][tolerance] for r in
                  ambiguity(m, tolerances=(tolerance,), samples=samples).values()])
    return float(v.max() + 0.1 * v.mean())


def mccp_colours(n_bounds, pivots="search", tint=8.0, step=15.0, sweeps=3, palette_kw=None,
                 verbose=False, **kwargs):
    """Colours for build_from_colours chosen by MCCP (cmapkit.palette in
    mode 'image', which keeps colours apart for the protan, deutan and
    tritan observers).

    pivots: 'search', for N + 1 segment colours from MCCP and light pivot
        tints of M' = tint whose hues are searched; or 'mccp', for one
        palette of 2N + 1 colours whose N lightest are the pivots.
    The order of the colours along the map is the one, of all orders, that
    makes the worst observer's ambiguous share at a tolerance of 10 least
    (mean over observers to break ties). Returns (segments, pivots) in sRGB.
    """
    from itertools import permutations
    from .mccp import palette
    kw = dict(mode="image", **(palette_kw or {}))
    ns = n_bounds + 1
    if pivots == "mccp":
        rgb = palette(ns + n_bounds, **kw).rgb
        light = np.argsort(_jab(CAM16UCS(PATH_VIEW), rgb)[:, 0])
        seg, piv = rgb[light[:ns]], rgb[light[ns:]]
        best = None
        for ps in permutations(range(ns)):
            for pp in permutations(range(n_bounds)):
                v = _score(build_from_colours(seg[list(ps)], piv[list(pp)], n=300, per=24,
                                              **kwargs))
                if best is None or v < best[0]:
                    best = (v, seg[list(ps)], piv[list(pp)])
        if verbose:
            print(f"mccp pivots: score {best[0]:.4f}")
        return best[1], best[2]
    if pivots != "search":
        raise ValueError(f"pivots must be 'search' or 'mccp', not {pivots!r}")
    seg = palette(ns, **kw).rgb
    ucs = CAM16UCS(PATH_VIEW)

    def mid_hues(order):
        c = _jab(ucs, seg[list(order)])
        h = np.degrees(np.arctan2(c[:, 2], c[:, 1]))
        return [float(np.degrees(np.angle(np.exp(1j * np.radians(h[k])) +
                                          np.exp(1j * np.radians(h[k + 1])))) % 360)
                for k in range(n_bounds)]

    scored = sorted((_score(build_from_colours(seg[list(o)], pivot_colours(mid_hues(o), tint),
                                               n=300, per=24, **kwargs)), o)
                    for o in permutations(range(ns)))
    best = None
    grid = np.arange(0, 360, step)
    for v0, order in scored[:3]:
        s_ = seg[list(order)]
        t = np.array(mid_hues(order))
        cur = v0
        for _ in range(sweeps):
            moved = False
            for i in range(n_bounds):
                for g in grid:
                    q = t.copy()
                    q[i] = g
                    v = _score(build_from_colours(s_, pivot_colours(q, tint), n=300, per=24,
                                                  **kwargs))
                    if v < cur - 1e-9:
                        t, cur, moved = q, v, True
            if not moved:
                break
        if verbose:
            print(f"order {order}: score {v0:.4f} -> {cur:.4f}, tints {t.tolist()}")
        if best is None or cur < best[0]:
            best = (cur, s_, pivot_colours(t, tint))
    return best[1], best[2]


def ambiguity(m, tolerances=(5.0, 10.0, 20.0), samples=600, view=PATH_VIEW,
              observers=tuple(OBSERVERS.values())):
    """Measures of a MultiMap for each observer: its length; the share of
    the bar at which a colour lies within each tolerance of a colour of
    another segment (ambiguous); and the least locating tolerance of the
    segments, each taken alone (readable.locating_tolerance)."""
    x = np.linspace(0, 1, samples)
    idx = np.clip(np.round(x * (len(m.lut) - 1)), 0, len(m.lut) - 1).astype(int)
    rgb, seg = m.lut[idx], m.segment[idx]
    space = Space(view, observers)
    us = space.coords(rgb)
    other = seg[:, None] != seg[None]
    out = {}
    for o, u in zip(observers, us):
        d = distance_matrix(u)
        margin = np.where(other, d, np.inf).min(axis=1)
        loc = min(locating_tolerance(d[np.ix_(seg == k, seg == k)])
                  for k in np.unique(seg))
        out[o.kind] = dict(length=float(np.diagonal(d, 1).sum()),
                           ambiguous={t: float(np.mean(margin < t)) for t in tolerances},
                           locate=loc)
    return out


def search_hues(n_bounds, scheme="light", tolerance=10.0, step=15.0, starts=4, sweeps=4,
                seed=0, samples=300, verbose=False, **kwargs):
    """Hues of the segments and pivot tints that make the worst observer's
    ambiguous share at `tolerance` least (mean over observers to break
    ties), by coordinate descent on a grid of `step` degrees from several
    starts. Returns (hues, tints, score)."""
    rng = np.random.default_rng(seed)
    grid = np.arange(0, 360, step)

    def score(params):
        h, t = params[:n_bounds + 1], params[n_bounds + 1:]
        a = ambiguity(build(n_bounds, scheme, hues=h, tints=t, n=samples, dense=200, **kwargs),
                      tolerances=(tolerance,), samples=samples)
        v = np.array([r["ambiguous"][tolerance] for r in a.values()])
        return v.max() + 0.1 * v.mean()

    best = None
    for s in range(starts):
        if s == 0:
            h0 = default_hues(n_bounds)
            p = np.array(h0 + [(h0[k] + h0[k + 1]) / 2 for k in range(n_bounds)])
        else:
            p = rng.choice(grid, 2 * n_bounds + 1).astype(float)
        cur = score(p)
        for _ in range(sweeps):
            moved = False
            for i in range(len(p)):
                for g in grid:
                    if g == p[i]:
                        continue
                    q = p.copy()
                    q[i] = g
                    v = score(q)
                    if v < cur - 1e-9:
                        p, cur, moved = q, v, True
            if not moved:
                break
        if verbose:
            print(f"start {s}: score {cur:.4f}, params {p.tolist()}")
        if best is None or cur < best[2]:
            best = (p[:n_bounds + 1].tolist(), p[n_bounds + 1:].tolist(), cur)
    return best


@lru_cache(maxsize=1)
def _norm_class():
    from matplotlib.colors import Normalize

    class MultiNorm(Normalize):
        """Data to the bar of a multi-diverging map: the bounds go to the
        pivots, linearly between them, and beyond the outer bounds linearly
        to vmin and vmax ('range') or by equation (2) ('saturate')."""

        def __init__(self, bounds, pivots, mode="range", scale=None, vmin=None, vmax=None):
            super().__init__(vmin, vmax, clip=False)
            self.bounds = np.asarray(bounds, float)
            self.pivots = np.asarray(pivots, float)
            if len(self.bounds) != len(self.pivots) or np.any(np.diff(self.bounds) <= 0):
                raise ValueError("bounds must rise and match the pivots of the map")
            if mode not in ("range", "saturate"):
                raise ValueError(f"mode must be 'range' or 'saturate', not {mode!r}")
            self.mode = mode
            if scale is None:
                # Match the slope of (2) at each outer bound, (1 - p_N) / c, to
                # that of the neighbouring inner segment, so that the data
                # speed has no kink at the bound; 1 with a single bound.
                b, p = self.bounds, self.pivots
                if len(b) > 1:
                    scale = (p[0] * (b[1] - b[0]) / (p[1] - p[0]),
                             (1 - p[-1]) * (b[-1] - b[-2]) / (p[-1] - p[-2]))
                else:
                    scale = 1.0
            self.scale = np.broadcast_to(np.asarray(scale, float), (2,)).copy()

        def __call__(self, value, clip=None):
            result, is_scalar = self.process_value(value)
            self.autoscale_None(result)
            x = np.ma.getdata(result).astype(float)
            b, p = self.bounds, self.pivots
            t = np.interp(x, b, p)
            lo, hi = x < b[0], x > b[-1]
            if self.mode == "range":
                vmin = min(self.vmin, b[0]) if self.vmin is not None else b[0]
                vmax = max(self.vmax, b[-1]) if self.vmax is not None else b[-1]
                with np.errstate(divide="ignore", invalid="ignore"):
                    t = np.where(lo, p[0] * (x - vmin) / (b[0] - vmin) if vmin < b[0] else 0.0, t)
                    t = np.where(hi, p[-1] + (1 - p[-1]) * (x - b[-1]) / (vmax - b[-1])
                                 if vmax > b[-1] else 1.0, t)
                t = np.clip(t, 0, 1)
            else:
                c0, c1 = self.scale
                d = np.where(lo, b[0] - x, 0.0)
                t = np.where(lo, p[0] * c0 / (d + c0), t)
                d = np.where(hi, x - b[-1], 0.0)
                t = np.where(hi, p[-1] + (1 - p[-1]) * d / (d + c1), t)
            out = np.ma.array(t, mask=np.ma.getmask(result))
            return out[0] if is_scalar else out

        def inverse(self, value):
            t = np.asarray(value, float)
            b, p = self.bounds, self.pivots
            x = np.interp(t, p, b)
            lo, hi = t < p[0], t > p[-1]
            if self.mode == "range":
                vmin = min(self.vmin, b[0])
                vmax = max(self.vmax, b[-1])
                x = np.where(lo, vmin + (b[0] - vmin) * t / p[0], x)
                x = np.where(hi, b[-1] + (vmax - b[-1]) * (t - p[-1]) / (1 - p[-1]), x)
            else:
                c0, c1 = self.scale
                with np.errstate(divide="ignore"):
                    x = np.where(lo, b[0] - c0 * (p[0] / np.maximum(t, 1e-12) - 1), x)
                    s = (t - p[-1]) / (1 - p[-1])
                    x = np.where(hi, b[-1] + c1 * s / np.maximum(1 - s, 1e-12), x)
            return x

    return MultiNorm


def multi_norm(bounds, pivots, mode="range", scale=None, vmin=None, vmax=None):
    """A matplotlib norm for a multi-diverging map (see _norm_class). scale:
    the c of equation (2), one value or (low, high); by default the value
    at which the speed of the data on the bar is continuous at each outer
    bound (1 for a single bound)."""
    return _norm_class()(bounds, pivots, mode, scale, vmin, vmax)


# The hues of the segments and the tints of the pivots of the light scheme,
# from the low end, found by search_hues for each number of bounds (for 1
# and 4 bounds with emphasis 12 and width 0.004 of (1a), for 2 and 3 with
# emphasis 3 of (1)). With 4 bounds the worst observer cannot tell the
# segment of 44 % of the bar at a tolerance of 10, since protan and deutan
# vision keeps only two hues (blue and yellow) and neutral.
LIGHT_HUES = {
    1: dict(hues=(90.0, 225.0), tints=(0.0,)),
    2: dict(hues=(300.0, 180.0, 90.0), tints=(315.0, 75.0)),
    3: dict(hues=(315.0, 181.7, 105.0, 150.0), tints=(285.0, 120.0, 75.0)),
    4: dict(hues=(75.0, 180.0, 315.0, 195.0, 300.0), tints=(45.0, 300.0, 270.0, 165.0)),
}
# The colours of the segments and pivots of the MCCP maps (sRGB hex), from the
# low end, found by mccp_colours with pivots 'search', no hue turn, and the
# lightness J_PIVOT['mccp'] and J_MAX of multimap (tools/multi_maps.py mccp).
MCCP_COLOURS = {
    1: dict(segments=('#c3ff00', '#6000dc'),
           pivots=('#f9e9cc',)),
    2: dict(segments=('#00a2ff', '#c3ff00', '#a20000'),
           pivots=('#dfefeb', '#ffe7cd')),
    3: dict(segments=('#ff3600', '#00c4ff', '#d9f900', '#6800d3'),
           pivots=('#fae4f3', '#e4efdd', '#ededd3')),
    4: dict(segments=('#292cff', '#ff70ff', '#00ffd3', '#ffa500', '#a00b00'),
           pivots=('#ffe7cd', '#e3ecf7', '#e4efdd', '#e4efdd')),
    5: dict(segments=('#049600', '#26e6ff', '#ddf600', '#fe94a0', '#0071ff', '#980060'),
           pivots=('#dff0e8', '#dff0e8', '#fee2ee', '#fee2ee', '#ffe3e8')),
    6: dict(segments=('#9e0136', '#e3f100', '#f57e00', '#03faff', '#6c888a', '#f253ff', '#4a00fb'),
           pivots=('#ededd3', '#e8eed8', '#e8eed8', '#e0edf5', '#f6e5f6', '#f6e5f6')),
}
SPEED = 12.0       # e of equation (1a)
J_PIVOT = {"hues": 95.0, "mccp": 90.0}     # J' of the bounds
J_MAX = 85.0       # greatest J' of a segment colour of an MCCP map
WIDTH = 0.004      # w of equation (1a)


@lru_cache(maxsize=32)
def _light(n_bounds, hues, tints, speed, width, n, j_pivot):
    return build(n_bounds, "light", hues=hues, tints=tints, emphasis=speed, width=width,
                 profile="inverse", n=n, j_range=(25.0, j_pivot))


@lru_cache(maxsize=32)
def _mccp(segments, pivots, speed, width, n, j_pivot, j_max):
    from .space import hex_to_rgb
    return build_from_colours(hex_to_rgb(list(segments)), hex_to_rgb(list(pivots)), turn=0.0,
                              emphasis=speed, width=width, n=n, j_pivot=j_pivot, j_max=j_max)


def multimap(bounds, speed=SPEED, width=None, mode="range", scale=None, vmin=None, vmax=None,
             colours="hues", j_pivot=None, j_max=None, hues=None, tints=None, n=1024):
    """A multi-diverging map for the given bounds, as (cmap, norm) for
    matplotlib.

    bounds: the critical values of the data, rising; there may be one to
        four (more with `hues` and `tints` given).
    speed: e of equation (1a), the speed of the map at a bound relative to
        its speed far from one; 1 gives a uniform map, and a large value
        with a small width approaches a jump at each bound.
    width: w of equation (1a), as a fraction of the bar (default WIDTH).
    mode, scale, vmin, vmax: the mapping of the data beyond the outer
        bounds, linear to the limits of the data ('range') or by equation
        (2) ('saturate'); see multi_norm.
    colours: 'hues', the light scheme of build with the hues of LIGHT_HUES
        (one to four bounds); or 'mccp', the colours of MCCP_COLOURS
        through build_from_colours (one to six bounds), whose segments
        differ in lightness as well as hue and are told apart better when
        there are three or more bounds.
    j_pivot: the lightness J' of the bounds (default J_PIVOT: 95 for
        'hues', 90 for 'mccp').
    j_max: with colours 'mccp', the greatest J' of a segment colour
        (default J_MAX, 85); the lighter MCCP colours (lime, cyan, yellow)
        are darkened to it at their hue and chroma, which softens them but
        makes yellow olive. 100 leaves them as MCCP chose them.
    hues, tints: with colours 'hues', the hues of the segments and pivot
        tints (degrees), in place of those of LIGHT_HUES.

    In both, each bound is a light pivot with a tint of its own, each
    segment runs from its bounds towards a colour of its own, and the two
    outer segments darken towards their ends.
    """
    bounds = [float(b) for b in np.atleast_1d(bounds)]
    nb = len(bounds)
    if nb < 1 or np.any(np.diff(bounds) <= 0):
        raise ValueError(f"bounds must be one or more rising values, not {bounds}")
    if speed <= 0:
        raise ValueError(f"speed must be positive, not {speed}")
    width = WIDTH if width is None else float(width)
    if width <= 0:
        raise ValueError(f"width must be positive, not {width}")
    if colours not in J_PIVOT:
        raise ValueError(f"colours must be 'hues' or 'mccp', not {colours!r}")
    j_pivot = J_PIVOT[colours] if j_pivot is None else float(j_pivot)
    if colours == "mccp":
        j_max = J_MAX if j_max is None else float(j_max)
        if nb not in MCCP_COLOURS:
            raise ValueError(f"No stored MCCP colours for {nb} bounds (there are for "
                             f"{sorted(MCCP_COLOURS)}); use mccp_colours and "
                             "build_from_colours")
        c = MCCP_COLOURS[nb]
        m = _mccp(tuple(c["segments"]), tuple(c["pivots"]), float(speed), width, int(n),
                  j_pivot, j_max)
        cmap = m.colormap(name=f"cmapkit.multi.mccp{nb}")
        return cmap, m.norm(bounds, mode=mode, scale=scale, vmin=vmin, vmax=vmax)
    if j_max is not None:
        raise ValueError("j_max applies to colours='mccp' only")
    if hues is None or tints is None:
        if nb not in LIGHT_HUES:
            raise ValueError(f"No stored hues for {nb} bounds (there are for "
                             f"{sorted(LIGHT_HUES)}); give hues and tints, for example "
                             "from search_hues")
        hues = LIGHT_HUES[nb]["hues"] if hues is None else hues
        tints = LIGHT_HUES[nb]["tints"] if tints is None else tints
    m = _light(nb, tuple(float(h) for h in hues), tuple(float(t) for t in tints),
               float(speed), width, int(n), j_pivot)
    cmap = m.colormap(name=f"cmapkit.multi.{nb}")
    return cmap, m.norm(bounds, mode=mode, scale=scale, vmin=vmin, vmax=vmax)
