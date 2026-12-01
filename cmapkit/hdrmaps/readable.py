"""Measures of how well a value can be read from a colour map (exploratory).

A reader finds the value of a colour seen in an image by finding the place
on the colour bar that looks the same. Let u(t) be the colour of the map at
the value t in [0, 1], in CAM16-UCS under PATH_VIEW, for one observer, and

    d(s, t) = |u(s) - u(t)|.

The match of two colours seen apart, on different surrounds, is uncertain by
some colour difference, the tolerance, written delta. The places that the
reader may take for t are then those of the set

    A(t, delta) = {s : d(s, t) <= delta}.

The measures of this module follow from that set (docs/absolute-maps.md,
section 3).

- Reading error E(delta): the greatest |s - t| over s in A(t, delta), as a
  fraction of the range; its greatest and mean value over t are given. For a
  straight map of length L traversed at uniform speed it is delta / L.
- Locating tolerance: the largest delta0 such that A(t, delta) is a single
  interval for every t and every delta < delta0. Below it a colour has one
  place on the bar; at it some colour has a second place, apart from the
  first. A map for which d(s, t) never falls as s moves away from t has no
  such limit (infinity), and is called distance-monotone here.
  A second place close to the first does little harm, so the tolerance is
  also found counting only second places more than 5 % of the range beyond
  the end of the first interval (locating_tolerance_apart).
- Effective length at a tolerance: the tolerance divided by the mean
  reading error, which is the length of the straight map that reads as
  well. It does not count turns made at a scale below the tolerance.
- Lightness: the rise of J' from one end to the other, its total fall (zero
  for a map of monotone lightness), and the share of the map's speed that is
  lightness, over the whole map and least over windows of the range.
- Order cues (order_cues): the lightness L* and the heat index of Ou et al.
  (2004), a measure of how warm a colour looks, along the map for each
  observer; for each, its change from one end to the other and the share of
  its variation that runs against that change. A map whose colours show which
  of two values is the greater, without the colour bar, has both cues
  monotone and in agreement (docs/absolute-maps.md, section 8).

The module also gives two constructions: helix, a spiral of rising lightness
about the grey axis, and lengthen, which makes a curve as long as it can be
while it stays locatable up to a given tolerance for every observer.
"""

import numpy as np

from ..space import CAM16UCS, Observer, Space, linear_to_srgb
from .measure import OBSERVERS, _resample
from .paths import PATH_VIEW


# CIELAB (D65 white) and the heat index of Ou et al. (2004).

HEAT_SCALE = 50.0      # units of CAM16-UCS per unit of the heat index, in `lengthen`

_XYZ = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])


def lab(rgb):
    """CIELAB (n, 3) of sRGB colours (n, 3), with the D65 white of sRGB."""
    from ..space import srgb_to_linear
    xyz = srgb_to_linear(np.clip(np.asarray(rgb, float), 0, 1)) @ _XYZ.T / _XYZ.sum(1)
    e = 6 / 29
    f = np.where(xyz > e ** 3, np.cbrt(xyz), xyz / (3 * e * e) + 4 / 29)
    return np.stack([116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]),
                     200 * (f[:, 1] - f[:, 2])], -1)


def heat(rgb):
    """The warm-cool index of Ou et al. (2004), -0.5 + 0.02 C*^1.07 cos(h - 50 deg),
    of sRGB colours (n, 3); larger is warmer. Neutral colours, black and white
    among them, have -0.5."""
    L = lab(rgb)
    c = np.hypot(L[:, 1], L[:, 2])
    h = np.arctan2(L[:, 2], L[:, 1])
    return -0.5 + 0.02 * c ** 1.07 * np.cos(h - np.radians(50.0))


def _cue(v):
    """Change of v from first to last, and the share of its variation that
    runs against that change."""
    d = np.diff(v)
    total = float(np.abs(d).sum())
    back = float(np.abs(d[np.sign(d) == -np.sign(v[-1] - v[0])]).sum())
    return float(v[-1] - v[0]), back / total if total > 0 else 0.0


def order_scale(v, allow=0.0):
    """The coarsest scale at which a cue is out of order: the greatest
    separation |s - t|, as a fraction of the range, of two samples of v whose
    values stand in the order opposite to that of the ends, by more than
    `allow`. Zero for a monotone cue; near one for a cue that returns close
    to its first value. nan if the ends differ by `allow` or less."""
    v = np.asarray(v, float)
    if abs(v[-1] - v[0]) <= allow:
        return float("nan")
    v = v * np.sign(v[-1] - v[0])
    low = np.minimum.accumulate(v[::-1])[::-1]          # least value from j onward
    last = np.searchsorted(low, v - allow, side="left") - 1      # last j with low[j] < v[i] - allow
    return float(np.maximum(last - np.arange(len(v)), 0).max() / (len(v) - 1))


L_ALLOW, H_ALLOW = 1.0, 0.04      # falls of L* and of the heat index that are not counted


def order_cues(rgb, samples=600):
    """For each observer of measure.OBSERVERS, the change of L* and of the
    heat index from one end of the map rgb (n, 3) to the other, the share
    of each that runs back, and its order scale (`order_scale`, with
    allowances of 1 in L* and 0.04 in the heat index): dict observer ->
    dict(dL, L_back, L_scale, dH, H_back, H_scale)."""
    x = _resample(np.asarray(rgb, float), samples)
    out = {}
    for name, obs in OBSERVERS.items():
        y = _seen(x, obs)
        ls, hs = lab(y)[:, 0], heat(y)
        dl, lb = _cue(ls)
        dh, hb = _cue(hs)
        out[name] = dict(dL=dl, L_back=lb, L_scale=order_scale(ls, L_ALLOW),
                         dH=dh, H_back=hb, H_scale=order_scale(hs, H_ALLOW))
    return out


def shares(rgb, view=PATH_VIEW, samples=600, window=1 / 64):
    """How much of the colour difference along the map rgb (n, 3) is
    lightness and how much is warmth, for each observer: dict observer ->
    dict(light, least_light, heat, least_heat). `light` is the total
    variation of the first coordinate (J' / K_L) divided by the length, and
    `heat` that of the heat index times HEAT_SCALE divided by the length;
    the least values are taken over windows of the range. Unlike the share
    of `lightness`, these count a change in either direction, and so give
    how much of the local contrast each cue carries, whatever its order."""
    x = _resample(np.asarray(rgb, float), samples)
    u = Space(view, tuple(OBSERVERS.values())).coords(x)
    w = max(1, int(round(window * (samples - 1))))
    box = np.ones(w)
    out = {}
    for (name, obs), uo in zip(OBSERVERS.items(), u):
        step = np.linalg.norm(np.diff(uo, axis=0), axis=1)
        dj = np.abs(np.diff(uo[:, 0]))
        dh = HEAT_SCALE * np.abs(np.diff(heat(_seen(x, obs))))
        run = np.convolve(step, box, mode="valid")
        out[name] = dict(light=float(dj.sum() / step.sum()),
                         least_light=float((np.convolve(dj, box, mode="valid") / run).min()),
                         heat=float(dh.sum() / step.sum()),
                         least_heat=float((np.convolve(dh, box, mode="valid") / run).min()))
    return out


def contrast_cue(rgb, background, view=PATH_VIEW, samples=600):
    """The colour difference between each colour of the map rgb (n, 3) and
    a background (an sRGB colour), for each observer: dict observer ->
    dict(change, back, low), the change of that difference from one end of
    the map to the other, the share of its variation that runs against the
    change, and its least value. A map that reads as rising out of the
    background has a positive change and no share back."""
    x = _resample(np.asarray(rgb, float), samples)
    space = Space(view, tuple(OBSERVERS.values()))
    u = space.coords(x)
    b = space.coords(np.asarray(background, float)[None])
    out = {}
    for name, uo, bo in zip(OBSERVERS, u, b):
        d = np.linalg.norm(uo - bo, axis=1)
        change, back = _cue(d)
        out[name] = dict(change=change, back=back, low=float(d.min()))
    return out


def _seen(x, obs):
    """sRGB colours x (n, 3) as seen by an observer (Machado et al. 2009),
    clipped to the gamut."""
    if obs.kind == "normal":
        return np.clip(x, 0, 1)
    from ..space import srgb_to_linear
    return linear_to_srgb(np.clip(srgb_to_linear(np.clip(x, 0, 1)) @ obs.matrix().T, 0, 1))


def heat_gradient(x, obs, eps=1e-4):
    """The heat index of the points x (n, 3) of sRGB as seen by `obs`, and its
    gradient (n, 3) with respect to x, by central differences."""
    h = heat(_seen(x, obs))
    g = np.empty_like(x)
    for c in range(3):
        e = np.zeros(3)
        e[c] = eps
        g[:, c] = (heat(_seen(x + e, obs)) - heat(_seen(x - e, obs))) / (2 * eps)
    return h, g


def coordinates(rgb, view=PATH_VIEW, samples=600):
    """CAM16-UCS coordinates (4, samples, 3) of the map rgb (n, 3), sampled at
    equal steps of the data, for the observers of measure.OBSERVERS."""
    return Space(view, tuple(OBSERVERS.values())).coords(_resample(rgb, samples))


def distance_matrix(u):
    """d(s, t) for the samples of one observer's coordinates u (m, 3)."""
    return np.linalg.norm(u[:, None] - u[None], axis=-1)


def _away(d):
    """Rows of d(t, s) arranged outward from t: (2, m, m), in which entry
    [0, t, k] is d(t, t + k) and [1, t, k] is d(t, t - k), nan beyond the ends."""
    m = len(d)
    k = np.arange(m)
    out = np.full((2, m, m), np.nan)
    for side, sign in enumerate((1, -1)):
        s = k[:, None] + sign * k[None]
        ok = (s >= 0) & (s < m)
        out[side][ok] = d[np.broadcast_to(k[:, None], s.shape)[ok], s[ok]]
    return out


def locating_tolerance(d, dip=0.5, apart=0.0):
    """Largest delta0 below which every set A(t, delta) is one interval.

    Moving away from t, the distance d(t, s) should rise. Where it has fallen
    by more than `dip` below its greatest value so far, the colour at s is
    nearer to that at t than some colour between them is, and a tolerance of
    d(t, s) or more admits s as a second place. The result is the least such
    d(t, s), or infinity if there is none. `dip` keeps the rounding of a
    table from counting as a fall. With `apart` (a fraction of the range)
    a second place is counted only if it lies more than that far beyond the
    place where the distance first exceeded d(t, s), that is, only if the
    two intervals of A are more than `apart` apart; a second place close to
    the first misleads the reader little."""
    away = _away(d)
    peak = np.fmax.accumulate(np.nan_to_num(away, nan=-np.inf), axis=2)
    fallen = away < peak - dip
    if apart > 0:
        k = np.arange(len(d))
        for side in range(2):
            for t in np.flatnonzero(fallen[side].any(axis=1)):
                first = np.searchsorted(peak[side, t], np.nan_to_num(away[side, t], nan=np.inf),
                                        side="right")
                fallen[side, t] &= k - first > apart * (len(d) - 1)
    return float(away[fallen].min()) if fallen.any() else np.inf


def reading_error(d, tolerance):
    """(worst, mean) over t of the reading error at the given tolerance: the
    greatest |s - t| with d(s, t) <= tolerance, as a fraction of the range."""
    m = len(d)
    k = np.arange(m)
    gap = np.abs(k[:, None] - k[None]) / (m - 1)
    e = np.where(d <= tolerance, gap, 0.0).max(axis=1)
    return float(e.max()), float(e.mean())


def effective_length(d, tolerance):
    """The length of the straight map of uniform speed that has the same
    mean reading error at the given tolerance: tolerance / mean error. It
    equals the length for a straight map. A map that winds or zigzags at a
    scale below the tolerance has a smaller effective length than length:
    its turns add to the colour difference between neighbouring values and
    not to that between values further apart.

    The reading error of each sample is here carried past the last sample
    within the tolerance to the place, between it and the next sample
    outward, where the distance crosses the tolerance. Without this the
    error is rounded down to a whole number of samples and the effective
    length of a long map is too great by a few per cent. The result is a
    mean over the map: it falls where the speed is uneven, and it does not
    show a rare gross error (reading_error gives the worst)."""
    m = len(d)
    k = np.arange(m)
    within = d <= tolerance
    offset = np.abs(k[:, None] - k[None])
    far = np.where(within, offset, 0).argmax(axis=1)          # the furthest place within
    reach = offset[k, far].astype(float)
    out = far + np.sign(far - k)                              # the next sample outward
    ok = (out >= 0) & (out < m) & (far != k)
    d0, d1 = d[k[ok], far[ok]], d[k[ok], out[ok]]
    step = np.where(d1 > tolerance, (tolerance - d0) / np.maximum(d1 - d0, 1e-12), 0.0)
    reach[ok] += np.clip(step, 0.0, 1.0)
    # A sample whose neighbours are both beyond the tolerance reaches part of a step.
    alone = far == k
    near = np.minimum(np.where(k > 0, d[k, np.maximum(k - 1, 0)], np.inf),
                      np.where(k < m - 1, d[k, np.minimum(k + 1, m - 1)], np.inf))
    reach[alone] = np.clip(tolerance / np.maximum(near[alone], 1e-12), 0.0, 1.0)
    return float(tolerance * (m - 1) / max(reach.mean(), 1e-12))


def lightness(u, k_l=PATH_VIEW.lightness_weight, window=1 / 64):
    """Lightness along one observer's coordinates u (m, 3), whose first
    coordinate is J' / k_l. Returns dict(low, high, rise, fall, share,
    least_share): the least and greatest J', the rise of J' from the first
    sample to the last, the total of its falls on the way, the rise in the
    weighted coordinate divided by the length, and the least of that ratio
    over windows of the range."""
    j = u[:, 0]
    dj = np.diff(j)
    step = np.linalg.norm(np.diff(u, axis=0), axis=1)
    w = max(1, int(round(window * (len(u) - 1))))
    box = np.ones(w)
    share = np.convolve(dj, box, mode="valid") / np.convolve(step, box, mode="valid")
    return dict(low=float(k_l * j.min()), high=float(k_l * j.max()),
                rise=float(k_l * (j[-1] - j[0])), fall=float(-k_l * dj[dj < 0].sum()),
                share=float((j[-1] - j[0]) / step.sum()), least_share=float(share.min()))


def readability(rgb, tolerances=(5.0, 10.0, 20.0), view=PATH_VIEW, samples=600, dip=0.5,
                apart=0.05):
    """The measures of this module for the map rgb (n, 3), for each observer.

    Returns a dict observer -> dict(length, locating_tolerance,
    locating_tolerance_apart, error, effective, lightness).
    locating_tolerance_apart leaves out second places within `apart` of the
    first interval; error is a dict tolerance -> (worst, mean); effective is
    a dict tolerance -> `effective_length`; lightness is the dict that
    `lightness` returns."""
    k_l = CAM16UCS(view).K_L
    out = {}
    for name, u in zip(OBSERVERS, coordinates(rgb, view, samples)):
        d = distance_matrix(u)
        out[name] = dict(
            length=float(np.linalg.norm(np.diff(u, axis=0), axis=1).sum()),
            locating_tolerance=locating_tolerance(d, dip),
            locating_tolerance_apart=locating_tolerance(d, dip, apart),
            error={float(t): reading_error(d, t) for t in tolerances},
            effective={float(t): effective_length(d, t) for t in tolerances},
            lightness=lightness(u, k_l))
    return out


def _in_gamut(ucs, u):
    lin = ucs.to_linear(u)
    return np.all(np.isfinite(lin) & (lin >= 0.0) & (lin <= 1.0), axis=-1)


def helix(turns, chroma=1.0, hue=0.0, low=0.03, high=0.97, m=40, view=PATH_VIEW):
    """A spiral of rising lightness about the grey axis, as sRGB (m, 3).

    The lightness runs in equal steps between those of the greys `low` and
    `high` (sRGB values), and the hue angle from `hue` (degrees) through
    `turns` turns, negative for the other sense. At each point the chroma is
    `chroma` times the greatest that the sRGB gamut holds at that lightness
    and hue, so that the spiral follows the shape of the gamut. The steps of
    the result are not equal; curve.resample_equal makes them so."""
    ucs = CAM16UCS(view)
    j = np.linspace(*ucs(np.array([[low] * 3, [high] * 3]))[:, 0], m)
    ang = np.radians(hue) + 2 * np.pi * turns * np.linspace(0, 1, m)
    ray = np.stack([np.zeros(m), np.cos(ang), np.sin(ang)], -1)
    base = np.stack([j, np.zeros(m), np.zeros(m)], -1)
    lo, hi = np.zeros(m), np.full(m, 80.0)
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        ok = _in_gamut(ucs, base + mid[:, None] * ray)
        lo, hi = np.where(ok, mid, lo), np.where(ok, hi, mid)
    return linear_to_srgb(ucs.to_linear(base + (chroma * lo)[:, None] * ray))


CVD = (Observer("protan"), Observer("deutan"), Observer("tritan"))


def _distance_rows(u, jac, a, b, nv):
    """Distances |u_a - u_b| of one observer and the rows of their
    derivatives with respect to the moves of the points."""
    diff = u[a] - u[b]
    d = np.linalg.norm(diff, axis=1)
    n = diff / np.maximum(d, 1e-12)[:, None]
    rows = np.zeros((len(a), nv))
    ga = np.einsum("nc,ncd->nd", n, jac[a])
    gb = np.einsum("nc,ncd->nd", n, jac[b])
    r = np.arange(len(a))
    for c in range(3):
        rows[r, 3 * a + c] += ga[:, c]
        rows[r, 3 * b + c] -= gb[:, c]
    return d, rows


def _needs(d, i, j, tol, grow):
    """Right sides of the locating condition for the pairs (i, j), j >= i + 2,
    of a distance matrix d: looking out from i and out from j."""
    return np.minimum(d[i, j - 1] + grow, tol), np.minimum(d[i + 1, j] + grow, tol)


def _corner(a, b, cos_turn):
    """The chord over two steps of lengths a and b that meet at a turn whose
    cosine is cos_turn."""
    return np.sqrt(a * a + b * b + 2.0 * a * b * cos_turn)


def _warm(warmth, warm_kinds, kind):
    """The least change of the heat index per step asked of an observer of
    the given kind: `warmth` may be one number, for the kinds of
    `warm_kinds`, or a dict kind -> number."""
    if isinstance(warmth, dict):
        return float(warmth.get(kind, 0.0))
    return float(warmth) if kind in warm_kinds else 0.0


def _signs(m, peak):
    """+1 for the steps before the place `peak` (a fraction of the range)
    and -1 after it; all +1 with peak None. With a sequence of places the
    sign changes at each, so that the lightness rises to the first, falls
    to the second, and so on."""
    s = np.ones(m - 1)
    if peak is None:
        return s
    for p in np.atleast_1d(np.asarray(peak, float)):
        s[int(round(p * (m - 1))):] *= -1.0
    return s


def _state(space, x, prio, tolerance, growth, rise, q, band, chord, warmth=0.0, warm=(),
           span=1, peak=None, j_range=None, order=None):
    """The steps of x and the shortfalls of the conditions of `lengthen`:
    (least step, spread of the steps (greatest less least), locating
    shortfall, lightness shortfall, shortfall of the other observers' steps,
    steps)."""
    u = space.coords(x)
    st = np.linalg.norm(np.diff(u[0], axis=0), axis=1)
    ell = float(st.mean())
    i, j = np.triu_indices(len(x), 2)
    sg = _signs(len(x), peak)[:len(x) - span]
    loc = light = slow = 0.0
    if j_range is not None:
        jn = space.ucs.K_L * u[0][:, 0]
        light = max(light, float((j_range[0] - jn).max()), float((jn - j_range[1]).max()))
    for o in range(len(u)):
        kind = space.observers[o].kind
        d = distance_matrix(u[o])
        so = np.diagonal(d, 1)
        if order is None or kind in order:
            for need in _needs(d, i, j, prio[o] * tolerance, growth * ell):
                loc = max(loc, float((need - d[i, j]).max()))
            loc = max(loc, float((_corner(so[:-1], so[1:], chord) - np.diagonal(d, 2)).max()))
            if rise is not None:
                dj = u[o][span:, 0] - u[o][:-span, 0]
                light = max(light, float((rise * span * ell - sg * dj).max()))
        wo = _warm(warmth, warm, kind)
        if wo:
            w = np.sign(wo) * heat(_seen(x, space.observers[o]))
            light = max(light, HEAT_SCALE * float((abs(wo) - np.diff(w)).max()))
        if o and (q[o] > 0 or band is not None):
            upper = so.min() / (1.0 if band is None else 1.0 - band)
            lower = q[o] * ell if band is None else max(q[o] * ell, so.max() / (1.0 + band))
            slow = max(slow, lower - upper)
    return float(st.min()), float(np.ptp(st)), max(loc, 0.0), max(light, 0.0), max(slow, 0.0), st


def lengthen(x, tolerance=np.inf, observers=CVD, growth=0.0, rise=0.0, least_step=0.0,
             band=None, turn=90.0, view=PATH_VIEW, iters=200, radius=0.01, margin=4.0, penalty=20.0,
             warmth=0.0, warm_kinds=("normal", "protan", "deutan", "tritan"), span=1, peak=None,
             j_range=None, order_kinds=None, anchor=None, verbose=False):
    """Lengthen a curve x (M, 3) in sRGB while it stays readable.

    The points u_i (normal vision) and u_i^o (observer o of `observers`, of
    priority p_o) are moved to make the step l as large as it can be, and so
    the length (M - 1) l, under the conditions

        |u_{i+1} - u_i| = l,
        |u_i^o - u_j^o| >= min(|u_i^o - u_{j-1}^o| + g l, p_o delta0),
        |u_i^o - u_j^o| >= min(|u_{i+1}^o - u_j^o| + g l, p_o delta0)   (j >= i + 2),
        (u_{i+1}^o - u_i^o) . (u_{i+2}^o - u_{i+1}^o)
            >= c |u_{i+1}^o - u_i^o| |u_{i+2}^o - u_{i+1}^o|,
        J_{i+1}^o - J_i^o >= r l,

    for every observer, normal vision included, with delta0 = `tolerance`,
    g = `growth` and r = `rise`; J is the first coordinate, J' / K_L. The
    second and third say that the distance from any point grows by at least
    g l per step outward along the curve until it has reached delta0, so
    that the map is locatable up to delta0 (see the module docstring); with
    an infinite tolerance the map is distance-monotone. The fourth, with
    c = cos(turn), limits the turn at each point to `turn` degrees for every
    observer. The map is the polyline through the points, and at a corner
    sharper than 90 degrees the distance from a place just before the corner
    falls just after it. The fifth makes the
    lightness rise by at least the share r of each step. With `warmth` w not
    zero, the heat index of Ou et al. (2004) is made to rise (w > 0) or fall
    (w < 0) by at least |w| at each step, for the observers whose kinds are
    in `warm_kinds`; `warmth` may also be a dict kind -> w.

    Five settings relax or alter the conditions (docs/order-maps.md). With
    `rise` None the fifth condition is dropped and the lightness is free.
    With `span` k greater than 1 it is asked over k steps,
    J_{i+k}^o - J_i^o >= r k l, so that the lightness may fall within k
    steps while it rises over any k. With `peak` p in (0, 1) the lightness
    rises up to the place p of the range and falls after it; with a rising
    sequence of places it rises and falls in turn between them (the
    multi-diverging maps of cmapkit.multi). `j_range`
    (low, high) keeps J' of normal vision between two values. With
    `order_kinds`, a tuple of kinds, the second to fifth conditions are
    applied to the observers of those kinds alone; the limits on the steps
    of the others remain. With `anchor` a, each point stays within a of its
    place in x in every sRGB coordinate, so that the curve is lengthened
    about the given one and keeps its appearance.

    least_step and band are q_o and b of condition (2) of curve.py, on the
    steps of the other observers. The method is that of curve.optimise:
    sequential linear programming in a trust region, with each condition
    elastic at the cost `penalty`. Returns (x, info)."""
    from scipy.optimize import linprog

    x = np.clip(np.asarray(x, float), 0, 1)
    x0 = x.copy()
    m = len(x)
    obs = (Observer(),) + tuple(observers)
    kinds = {o.kind for o in obs}
    named = set(order_kinds or ()) | (set(warmth) if isinstance(warmth, dict) else set())
    if named - kinds:
        raise ValueError(f"No observer of kind {sorted(named - kinds)}; the kinds are "
                         f"{sorted(kinds)}")
    space = Space(view, obs)
    prio = np.array([o.priority for o in obs])
    k = len(obs)
    q = np.concatenate([[0.0], np.broadcast_to(np.asarray(least_step, float), (k - 1,))])
    Z, ES, EL, EJ, EO, LO = (3 * m + n for n in range(6))
    nv = 3 * m + 5 + (k - 1)
    idx = np.arange(m - 1)
    mid = np.arange(m - 2)
    chord = float(np.cos(np.radians(turn)))
    i_all, j_all = np.triu_indices(m, 2)
    k_l = CAM16UCS(view).K_L
    sg = _signs(m, peak)[:m - span]
    lead = np.arange(m - span)
    extra = dict(span=span, peak=peak, j_range=j_range, order=order_kinds)

    def merit(s):
        return s[0] - penalty * (s[1] + s[2] + s[3] + s[4])

    def record(it, s):
        return dict(it=it, step=s[0], dev=s[1], locate=s[2], light=s[3], slow=s[4],
                    radius=radius)

    cur = _state(space, x, prio, tolerance, growth, rise, q, band, chord, warmth, warm_kinds,
                 **extra)
    history = [record(0, cur)]
    for it in range(1, iters + 1):
        u, jac = space.jacobian(x)
        rows, rhs = [], []

        def add(row, right, slack):
            row[:, slack] = -1.0
            rows.append(row)
            rhs.append(right)

        # Equal steps in normal vision: |d + grad.dx - Z| <= e_s.
        d, g = _distance_rows(u[0], jac[0], idx + 1, idx, nv)
        ell = float(d.mean())
        up = g.copy()
        up[:, Z] = -1.0
        add(up, -d, ES)
        dn = -g
        dn[:, Z] = 1.0
        add(dn, d, ES)
        if j_range is not None:
            # Limits of lightness in normal vision: low <= K_L J_i <= high.
            for sign, limit in ((-1.0, -j_range[0]), (1.0, j_range[1])):
                row = np.zeros((m, nv))
                for c in range(3):
                    row[np.arange(m), 3 * np.arange(m) + c] = sign * k_l * jac[0, :, 0, c]
                add(row, limit - sign * k_l * u[0][:, 0], EJ)
        for o in range(k):
            ordered = order_kinds is None or obs[o].kind in order_kinds
            if ordered and rise is not None:
                # Lightness: s_i (J_{i+k} - J_i) >= r k Z - e_j.
                row = np.zeros((m - span, nv))
                for c in range(3):
                    row[lead, 3 * lead + c] = sg * jac[o, :m - span, 0, c]
                    row[lead, 3 * (lead + span) + c] = -sg * jac[o, span:, 0, c]
                row[:, Z] = rise * span
                add(row, sg * (u[o][span:, 0] - u[o][:-span, 0]), EJ)
            wo = _warm(warmth, warm_kinds, obs[o].kind)
            if wo:
                # Heat: sgn(w) (H_{i+1} - H_i) >= |w| - e_j.
                hv, gw = heat_gradient(x, obs[o])
                sw = np.sign(wo)
                row = np.zeros((m - 1, nv))
                for c in range(3):
                    row[idx, 3 * idx + c] = HEAT_SCALE * sw * gw[:-1, c]
                    row[idx, 3 * (idx + 1) + c] = -HEAT_SCALE * sw * gw[1:, c]
                add(row, HEAT_SCALE * (sw * np.diff(hv) - abs(wo)), EJ)
            # Steps of the other observers, condition (2) of curve.py.
            if o and (q[o] > 0 or band is not None):
                do, go = _distance_rows(u[o], jac[o], idx + 1, idx, nv)
                row = -go
                row[:, LO + o - 1] = 1.0 if band is None else 1.0 - band
                add(row, do, EO)
                if band is not None:
                    row = go.copy()
                    row[:, LO + o - 1] = -(1.0 + band)
                    add(row, -do, EO)
                row = np.zeros((1, nv))
                row[0, LO + o - 1] = -1.0
                row[0, Z] = q[o]
                rows.append(row)
                rhs.append(np.zeros(1))
            if not ordered:
                continue
            # Locating condition, for the pairs near their limit only.
            dm = distance_matrix(u[o])
            tol = prio[o] * tolerance
            for a, b in ((i_all, j_all - 1), (i_all + 1, j_all)):
                near = dm[a, b]                     # the distance one step nearer
                capped = near + growth * ell >= tol
                need = np.where(capped, tol, near + growth * ell)
                act = np.flatnonzero(dm[i_all, j_all] < need + margin)
                if not len(act):
                    continue
                dij, gij = _distance_rows(u[o], jac[o], i_all[act], j_all[act], nv)
                dn_, gn = _distance_rows(u[o], jac[o], a[act], b[act], nv)
                rel = ~capped[act]
                row = -gij
                row[rel] += gn[rel]
                row[rel, Z] = growth
                add(row, np.where(rel, dij - dn_, dij - tol), EL)
            # Corners: the chord over two steps is at least that of the
            # sharpest turn allowed, which says the same as the condition on
            # the scalar product.
            d2, g2 = _distance_rows(u[o], jac[o], mid, mid + 2, nv)
            da, ga = _distance_rows(u[o], jac[o], mid, mid + 1, nv)
            db, gb = _distance_rows(u[o], jac[o], mid + 1, mid + 2, nv)
            f = np.maximum(_corner(da, db, chord), 1e-12)
            row = -g2 + ((da + chord * db) / f)[:, None] * ga + ((db + chord * da) / f)[:, None] * gb
            add(row, d2 - f, EL)
        lo, hi = np.maximum(-radius, -x.ravel()), np.minimum(radius, 1 - x.ravel())
        if anchor is not None:
            lo = np.minimum(np.maximum(lo, (x0 - anchor - x).ravel()), 0.0)
            hi = np.maximum(np.minimum(hi, (x0 + anchor - x).ravel()), 0.0)
        lo = list(lo) + [0.0] * (nv - 3 * m)
        hi = list(hi) + [None] * (nv - 3 * m)
        cvec = np.zeros(nv)
        cvec[Z] = -1.0
        cvec[[ES, EL, EJ, EO]] = penalty
        res = linprog(cvec, A_ub=np.vstack(rows), b_ub=np.concatenate(rhs),
                      bounds=list(zip(lo, hi)), method="highs")
        if res.status == 0:
            x_new = np.clip(x + res.x[:3 * m].reshape(m, 3), 0, 1)
            new = _state(space, x_new, prio, tolerance, growth, rise, q, band, chord, warmth,
                         warm_kinds, **extra)
        if res.status == 0 and merit(new) > merit(cur) + 1e-9:
            x, cur = x_new, new
            history.append(record(it, cur))
            if verbose and len(history) % 10 == 0:
                print(history[-1], flush=True)
            radius = min(radius * 1.5, 0.05)
        else:
            radius *= 0.5
            if radius < 1e-6:
                break
    info = dict(history=history, step=float(cur[5].mean()), length=float(cur[5].sum()),
                step_dev=cur[1], locate=cur[2], light=cur[3], slow=cur[4])
    return x, info
