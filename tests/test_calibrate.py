import matplotlib

matplotlib.use("Agg")

from cmapkit.calibrate import range_page  # noqa: E402


def test_range_page_spans_the_reachable_lightness_and_codes_every_colour():
    fig = range_page("#000000", "#ffffff")
    codes = [t.get_text() for t in fig.axes[0].texts]
    js = sorted({int(c[1:]) for c in codes})
    assert js[0] == 25 and js[-1] == 100          # black is J' 24.3 on black
    assert {c[0] for c in codes} == set("ABCDEFGHIJKL")
    assert "A55" in codes and "L95" in codes
    w = range_page("#ffffff", "#000000")
    assert min(int(t.get_text()[1:]) for t in w.axes[0].texts) <= 15
    assert abs(w.get_figwidth() / w.get_figheight() - 16 / 9) < 1e-9
