import numpy as np
import pytest

import cmapkit
from cmapkit.mccp import optimise as opt
from cmapkit.mccp.order import distance_matrix, groups, path_order
from cmapkit.space import Space, viewing

FAST = dict(starts=2, grid=12, mode="standard")


def test_empty_and_single():
    assert len(cmapkit.palette(0)) == 0
    p = cmapkit.palette(1, **FAST)
    assert len(p) == 1 and p.diagnostics["max_violation"] <= 1e-6


def test_constraints_hold_and_deterministic():
    a = cmapkit.palette(5, **FAST)
    b = cmapkit.palette(5, **FAST)
    assert a.hex == b.hex
    assert a.diagnostics["max_violation"] < 1e-6
    assert min(a.diagnostics["background_lightness_difference"]) >= 25 - 1e-4
    assert min(a.diagnostics["anchor_distance"]["#000000"]) >= 15 - 1e-4


def test_polish_does_not_lose_to_start():
    prob = opt.make_problem(6)
    cand, uc, cap = opt._feasible_candidates(prob, opt.candidate_grid(12))
    idx = opt.swap_search(prob, uc, cap, opt.farthest_point(prob, uc, cap))
    start = prob.score(prob.evaluate(cand[idx], False))
    rgb, _ = opt.solve(prob, starts=1, grid=12)
    assert prob.score(prob.evaluate(rgb, False)) >= start - 1e-9


def test_fixed_members_count_in_spacing():
    fixed = ["#1f77b4", "#ff7f0e"]
    p = cmapkit.palette(3, fixed=fixed, **FAST)
    assert p.diagnostics["scale"] > 5
    assert not set(p.hex) & set(fixed)


def test_impossible_anchors_raise():
    anchors = [cmapkit.Anchor("#ffffff", 200.0, 25.0)]
    with pytest.raises(ValueError):
        cmapkit.palette(3, anchors=anchors, **FAST)


def test_radius_reserves_room():
    p = cmapkit.palette(4, radii=[2, 1, 1, 1], **FAST)
    u = Space(viewing()).coords(p.rgb)[0]
    d = np.linalg.norm(u[:, None] - u[None], axis=-1)
    s = p.diagnostics["scale"]
    assert d[0, 1:].min() >= 3 * s - 1e-3


def test_pair_scale_lets_a_pair_come_closer():
    w = np.ones((4, 4))
    w[1, 2] = w[2, 1] = 0.4
    p = cmapkit.palette(4, pair_scale=w, **FAST)
    u = Space(viewing()).coords(p.rgb)[0]
    d = np.linalg.norm(u[:, None] - u[None], axis=-1)
    s = p.diagnostics["scale"]
    others = [d[i, j] for i in range(4) for j in range(i + 1, 4) if (i, j) != (1, 2)]
    assert min(others) >= 2 * s - 1e-3
    assert d[1, 2] >= 2 * 0.4 * s - 1e-3
    plain = cmapkit.palette(4, **FAST)
    assert s > plain.diagnostics["scale"] - 1e-6
    with pytest.raises(ValueError):
        cmapkit.palette(4, pair_scale=np.ones((3, 3)), **FAST)


def test_orderings():
    rng = np.random.default_rng(0)
    rgb = rng.random((8, 3))
    d = distance_matrix(rgb, Space(viewing()))
    sim, con = path_order(d, "similar"), path_order(d, "contrasting")
    assert sorted(sim) == list(range(8)) and sorted(con) == list(range(8))
    length = lambda o: d[o[:-1], o[1:]].sum()
    assert length(sim) < length(con)
    gs = groups(d, 3)
    assert sorted(i for g in gs for i in g) == list(range(8))
    assert all(len(g) <= 3 for g in gs)


# --- regressions from the red-team review ------------------------------------


def test_unequal_radii_give_feasible_palette():
    for radii in ([1.8, 1.8, 1, 1, 1, 1], [0.5, 1, 1, 1, 1, 1]):
        p = cmapkit.palette(6, radii=radii, **FAST)
        assert p.diagnostics["max_violation"] <= opt.FEAS_TOL


def test_impossible_radius_raises():
    with pytest.raises(ValueError):
        cmapkit.palette(4, radii=[3, 1, 1, 1], **FAST)


def test_order_with_unequal_radii_refused():
    with pytest.raises(ValueError):
        cmapkit.palette(4, radii=[2.5, 1, 1, 1], order="contrasting", **FAST)


def test_returned_colours_are_feasible_after_rounding():
    p = cmapkit.palette(8, **FAST)
    assert p.diagnostics["max_violation"] <= opt.FEAS_TOL
    assert min(p.diagnostics["background_lightness_difference"]) >= 25 - opt.FEAS_TOL


@pytest.mark.parametrize("bg", ["#fff", "white", (1.0, 1.0, 1.0)])
def test_background_forms(bg):
    assert len(cmapkit.palette(3, background=bg, **FAST)) == 3


@pytest.mark.parametrize("bad", [dict(radii=[1, 0, 1]), dict(radii=[1, 1]),
                                 dict(anchors=[cmapkit.Anchor("#ffffff", -1.0)])])
def test_bad_inputs_raise(bad):
    with pytest.raises(ValueError):
        cmapkit.palette(3, **bad, **FAST)


def test_srgb_mode_respects_hue_bounds():
    from cmapkit.bounds import SRGB_WHITE
    p = cmapkit.palette(6, mode="srgb", starts=2, grid=12)
    assert p.diagnostics["max_violation"] <= opt.FEAS_TOL
    assert min(p.diagnostics["lightness_bound_slack"]) >= -opt.FEAS_TOL
    q = cmapkit.palette(3, mode="srgb", background="#202020", starts=2, grid=12)
    assert "interpolated" in q.diagnostics["bounds"]
    assert q.diagnostics["max_violation"] <= opt.FEAS_TOL


def test_hue_bounds_interpolate_and_blend():
    from cmapkit.bounds import SRGB_WHITE as B
    u = np.array([[0.0, 30.0, 0.0], [0.0, 0.0, 0.0]])  # hue 0 at chroma 30, and grey
    jmin, jmax = B.limits(u)
    assert jmax[0] == pytest.approx(70) and jmin[0] == pytest.approx(35)
    assert jmax[1] == pytest.approx(B.grey_light) and jmin[1] == pytest.approx(B.grey_dark)


def test_observer_priority_trades_normal_for_cvd():
    from cmapkit.space import Observer
    full = cmapkit.palette(5, observers=[Observer("deutan", 1.0, 1.0)], **FAST)
    part = cmapkit.palette(5, observers=[Observer("deutan", 1.0, 0.4)], **FAST)
    n_full = full.diagnostics["scale_by_observer"]["normal"]
    n_part = part.diagnostics["scale_by_observer"]["normal"]
    assert n_part >= n_full - 1e-6


def test_power_objective_runs_and_is_feasible():
    with pytest.warns(UserWarning, match="experimental"):
        p = cmapkit.palette(5, power=3.0, **FAST)
    assert p.diagnostics["max_violation"] <= opt.FEAS_TOL


def test_default_mode_is_srgb_everywhere():
    p = cmapkit.palette(4, starts=2, grid=12)
    assert "lightness_bound_slack" in p.diagnostics
    assert any("deutan" in k for k in p.diagnostics["scale_by_observer"])
    q = cmapkit.palette(4, background="#202020", starts=2, grid=12)
    assert "lightness_bound_slack" in q.diagnostics


def test_band_bounds_reproduce_calibrations_and_exclude_background():
    from cmapkit.bounds import SRGB_BOUNDS, bounds_for
    for bg, tab in SRGB_BOUNDS.items():
        b = bounds_for(bg)
        for k, hdeg in enumerate(tab.hues):
            a, c = 30 * np.cos(np.radians(hdeg)), 30 * np.sin(np.radians(hdeg))
            J = np.arange(0, 100.01, 0.5)
            ok = b.feasible(np.stack([J, np.full_like(J, a), np.full_like(J, c)], -1), 1.0)
            assert J[ok].min() == pytest.approx(tab.dark[k], abs=0.5)
            assert J[ok].max() == pytest.approx(tab.light[k], abs=0.5)
    mid = bounds_for("#808080")
    u = np.array([[mid.j_bg, 30.0, 0.0]])  # a colour at the background's own lightness
    assert not mid.feasible(u, 1.0)[0]


def test_anchors_add_to_defaults_and_min_distance_is_normal_vision():
    p = cmapkit.palette(3, anchors=[cmapkit.Anchor("#ff0000", 10.0)], starts=2, grid=12)
    assert set(p.diagnostics["anchor_distance"]) == {"#ffffff", "#000000", "#ff0000"}
    q = cmapkit.palette(3, anchors=[cmapkit.Anchor("#ff0000", 10.0)], replace_anchors=True,
                     starts=2, grid=12)
    assert set(q.diagnostics["anchor_distance"]) == {"#ff0000"}
    by = p.diagnostics["min_distance_by_observer"]
    assert p.min_distance == pytest.approx(by["normal"])


def test_interpolated_mid_grey_warns():
    with pytest.warns(UserWarning, match="interpolated"):
        cmapkit.palette(3, background="#808080", starts=2, grid=12)
