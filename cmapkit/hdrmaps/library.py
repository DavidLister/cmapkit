"""The colour maps shipped with hdrmaps, and images rendered through them.

Each map is stored as the points of an optimised curve in sRGB, with the
measures taken when it was made. The map itself is the polyline through the
points, sampled at equal steps of colour difference in normal vision
(paths.PathMap). The maps fall in two families:

- neo: common maps lengthened while keeping their appearance: the
  sequential maps viridis, cividis, plasma, magma, inferno, turbo and jet,
  the diverging maps coolwarm, bwr, RdBu, RdYlBu and PuOr, and the
  light-to-dark maps YlOrRd, OrRd, PuRd and RdPu (docs/neo-maps.md);
- hdr: long maps for images of high dynamic range, in order of length:
  hdr-u, whose colours are unique, so that a value can be read from its
  colour; hdr-u20 and hdr-u10, whose colours are unique down to a colour
  difference of 20 or 10 (mono, loc20 and loc10 of docs/absolute-maps.md);
  and hdr-10 and hdr-20, paths through a large MCCP palette whose colours
  recur (docs/hdrmaps.md). Version 0.1.0 named the last two path10 and
  path20, and those names are still accepted.

The neo maps and hdr-u, hdr-u20 and hdr-u10 are stored in
data/readable.json (made by tools/absolute_maps.py ship), and hdr-10 and
hdr-20 in data/maps.json (made by tools/make_hdrmaps.py).
"""

import copy
import json
from functools import lru_cache
from importlib.resources import files

import numpy as np

from .noise import blur_for_length, noise_sd, scale
from .paths import PathMap


FAMILIES = ("neo", "hdr")
ALIASES = {"path10": "hdr-10", "path20": "hdr-20"}      # the names of version 0.1.0


@lru_cache(maxsize=1)
def _data():
    def read(f):
        return json.loads(files(__package__).joinpath(f"data/{f}").read_text())["maps"]
    maps = dict(read("readable.json"))
    for name, entry in read("maps.json").items():
        maps[name] = dict(entry, family="hdr", note="docs/hdrmaps.md")
    return {"maps": maps}


def _known(name):
    name = ALIASES.get(name, name)
    if name not in _data()["maps"]:
        raise KeyError(f"No shipped map {name!r}; the maps are {', '.join(names())}")
    return _data()["maps"][name]


def names(family=None):
    """Names of the shipped maps, by family in the order of FAMILIES, or of
    one family."""
    if family is not None and family not in FAMILIES:
        raise ValueError(f"family must be one of {FAMILIES}, not {family!r}")
    maps = _data()["maps"]
    return [n for f in FAMILIES if family in (None, f) for n in maps if maps[n]["family"] == f]


def info(name):
    """The record of a shipped map: its family, the note that describes it,
    its measures for each observer, and the settings of its construction.
    For hdr-10 and hdr-20 the measures are the length, speed ratios and
    separation of measure.assess, with the thickness, the sharpest turn and
    the palette; for the others they are those of readable.readability
    (length, locating tolerance, reading error and lightness, at the
    tolerances 5, 10 and 20)."""
    d = {k: v for k, v in _known(name).items() if k != "points"}
    return copy.deepcopy(d)


@lru_cache(maxsize=None)
def path_map(name):
    """The shipped map `name` as a PathMap."""
    return PathMap(np.asarray(_known(name)["points"], float), "linear")


def colormap(name, n=1024):
    """The shipped map `name` as a matplotlib colormap of n entries."""
    from matplotlib.colors import ListedColormap
    m = path_map(name)
    return ListedColormap(m(np.linspace(0, 1, n)), name=f"cmapkit.hdrmaps.{name}")


def _lut(cmap):
    """sRGB table (n, 3) of a shipped map name, a matplotlib colormap or its
    name, or an array of sRGB values."""
    if isinstance(cmap, str):
        cmap = ALIASES.get(cmap, cmap)
        if cmap in _data()["maps"]:
            return path_map(cmap).lut
        import matplotlib
        try:
            cmap = matplotlib.colormaps[cmap]
        except KeyError:
            raise ValueError(f"{cmap!r} is neither a shipped map ({', '.join(names())}) "
                             "nor a matplotlib colormap") from None
    if hasattr(cmap, "N") and callable(cmap):
        return np.asarray(cmap(np.linspace(0, 1, max(cmap.N, 256))), float)[:, :3]
    lut = np.asarray(cmap, float)
    if lut.ndim != 2 or lut.shape[1] not in (3, 4) or len(lut) < 2:
        raise ValueError(f"A colour table must be (n, 3) sRGB values; got shape {lut.shape}")
    return lut[:, :3]


def render(image, cmap="hdr-20", kind="sqrt", blur=0.0, threshold=3.0, low=0.1,
           high=99.9):
    """An image in colour, through a shipped map or a table of sRGB colours.

    image: raw values (H, W). They are clipped at the percentiles low and
        high and scaled to [0, 1] by `kind` (maps.scale); 'sqrt' makes shot
        noise equal at every level, as the noise model assumes.
    cmap: the name of a shipped map, a matplotlib colormap or its name, or
        sRGB values (n, 3) in [0, 1] at equal steps of the data.
    blur: the standard deviation of a Gaussian blur in pixels, 0 (the
        default) for none, or 'matched' for the blur at which the map shows
        the noise at `threshold` colour differences per noise standard
        deviation in normal vision (noise.py, equation (2)). A blur changes
        the image, and in a scientific image the change can be taken for
        structure. Without a blur the eye averages neighbouring pixels, and
        the map still serves when single pixels are not resolved.

    Returns (rgb, details): rgb is (H, W, 3) in [0, 1], and details gives
    the noise sigma0 of the scaled image (nan if it cannot be estimated),
    the blur applied, the map's length L in normal vision, and the colour
    difference per noise standard deviation shown, in normal vision, after
    the blur. Observers for whom the map is longer (hdr-20 for tritan
    vision) see the noise in proportion to their length."""
    from scipy.ndimage import gaussian_filter
    from .noise import kernel_gain, map_length

    image = np.asarray(image, float)
    if image.ndim != 2:
        raise ValueError(f"render needs a grey image (H, W), not shape {image.shape}; "
                         "for an RGB file of a grey image, pass image[..., 0]")
    if not np.isfinite(image).all():
        raise ValueError("The image has values that are not finite; fill or crop them first")
    if np.ptp(image) == 0:
        raise ValueError("The image is constant")
    if isinstance(cmap, str):
        cmap = ALIASES.get(cmap, cmap)
    if isinstance(cmap, str) and cmap in _data()["maps"]:
        m = path_map(cmap)
        lut, length = m.lut, m.length
    else:
        lut = _lut(cmap)
        length = map_length(lut)[0]
    t = scale(image, kind, low, high)
    if isinstance(blur, str):
        if blur != "matched":
            raise ValueError(f"blur must be 'matched' or a number of pixels, not {blur!r}")
        sigma0 = noise_sd(t)
        s = blur_for_length(sigma0, length, threshold)
    else:
        s = float(blur)
        try:
            sigma0 = noise_sd(t)
        except ValueError:      # no noise to measure, and none is needed
            sigma0 = float("nan")
    if s > 0:
        t = gaussian_filter(t, s)
    idx = np.clip(np.round(t * (len(lut) - 1)), 0, len(lut) - 1).astype(int)
    details = dict(sigma0=sigma0, blur=s, length=length,
                   noise_shown=length * sigma0 * kernel_gain(s))
    return lut[idx], details
