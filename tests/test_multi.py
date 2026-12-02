import matplotlib

matplotlib.use("Agg")
import numpy as np  # noqa: E402
import pytest  # noqa: E402

from cmapkit import multi  # noqa: E402
from cmapkit.hdrmaps import readable  # noqa: E402


@pytest.mark.parametrize("mode", ["range", "saturate"])
def test_norm_puts_bounds_at_pivots_and_inverts(mode):
    cmap, norm = multi.multimap([0.0, 1.0], mode=mode)
    x = np.linspace(-5, 6, 2001)
    t = np.asarray(norm(x))
    assert np.all(np.diff(t) >= 0)
    assert 0 <= t.min() and t.max() <= 1
    piv = np.asarray(norm(np.array([0.0, 1.0])))
    assert 0 < piv[0] < piv[1] < 1
    inside = (t > 1e-3) & (t < 1 - 1e-3)
    assert np.allclose(norm.inverse(t[inside]), x[inside])
    assert cmap.N == 1024


def test_saturating_norm_reaches_the_ends_and_has_no_kink():
    _, norm = multi.multimap([-1.0, 0.0, 1.0], mode="saturate")
    assert float(norm(-1e9)) < 1e-6 and float(norm(1e9)) > 1 - 1e-6
    eps = 1e-6
    for b in (-1.0, 1.0):
        right = (float(norm(b + eps)) - float(norm(b))) / eps
        left = (float(norm(b)) - float(norm(b - eps))) / eps
        assert right == pytest.approx(left, rel=1e-3)


def test_speed_peaks_at_the_bounds():
    m = multi.build(2, "light", hues=multi.LIGHT_HUES[2]["hues"],
                    tints=multi.LIGHT_HUES[2]["tints"], emphasis=12, width=0.004)
    x, v = multi.speed(m)
    v = v["normal"]
    far = np.median(v)
    for p in m.pivots:
        assert v[np.abs(x - p) < 0.005].max() > 4 * far
    uniform = multi.build(2, "light", emphasis=1.0)
    x, v = multi.speed(uniform)
    v = v["normal"][5:-5]
    assert np.percentile(v, 95) / np.percentile(v, 5) < 1.3


def test_segments_are_told_apart_better_with_speed():
    kw = dict(hues=multi.LIGHT_HUES[2]["hues"], tints=multi.LIGHT_HUES[2]["tints"])
    flat = multi.ambiguity(multi.build(2, "light", emphasis=1, **kw), tolerances=(10.0,),
                           samples=300)
    fast = multi.ambiguity(multi.build(2, "light", emphasis=12, width=0.004, **kw),
                           tolerances=(10.0,), samples=300)
    for k in flat:
        assert fast[k]["ambiguous"][10.0] < flat[k]["ambiguous"][10.0]


def test_multimap_rejects_bad_input():
    with pytest.raises(ValueError):
        multi.multimap([1.0, 0.0])
    with pytest.raises(ValueError):
        multi.multimap([0.0, 1.0], speed=0)
    with pytest.raises(ValueError):
        multi.multimap([0, 1, 2, 3, 4, 5, 6])


def test_signs_turn_at_each_peak():
    s = readable._signs(11, [0.3, 0.7])
    assert list(s) == [1, 1, 1, -1, -1, -1, -1, 1, 1, 1]
    assert list(readable._signs(5, 0.5)) == [1, 1, -1, -1]


def test_lengthen_keeps_points_within_the_anchor():
    from cmapkit.hdrmaps.curve import resample_equal
    x0 = resample_equal(readable.helix(0.5, 0.4, hue=270, m=100), 12)
    x, _ = readable.lengthen(x0, iters=10, rise=0.05, anchor=0.01)
    assert np.abs(x - x0).max() <= 0.01 + 1e-9


@pytest.mark.parametrize("nb", [1, 2, 3, 4, 5, 6])
def test_mccp_maps_for_one_to_six_bounds(nb):
    bounds = list(range(nb))
    cmap, norm = multi.multimap(bounds, colours="mccp")
    t = np.asarray(norm(np.array(bounds, float)))
    assert np.all(np.diff(t) > 0) and 0 < t[0] and t[-1] < 1
    assert cmap.name == f"cmapkit.multi.mccp{nb}-rho0.4"


def test_mccp_maps_tell_segments_apart_better_than_hues_at_three_bounds():
    def worst(m):
        a = multi.ambiguity(m, tolerances=(10.0,), samples=300)
        return max(r["ambiguous"][10.0] for r in a.values())
    from cmapkit.space import hex_to_rgb
    c = multi.MCCP_COLOURS[3]
    mccp = multi.build_from_colours(hex_to_rgb(list(c["segments"])),
                                    hex_to_rgb(list(c["pivots"])), turn=0.0)
    h = multi.LIGHT_HUES[3]
    hues = multi.build(3, "light", hues=h["hues"], tints=h["tints"], emphasis=12, width=0.004)
    assert worst(mccp) < worst(hues)


def test_unknown_colours_and_counts_are_rejected():
    with pytest.raises(ValueError):
        multi.multimap([0, 1], colours="rainbow")
    with pytest.raises(ValueError):
        multi.multimap(list(range(7)), colours="mccp")


def test_j_max_caps_the_lightness_of_mccp_colours():
    from cmapkit.hdrmaps.paths import PATH_VIEW
    from cmapkit.space import CAM16UCS
    ucs = CAM16UCS(PATH_VIEW)

    def lightest(**kw):
        cmap, norm = multi.multimap([0.0, 1.0], colours="mccp", speed=1.0, **kw)
        piv = np.asarray(norm(np.array([0.0, 1.0])))
        x = np.linspace(0, 1, 512)
        inner = x[(x > piv[0] + 0.02) & (x < piv[1] - 0.02)]
        return float((ucs(cmap(inner)[:, :3])[:, 0] * ucs.K_L).max())

    assert lightest(j_max=100) > lightest(j_max=75) + 5


def test_j_max_is_for_mccp_maps_only():
    with pytest.raises(ValueError):
        multi.multimap([0.0, 1.0], j_max=80)
    cmap, _ = multi.multimap([0.0, 1.0], j_pivot=90)
    assert cmap.N == 1024


def test_turns_make_the_halves_of_a_segment_differ():
    def mirror(cmap, norm, bounds):
        p = np.asarray(norm(np.array(bounds, float)))
        f = np.linspace(0.1, 0.9, 20)
        mid = (p[0] + p[1]) / 2
        a = cmap(p[0] + f * (mid - p[0]))[:, :3]
        b = cmap(p[1] - f * (p[1] - mid))[:, :3]
        return float(np.abs(a - b).mean())
    bounds = [0.0, 1.0, 2.0]
    plain = mirror(*multi.multimap(bounds, colours="mccp", rho=None), bounds)
    assert mirror(*multi.multimap(bounds, colours="mccp", rho=None, turn=10), bounds) > plain
    assert mirror(*multi.multimap(bounds, colours="mccp", rho=None, chroma_turn=10),
                  bounds) > plain
    assert mirror(*multi.multimap(bounds, colours="mccp", rho=0.4), bounds) > plain
    with pytest.raises(ValueError):
        multi.multimap(bounds, colours="mccp", rho=0.4, turn=10)
    with pytest.raises(ValueError):
        multi.multimap(bounds, chroma_turn=10)


def test_turns_are_equal_in_colour_difference_for_every_colour():
    from cmapkit.hdrmaps.paths import PATH_VIEW
    from cmapkit.space import CAM16UCS, hex_to_rgb
    ucs = CAM16UCS(PATH_VIEW)
    for c in multi._jab(ucs, hex_to_rgb(list(multi.MCCP_COLOURS[5]["segments"]))):
        c[0] = min(c[0], 85.0)
        u = np.array([[c[0] / ucs.K_L, c[1], c[2]]])
        c[1:] = multi.clip_chroma(ucs, u)[0, 1:]
        for turn, chroma in ((10.0, 0.0), (0.0, 10.0)):
            a, b = multi._about(ucs, c, turn, chroma)
            assert np.linalg.norm(a - b) == pytest.approx(10.0, abs=1.0)



@pytest.mark.parametrize("rho", [None, 0.25, 0.4, 0.6])
@pytest.mark.parametrize("same", [False, True])
def test_every_stored_mccp_setting_builds(rho, same):
    if rho is None and same:
        pytest.skip("same_lightness applies to pairs")
    for nb in range(1, 7):
        cmap, norm = multi.multimap(list(range(nb)), colours="mccp", rho=rho, same_lightness=same)
        assert cmap.N == 1024
    with pytest.raises(ValueError):
        multi.multimap([0, 1], colours="mccp", rho=0.5)


def test_same_lightness_pairs_share_one_lightness():
    from cmapkit.hdrmaps.paths import PATH_VIEW
    from cmapkit.space import CAM16UCS, hex_to_rgb
    ucs = CAM16UCS(PATH_VIEW)
    for (nb, rho, same), c in multi.MCCP_PAIRS.items():
        pairs = [x for x in c["segments"] if isinstance(x, tuple)]
        assert len(pairs) == nb - 1
        if same:
            for pair in pairs:
                j = ucs(hex_to_rgb(list(pair)))[:, 0] * ucs.K_L
                assert abs(j[0] - j[1]) < 1.0


def test_pair_scale_marks_the_inner_pairs():
    w = multi.pair_scale(3, 0.4)
    assert w.shape == (6, 6)
    assert w[1, 2] == w[2, 1] == w[3, 4] == 0.4
    assert w[0, 1] == w[2, 3] == w[4, 5] == 1.0
