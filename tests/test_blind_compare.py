import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import blind_compare as bc  # noqa: E402


def _rows(results):
    return [dict(left=a, right=b, choice=c) for a, b, c in results]


def test_wilson_interval_contains_the_share_and_narrows():
    lo, hi = bc.wilson(8, 10)
    assert lo < 0.8 < hi
    assert lo == pytest.approx(0.49, abs=0.01) and hi == pytest.approx(0.943, abs=0.01)
    lo2, hi2 = bc.wilson(80, 100)
    assert hi2 - lo2 < hi - lo
    assert bc.wilson(0, 0) == (0.0, 1.0)


def test_bradley_terry_recovers_a_ratio_and_stays_finite():
    # a is preferred to b three times in four: p_a / p_b is near 3.
    p = bc.bradley_terry(["a", "b"], [[0, 300], [100, 0]])
    assert p["a"] / p["b"] == pytest.approx(3.0, rel=0.02)
    assert p["a"] * p["b"] == pytest.approx(1.0)
    # A map that wins every trial has a finite strength.
    p = bc.bradley_terry(["a", "b", "c"], [[0, 5, 5], [0, 0, 3], [0, 2, 0]])
    assert np.isfinite(p["a"]) and p["a"] > p["b"] > p["c"]


def test_tally_counts_sides_and_ties():
    rows = _rows([("a", "b", "left"), ("b", "a", "left"), ("a", "b", "none"),
                  ("c", "a", "right"), ("b", "c", "left")])
    names, table, w = bc.tally(rows)
    assert names == ["a", "b", "c"]
    by = {t["map"]: t for t in table}
    assert (by["a"]["shown"], by["a"]["wins"], by["a"]["losses"], by["a"]["none"]) == (4, 2, 1, 1)
    assert (by["c"]["wins"], by["c"]["losses"]) == (0, 2)
    assert w[0, 1] == 1.5 and w[1, 0] == 1.5
    assert table[-1]["map"] == "c"
    text = bc.format_tally(rows)
    assert "5 trials" in text and "a  against  b:  1, 1, 1" in text
    assert bc.format_tally([]) == "No trials are recorded."


def test_next_pair_shows_each_pair_equally_often():
    rng = np.random.default_rng(0)
    names, rows = ["a", "b", "c", "d"], []
    for _ in range(18):
        left, right = bc.next_pair(names, rows, rng)
        assert left != right
        rows.append(dict(left=left, right=right, choice="none"))
    counts = {}
    for r in rows:
        key = frozenset((r["left"], r["right"]))
        counts[key] = counts.get(key, 0) + 1
    assert len(counts) == 6 and set(counts.values()) == {3}
    assert {r["left"] for r in rows} == set(names)        # the sides vary


def test_log_is_appended_and_the_last_row_can_be_removed(tmp_path):
    log = tmp_path / "log.csv"
    assert bc.read_log(log) == [] and not bc.drop_last_row(log)
    for choice in ("left", "none"):
        bc.append_row(log, dict(time="t", image="i", left="a", right="b", choice=choice,
                                chosen="", rejected="", seconds="1.0", scale="sqrt", crop="",
                                crop_x="", crop_y=""))
    assert [r["choice"] for r in bc.read_log(log)] == ["left", "none"]
    assert bc.drop_last_row(log)
    assert [r["choice"] for r in bc.read_log(log)] == ["left"]
    assert log.read_text().splitlines()[0].split(",") == bc.FIELDS


def test_resolve_finds_experimental_and_matplotlib_names():
    maps = {"heatA-n (exp.)": np.zeros((4, 3)), "path10": np.ones((4, 3))}
    out = bc.resolve(["heatA-n", "path10", "cividis"], maps)
    assert list(out) == ["heatA-n", "path10", "cividis"] and out["cividis"].shape[1] == 3
    with pytest.raises(SystemExit):
        bc.resolve(["no-such-map", "path10"], maps)
    with pytest.raises(SystemExit):
        bc.resolve(["path10"], maps)


def test_window_records_choices_offscreen(tmp_path, monkeypatch):
    pytest.importorskip("PySide6")
    from PIL import Image
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")     # no window on a desktop
    from matplotlib.backends.qt_compat import QtCore, QtWidgets
    rng = np.random.default_rng(0)
    for k in range(2):
        Image.fromarray(rng.integers(0, 60000, (80, 120)).astype(np.uint16)).save(
            tmp_path / f"im{k}.png")
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    ramp = np.linspace(0, 1, 64)[:, None]
    tables = {"grey": np.repeat(ramp, 3, 1).astype(np.float32),
              "red": (ramp * [1, 0, 0]).astype(np.float32),
              "blue": (ramp * [0, 0, 1]).astype(np.float32)}
    log = tmp_path / "log.csv"
    blind = bc.Blind(bc.find_images([tmp_path]), tables, log, trials=4, crop=50, seed=3)
    monkeypatch.setattr(blind, "show_tally", lambda: None)
    blind.win.show()
    app.processEvents()
    shown = (blind.current["left"], blind.current["right"])
    assert blind.current["rgb"][0].shape == (50, 50, 3)
    blind.choose("left")
    blind.choose("none")
    blind.undo()
    for choice in ("right", "left", "right"):
        blind.choose(choice)
    app.processEvents()
    rows = bc.read_log(log)
    assert [r["choice"] for r in rows] == ["left", "right", "left", "right"]
    assert (rows[0]["left"], rows[0]["right"]) == shown and rows[0]["chosen"] == shown[0]
    assert all(r["crop"] == "50" for r in rows)
    assert not blind.win.isVisible()                    # finished after four trials
    assert QtCore.QCoreApplication.instance() is app
