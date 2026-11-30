import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import absolute_maps as am  # noqa: E402
import order_maps as om  # noqa: E402
from cmapkit.hdrmaps import readable  # noqa: E402


def test_wave_start_has_a_trend_of_lightness_with_waves_upon_it():
    x = am.start_of(dict(turns=2, waves=6, amplitude=8))
    assert x.min() >= 0.0 and x.max() <= 1.0
    j = readable.coordinates(x, samples=400)[0][:, 0]
    assert j[-1] - j[0] > 60.0
    falls = np.diff(j) < 0
    assert 5 <= np.sum(falls[1:] & ~falls[:-1]) <= 7        # six stretches of falling lightness
    scale = readable.order_scale(readable.lab(x)[:, 0], 1.0)
    assert 0.03 < scale < 0.3


def test_starts_from_matplotlib_and_from_a_polyline():
    cw = am.start_of("mpl:coolwarm")
    assert cw.shape == (256, 3)
    assert np.allclose(am.start_of("mpl:coolwarm!"), cw[::-1])
    assert am.start_of([[0, 0, 0], [1, 1, 1]]).shape == (2, 3)
    assert am.start_of("heatA-n").shape[1] == 3            # a stored map


def test_recipes_start_from_known_maps_and_trials_are_labelled_once():
    for name, r in am.RECIPES.items():
        if isinstance(r["start"], str) and not r["start"].startswith("mpl:"):
            assert r["start"] in am.RECIPES, name
    labels = [j[0] for jobs in om.TRIALS.values() for j in jobs]
    assert len(labels) == len(set(labels))


def test_measures_of_grey():
    m = om.measures(np.linspace(0, 1, 256)[:, None].repeat(3, 1))
    assert m["tol"] == [None] * 4 and max(m["L_back"]) == 0.0
    assert all(abs(length - 107) < 1 for length in m["L"])
    assert max(m["H_range"]) < 0.01


def test_neo_recipes_pass_the_turn_of_each_stage(monkeypatch):
    seen = []

    def fake(x, stages, settings, rounds=40, seconds=None, report=None):
        seen.append((stages, settings.get("turn")))
        info = dict(step_dev=0.0, locate=0.0, light=0.0, slow=0.0, step=1.0, length=1.0)
        return np.asarray(x)[:: max(1, len(x) // stages[0])][: stages[0]], info, dict(settings)

    monkeypatch.setattr(am, "lengthened", fake)
    monkeypatch.setattr(readable, "readability", lambda lut, tol: {})
    for name in am.NEO:
        r = am.RECIPES[name]
        stages = r["m"] if isinstance(r["m"], list) else [r["m"]]
        assert len(r.get("turns", stages)) == len(stages), name
    seen.clear()
    name, entry = am._build_one(("neo-viridis", am.start_of("mpl:viridis"), 1))
    assert seen == [([40], 90.0), ([60], 30.0)]
    assert entry["recipe"]["settings"]["turn"] == 30.0


def test_shipped_maps_match_the_built_maps(tmp_path):
    out = tmp_path / "readable.json"
    am.ship(out)
    assert out.read_text() == am.SHIPPED.read_text()
