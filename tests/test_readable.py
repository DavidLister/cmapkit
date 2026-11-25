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
