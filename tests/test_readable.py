import numpy as np
import pytest

from cmapkit.hdrmaps import readable


def _line(m=200, length=100.0):
    return np.stack([np.linspace(0, length, m), np.zeros(m), np.zeros(m)], -1)


def test_straight_map_is_distance_monotone_and_reads_to_tolerance_over_length():
    d = readable.distance_matrix(_line())
    assert readable.locating_tolerance(d) == np.inf
    worst, mean = readable.reading_error(d, 10.0)
    assert worst == pytest.approx(0.1, abs=0.01)
    assert mean <= worst


def test_hairpin_has_second_place_at_the_gap():
    # Out 50, across 8, and back 50: the two legs are 8 apart.
    a = np.linspace(0, 50, 101)
    out = np.stack([a, 0 * a, 0 * a], -1)
    back = np.stack([a[::-1], 8 + 0 * a, 0 * a], -1)
    d = readable.distance_matrix(np.vstack([out, back]))
    assert readable.locating_tolerance(d) == pytest.approx(8.0, abs=0.1)
    # Below the gap a colour is read near its place; above it, on the other leg.
    assert readable.reading_error(d, 4.0)[0] < 0.1
    assert readable.reading_error(d, 9.0)[0] > 0.9


def test_circular_arc_is_monotone_up_to_a_half_turn():
    for turn, monotone in [(0.9 * np.pi, True), (1.5 * np.pi, False)]:
        th = np.linspace(0, turn, 300)
        u = np.stack([0 * th, 30 * np.cos(th), 30 * np.sin(th)], -1)
        tol = readable.locating_tolerance(readable.distance_matrix(u))
        assert (tol == np.inf) == monotone


def test_lightness_of_a_line_and_of_a_reversal():
    li = readable.lightness(_line(), k_l=1.0)
    assert li["fall"] == pytest.approx(0.0, abs=1e-9)
    assert li["share"] == pytest.approx(1.0)
    u = _line()
    u[:, 0] = np.abs(u[:, 0] - 50.0)
    assert readable.lightness(u, k_l=1.0)["fall"] == pytest.approx(50.0, abs=0.5)


def test_grey_and_hsv():
    import matplotlib
    grey = readable.readability(matplotlib.colormaps["gray"](np.linspace(0, 1, 256))[:, :3])
    hsv = readable.readability(matplotlib.colormaps["hsv"](np.linspace(0, 1, 256))[:, :3])
    for o in grey:
        assert grey[o]["locating_tolerance"] == np.inf
        assert grey[o]["lightness"]["fall"] < 1e-6
        assert hsv[o]["locating_tolerance"] < 5.0     # its ends are the same red
        assert hsv[o]["error"][10.0][0] > 0.9


def test_helix_rises_in_lightness_within_the_gamut():
    x = readable.helix(1.5, 0.6, hue=30, m=60)
    assert x.min() >= 0.0 and x.max() <= 1.0
    for u in readable.coordinates(x, samples=60):
        assert np.all(np.diff(u[:, 0]) > 0)


def test_lengthen_makes_a_curve_longer_and_keeps_it_locatable():
    from cmapkit.hdrmaps.curve import resample_equal
    from cmapkit.hdrmaps.paths import PathMap
    x0 = resample_equal(readable.helix(0.5, 0.4, hue=270, m=100), 16)
    before = PathMap(x0).length
    x, info = readable.lengthen(x0, iters=25, rise=0.05)
    assert info["length"] > before
    assert info["step_dev"] < 0.05 * info["step"]
    assert max(info["locate"], info["light"]) < 0.05 * info["step"]
    r = readable.readability(PathMap(x).lut, samples=300)
    assert all(v["lightness"]["fall"] < 0.1 for v in r.values())
    assert all(v["locating_tolerance"] > 20.0 for v in r.values())


def test_locating_tolerance_apart_passes_over_a_near_second_place():
    # A kink: the curve doubles back by 2 over a short stretch, then goes on.
    a = np.linspace(0, 50, 201)
    x = np.where(a < 25, a, np.where(a < 27, 50 - a, a - 4))
    u = np.stack([x, 0 * a, 0 * a], -1)
    d = readable.distance_matrix(u)
    assert readable.locating_tolerance(d) < 2.5
    assert readable.locating_tolerance(d, apart=0.2) == np.inf


def test_lengthen_with_a_finite_tolerance_and_a_band():
    from cmapkit.hdrmaps.curve import resample_equal
    from cmapkit.hdrmaps.paths import PathMap
    x0 = resample_equal(readable.helix(1.0, 0.5, hue=30, m=100), 20)
    x, info = readable.lengthen(x0, tolerance=15.0, band=0.3, least_step=0.7, rise=0.05,
                                iters=30, penalty=50.0)
    assert max(info["locate"], info["light"], info["slow"]) < 0.05 * info["step"]
    u = readable.coordinates(x, samples=20)
    for o in u:
        st = np.linalg.norm(np.diff(o, axis=0), axis=1)
        assert st.max() / st.min() < 1.3 / 0.7 + 0.05
        assert np.all(np.diff(o[:, 0]) > 0)
    r = readable.readability(PathMap(x).lut, samples=300)
    assert all(v["locating_tolerance"] > 10.0 for v in r.values())


def test_heat_index_orders_warm_above_cool_and_greys_equal():
    rgb = np.array([[1, 0, 0], [1, 0.5, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [0, 1, 1],
                    [0, 0, 0], [1, 1, 1], [0.5, 0.5, 0.5]], float)
    h = readable.heat(rgb)
    red, orange, yellow, green, blue, cyan = h[:6]
    assert red > orange > yellow > green > blue
    assert cyan < 0 < yellow
    assert h[6:] == pytest.approx(-0.5, abs=1e-3)


def test_heat_gradient_matches_differences():
    from cmapkit.space import Observer
    x = np.array([[0.2, 0.4, 0.6], [0.7, 0.3, 0.1]])
    for obs in (Observer(), Observer("deutan")):
        h, g = readable.heat_gradient(x, obs)
        step = np.array([1e-3, -2e-3, 1.5e-3])
        h2, _ = readable.heat_gradient(x + step, obs)
        assert h2 - h == pytest.approx(g @ step, rel=0.05, abs=1e-5)


def test_order_cues_of_cividis_and_grey():
    import matplotlib
    c = readable.order_cues(matplotlib.colormaps["cividis"](np.linspace(0, 1, 256))[:, :3])
    assert all(v["L_back"] < 0.01 and v["dL"] > 50 for v in c.values())
    assert c["normal"]["dH"] > 1 and c["normal"]["H_back"] < 0.15
    g = readable.order_cues(np.linspace(0, 1, 50)[:, None].repeat(3, 1))
    assert abs(g["normal"]["dH"]) < 1e-6


def test_lengthen_makes_heat_rise():
    from cmapkit.hdrmaps.curve import resample_equal
    x0 = resample_equal(np.linspace([0.0, 0.0, 0.25], [1.0, 0.95, 0.55], 100), 16)
    x, info = readable.lengthen(x0, rise=0.05, warmth=0.02, iters=30, penalty=50.0)
    assert info["light"] < 0.05 * info["step"]
    from cmapkit.space import Observer
    for kind in ("normal", "protan", "deutan", "tritan"):
        h, _ = readable.heat_gradient(x, Observer(kind))
        assert np.all(np.diff(h) > 0.02 - 0.05 * info["step"] / readable.HEAT_SCALE)
