# cmapkit

cmapkit is a Python package for designing colours for plots and images in
CAM16-UCS, a colour space in which equal distances look equally different.
It gives three kinds of colour scheme.

MCCP (maximum contrast colour picking) chooses the colours of a categorical
plot. Given the number of data series N, it chooses N colours so that the
two least distinct colours are as distinct as its optimiser can make them.
The colours are chosen for that N and for the background of the plot. They
are also kept apart for readers with the common deficiencies of colour
vision, to a stated fraction of the separation that normal vision receives.

![Default palettes for N from 3 to 30 on white](https://raw.githubusercontent.com/DavidLister/cmapkit/main/docs/img/srgb_palettes.png?v=90ada8e4)

The subpackage hdrmaps gives long colour maps for images, such as electron
micrographs, in which detail lies at many levels of the signal at once. A
long map holds a large colour difference from one end to the other, so
that small differences in the data show at every level. Every map is built
by an optimiser that lengthens a curve in CAM16-UCS while keeping it
uniform, and readable in a stated sense, for normal vision and for
simulated protan, deutan and tritan vision. The maps fall in two families.

- neo: common maps lengthened with their appearance kept. These are the
  sequential maps viridis, cividis, plasma, magma, inferno, turbo and jet,
  the diverging maps coolwarm, bwr, RdBu, RdYlBu and PuOr, and the
  light-to-dark maps YlOrRd, OrRd, PuRd and RdPu.
- hdr: maps for images of high dynamic range, from hdr-u, whose colours
  are unique so that a value can be read from the colour alone, to hdr-20,
  whose colours recur but which is the longest map of the package, for the
  finest contrast.

![Every shipped map, by family, in normal vision](https://raw.githubusercontent.com/DavidLister/cmapkit/main/docs/img/hdrmaps_gallery.png?v=17f0da07)

The module multi gives multi-diverging maps, for data with several
critical values, such as a quantity whose values below 0, between 0 and 1,
and above 1 mean different things. Each critical value, or bound, is shown
by a near-white colour, and each segment of the data between bounds by
colours of its own. The colour changes fastest near each bound, so that
the segment in which a value lies can be seen from its colour. The two
outer segments run to minus and plus infinity.

![The multi-diverging maps for one to six bounds, each in normal vision above simulated deutan vision, and two test fields](https://raw.githubusercontent.com/DavidLister/cmapkit/main/docs/img/multi_maps.png?v=9a1d23be)

cmapkit works with matplotlib. Section 7 compares the palettes and maps
with those in common use. The package is at the alpha stage (version
0.3.1), and its interface may change.

## 1. Installation

```
pip install cmapkit
```

cmapkit requires numpy and scipy. The matplotlib helpers also require
matplotlib, which `pip install "cmapkit[matplotlib]"` installs with it. The
version under development is installed with
`pip install git+https://github.com/DavidLister/cmapkit`.

## 2. Use

### 2.1 Palettes

```python
import cmapkit

pal = cmapkit.palette(8)                       # eight colours for a white background
pal.hex                                        # ['#...', ...]
pal.min_distance                               # least distance between two colours

cmapkit.palette(8, background="#000000")       # for a black background
cmapkit.palette(8, order="contrasting")        # neighbours as different as possible
```

With matplotlib:

```python
import matplotlib.pyplot as plt

cmapkit.use(8)                 # colour cycle for figures drawn from now on

fig, ax = plt.subplots()
for y in data:
    ax.plot(y, label=...)
ax.legend()
cmapkit.recolor(ax)            # recolour the series already drawn, and the legend
```

`use` takes the background from the current matplotlib style. `recolor`
takes it from the axes, and accepts a list of axes or a whole figure, so that
series on twin axes or several panels are coloured together.

With default settings, palettes with N from 1 to 50 on white, black and
#333333 (a common dark-grey plot background) are precomputed and returned
at once. Other palettes are computed on request, in a few seconds at small
N and in one or two minutes at N = 50. The functions above are also
available as `cmapkit.mccp`, for example `cmapkit.mccp.palette`.

### 2.2 Maps

```python
import matplotlib.pyplot as plt
import cmapkit.hdrmaps as hdr

hdr.names()                               # every shipped map, by family
hdr.names("neo")                          # ['neo-viridis', 'neo-cividis', ...]

cmap = hdr.colormap("neo-cividis")        # a matplotlib colormap
plt.imshow(hdr.scale(image, "sqrt"), cmap=cmap)

rgb, details = hdr.render(image, "hdr-u") # sRGB in [0, 1], without blur
plt.imshow(rgb)
hdr.info("hdr-u")                         # family, measures and construction
```

`scale` clips the image at the 0.1 and 99.9 percentiles and takes its
square root, as `render` does, and a colour map from `colormap` is applied
to the scaled image. `render` also returns, in `details`, the noise of the
image and the length of the map, and can blur the image to match its
noise. Section 8 of
[docs/hdrmaps.md](https://github.com/DavidLister/cmapkit/blob/main/docs/hdrmaps.md)
gives the other functions. `tools/compare_images.py` shows an image through
two maps side by side, with a browser of the file system, and
`tools/blind_compare.py` compares maps by preference without their names.

### 2.3 Multi-diverging maps

```python
import matplotlib.pyplot as plt
import cmapkit

cmap, norm = cmapkit.multi.multimap([0, 1])            # bounds at 0 and 1
plt.imshow(data, cmap=cmap, norm=norm)
plt.colorbar(extend="both")

cmapkit.multi.multimap([-1, 0, 1], colours="mccp")            # MCCP colours
cmapkit.multi.multimap([-1, 0, 1], colours="mccp", rho=None)  # one MCCP colour per segment
cmapkit.multi.multimap([0, 1], speed=30, width=0.001)         # sharper at the bounds
cmapkit.multi.multimap([0, 1], mode="saturate")               # every finite value has a colour
```

`multimap` returns a matplotlib colormap and a norm that puts each bound
at its place on the map. Between the bounds the norm is linear. Beyond the
outer bounds it is linear to the limits of the data with `mode="range"`
(the default), as matplotlib's TwoSlopeNorm is. With `mode="saturate"` a
value at a distance d beyond an outer bound is placed at the fraction
d / (d + c) of the outer part of the map, so that the colour approaches the
end of the map as the value tends to infinity; the scale c (`scale`) is by
default the one at which the norm has no kink at the bound. `speed` and
`width` set how sharply the colour changes at the bounds, and `rho`,
`same_lightness`, `turn` and `chroma_turn` how each segment between two
bounds turns (Section 3.3). `j_pivot` sets the lightness of the bounds,
and `j_max` the greatest lightness of the MCCP colours.

## 3. The colour maps

### 3.1 Length and readability

The length of a map is the total colour difference along it, in the
measure that MCCP uses (Section 4). On this scale grey is 107 long and
viridis 132. A longer map shows a small difference in the data as a larger
difference of colour. A path that turns back and forth also gains length,
but it raises the difference between neighbouring values without helping
to tell apart values further apart. The maps are therefore also judged by
their effective length, the length of a straight, uniform map from which a
value is read to the same mean accuracy when colours closer than 5 cannot
be told apart.

A map is distance-monotone when its colours grow steadily more different
from any colour of the map in both directions along it. A colour of such a
map occurs in one place only, and its value can be read from the colour. A
map locatable to a tolerance δ0 meets this up to a colour difference of
δ0: no two places of the map further apart than δ0 have colours closer
than δ0. Every neo map, and hdr-u, hdr-u20 and hdr-u10, is
distance-monotone or locatable to a stated tolerance for each of the four
observers (normal, and simulated protan, deutan and tritan). Each has
steps equal in normal vision and within 30 per cent of one another for the
colour-deficient observers.

### 3.2 Families

The neo maps start from common maps and are lengthened under these
conditions with smooth turns, so that they keep the sequence of hues of
their originals. The sequential maps are distance-monotone and rise in
lightness, except neo-turbo and neo-jet, which keep the rise and fall of
lightness of turbo and jet and are locatable to a tolerance of about 20. The
diverging maps keep the light middle of their originals and their range
of lightness, and are locatable to tolerances of 19 to 25. The
light-to-dark maps run, like
their originals, from a pale colour to a deep red or purple, so that on a
white background the darker and the warmer colour both stand for the
higher value; they are distance-monotone and keep the range of lightness
of their originals. In effective length the neo maps are 8 to 77 per cent
longer than their originals in normal vision, and 5 to 109 per cent for
the colour-deficient observer who sees each least
([docs/neo-maps.md](https://github.com/DavidLister/cmapkit/blob/main/docs/neo-maps.md)).
They are the first choice where a common map is already in use.

The hdr maps are made as long as possible for a stated uniqueness of their
colours, and the table lists them in order of that uniqueness.

| Map | Length | Colours | Built from |
|---|---|---|---|
| hdr-u | 201 | unique: a value can be read from its colour | a helix rising in lightness |
| hdr-u20 | 253 | unique down to a colour difference of 20 | a helix rising in lightness |
| hdr-u10 | 330 | unique down to a colour difference of 10 | a helix rising in lightness |
| hdr-10 | 302 | recur at a colour difference of about 2 | a path through a 10-colour MCCP palette |
| hdr-20 | 594 | recur at a colour difference of about 0.6 | a path through a 20-colour MCCP palette |

hdr-u, hdr-u20 and hdr-u10 rise in lightness. hdr-u is the longest map
found whose colours are unique for every observer
([docs/absolute-maps.md](https://github.com/DavidLister/cmapkit/blob/main/docs/absolute-maps.md),
in which the three are named mono, loc20 and loc10). hdr-10 and hdr-20 serve
where fine contrast matters more than reading a value, and hdr-20 is the
longest map of the package; their distant parts are kept at least 3 apart for every observer,
so that the map does not cross itself
([docs/hdrmaps.md](https://github.com/DavidLister/cmapkit/blob/main/docs/hdrmaps.md)).

Maps were also built that use warmth, measured by the heat index of Ou et
al. (2004), as a second cue to which value is the higher
([docs/order-maps.md](https://github.com/DavidLister/cmapkit/blob/main/docs/order-maps.md)).
They are not shipped, since a neo map of similar appearance matches each,
within 2, or exceeds it in effective length (Section 5.4 of docs/neo-maps.md).

Table 1 gives the measures of the shipped maps and of eight reference maps;
Tables 1 and 2 of docs/neo-maps.md give those of every original. L is the
length and L_e the effective length, each in normal vision and for the
observer who sees the map least, and δ0 is the least locating tolerance
over the observers ("none" for a distance-monotone map).

Table 1. Length, effective length and locating tolerance.

| Map | Family | L normal | L least | L_e normal | L_e least | δ0 |
|---|---|---|---|---|---|---|
| neo-viridis | neo | 163 | 143 | 158 | 123 | none |
| neo-cividis | neo | 151 | 136 | 145 | 116 | none |
| neo-plasma | neo | 156 | 137 | 153 | 122 | none |
| neo-magma | neo | 180 | 155 | 178 | 138 | none |
| neo-inferno | neo | 175 | 150 | 173 | 136 | none |
| neo-turbo | neo | 279 | 233 | 275 | 210 | 19.9 |
| neo-jet | neo | 304 | 260 | 300 | 238 | 20.0 |
| hdr-u | hdr | 201 | 166 | 185 | 138 | none |
| hdr-u20 | hdr | 253 | 201 | 240 | 159 | 18.9 |
| hdr-u10 | hdr | 330 | 270 | 310 | 214 | 7.2 |
| neo-coolwarm | neo | 221 | 168 | 218 | 147 | 19.0 |
| neo-bwr | neo | 225 | 189 | 221 | 168 | 19.9 |
| neo-RdBu | neo | 274 | 231 | 270 | 208 | 20.0 |
| neo-RdYlBu | neo | 260 | 213 | 256 | 189 | 25.1 |
| neo-PuOr | neo | 296 | 243 | 292 | 215 | 20.0 |
| neo-YlOrRd | neo | 134 | 106 | 130 | 90 | none |
| neo-OrRd | neo | 128 | 108 | 123 | 93 | none |
| neo-PuRd | neo | 141 | 112 | 137 | 97 | none |
| neo-RdPu | neo | 146 | 127 | 142 | 111 | none |
| hdr-10 | hdr | 302 | 273 | 268 | 70 | 2.3 |
| hdr-20 | hdr | 594 | 498 | 467 | 86 | 0.6 |
| grey | | 107 | 107 | 102 | 102 | none |
| cividis | | 106 | 98 | 103 | 95 | none |
| viridis | | 132 | 108 | 131 | 100 | none |
| turbo | | 252 | 202 | 212 | 101 | 4.9 |
| bwr | | 152 | 149 | 125 | 121 | 8.4 |
| coolwarm | | 145 | 135 | 134 | 121 | 42.6 |
| RdYlBu | | 186 | 169 | 162 | 143 | 33.4 |
| OrRd | | 97 | 84 | 85 | 73 | none |

The length a map needs is set by the noise of the image: a map shows the
noise as a colour difference proportional to its length. Sections 3 and 4
of [docs/hdrmaps.md](https://github.com/DavidLister/cmapkit/blob/main/docs/hdrmaps.md)
give the model, and `render` reports the noise shown.

### 3.3 Multi-diverging maps

A multi-diverging map serves data with N bounds b_1 < ... < b_N, which
divide it into N + 1 segments. Each bound is shown by a light colour, its
pivot, of lightness J' 95 or 90 (for the two sets of colours below) and a
faint tint, of chroma M' about 8. By eye the pivots look white. Their tints
differ from bound to bound by colour differences of 4 to 16, and with four
or more MCCP bounds some coincide, so that the colour near a bound shows
that a bound is near more plainly than which bound it is. Each segment runs
from its pivots towards colours of its own, and the two outer segments
darken towards their ends. The colour is continuous. Its speed,
the colour difference per unit of the colour bar, is

    v(x) = V [1 + (e - 1) w / (d(x) + w)],

where d(x) is the distance on the bar from x to the nearest pivot, e
(`speed`) is the ratio of the speed at a pivot to the speed far from one,
w (`width`) is a fraction of the bar, and V is a constant. The speed falls
as 1/d away from a pivot, so that the colour leaves a bound quickly and
the band about it in which the segment of a value cannot be told is
narrow. As w tends to zero with (e - 1) w held, the map tends to one with
a jump at each bound. The defaults are e = 12 and w = 0.004.

An inner segment is light at both of its ends, so that its two halves
would mirror each other, and a value just above one bound would look like
a value just below the next. Each segment therefore turns as it passes
its colour. Two sets of colours are given. With `colours="hues"`, for one
to four bounds, each segment has a hue chosen by a search, a chroma that is
a fixed share of the greatest the screen can show at its lightness, and a
turn of hue of 30 degrees across it. With `colours="mccp"`, for one to six
bounds, the colours are an MCCP palette made for colour maps (Section 4),
whose colours differ in lightness as well as in hue. By default MCCP
chooses for each inner segment a pair of colours, through which the
segment turns, and keeps the two colours of a pair at least the fraction
ρ (`rho`, 0.4 by default) of the spacing of the segments apart. This uses
a factor on the spacing required of chosen pairs of colours (`pair_scale`,
Section 6). MCCP enforces only this least distance, so that the turns
differ in size from segment to segment. With `same_lightness=True` the two
colours of each pair are brought to one lightness, and with `rho=None`
each segment has one MCCP colour, about which `turn` and `chroma_turn` set
turns of hue and chroma of equal colour difference for every segment.
Pairs with ρ of 0.25, 0.4 and 0.6 are stored. The lightest MCCP colours are
darkened to J' 85. The order of the colours along the map and the tints of
the pivots are those, of all tried, for which the measure below is
least.

The measure is the ambiguous share of the bar: the share of the bar at
which the colour lies within a colour difference of 10 of some colour of
another segment, for each of the four observers. Protan and deutan vision
keeps two hues, a blue and a yellow, besides neutral (Brettel et al.
1997), so that for these observers hue alone separates about three
segments. Beyond that, lightness must separate them, and the MCCP colours
do so better.

Table 2. Ambiguous share of the bar, for the observer who fares worst, and
length in normal vision.

| Bounds | Ambiguous, hues | Ambiguous, mccp | Ambiguous, mccp with rho=None | L hues | L mccp |
|---|---|---|---|---|---|
| 1 | 6 % | 8 % | 8 % | 190 | 223 |
| 2 | 12 % | 22 % | 16 % | 292 | 327 |
| 3 | 28 % | 26 % | 13 % | 393 | 437 |
| 4 | 45 % | 34 % | 30 % | 510 | 467 |
| 5 | | 61 % | 27 % | | 745 |
| 6 | | 69 % | 39 % | | 689 |

The pairs make the two halves of each inner segment plainly different,
which the author judged by eye the most useful setting in general. They
cost a larger ambiguous share, above all with five or six bounds, where one
colour per segment (`rho=None`) keeps the segments further apart. The best
setting depends on the number of bounds and on their spacing in the data,
and the settings are therefore left to the user.

The maps were also lengthened by the optimiser of the other maps, freely
and with each point held near the analytic curve. The optimised maps were
9 to 28 per cent longer but looked duller and greyer to the author, and
the analytic construction was kept. `tools/multi_maps.py` draws the figure
and repeats the searches and the choice of the pairs.

## 4. Method of the palettes

Fixed palettes such as matplotlib's tab10 have a set number of colours K. If
a plot has more series than K, colours repeat. If it has fewer, the first N
colours are used, and these are not the best set of N. MCCP computes a set
for each N.

Colour difference is measured in CAM16-UCS (Li et al. 2017). Lightness
differences are divided by K_L = 0.77, the lightness weight that Luo et
al. (2006) fitted to large colour differences. When test figures were
inspected by eye without this weight, pairs differing mainly in lightness
looked more distinct than the measure predicted, and pale pairs of equal
lightness less distinct. The maps use the same measure.

A colour is admitted only if it shows well against the background. How light
or dark a colour may be depends on its hue: yellows and greens can be light,
blues and violets dark. This follows the shape of the range of colours a
screen can show. These limits were judged by eye (Section 5).

About 8 % of men and 0.4 % of women of European descent have a red–green
deficiency of colour vision (Birch 2012). MCCP simulates the three kinds of
dichromat by the method of Machado et al. (2009). Deutans and protans lack
the medium- and the long-wavelength cones respectively; tritans, who are
rare, lack the short-wavelength cones.

Each simulated observer must see every pair of colours separated by at
least a stated fraction of the separation required for normal vision: 0.6
for deutans and protans, and 0.2 for tritans, because tritan deficiency is
rare. Requiring
the full separation for every observer confines a palette to the
differences that deutans and protans share with normal vision, mainly
lightness and blue–yellow. The fraction 0.6 keeps most of the separation for
normal vision.

MCCP maximises the least separation by numerical optimisation and then
spreads apart the colours that do not limit it. The colours are rounded to
8-bit values.
[docs/design.md](https://github.com/DavidLister/cmapkit/blob/main/docs/design.md)
gives the formulation and method.

## 5. Calibration

The lightness limits were judged by the author on an LG DualUp monitor in a
moderately lit room, on white, black and #333333 backgrounds. The monitor was
in a wide-gamut (DCI-P3) mode at the time, which showed colours somewhat more
saturated than a standard sRGB display does. On two sRGB monitors the charts
and palettes looked very similar; docs/calibration.md estimates the
effect. For other backgrounds the limits are interpolated in the
background's lightness, and MCCP warns when this happens for a mid-tone
background, where the interpolation is least certain.
`diagnostics["bounds"]` states whether the limits used were measured or
interpolated.
[docs/calibration.md](https://github.com/DavidLister/cmapkit/blob/main/docs/calibration.md)
gives the procedure and the measured values, with instructions for
calibrating another background or display.

![A ten-colour palette on black](https://raw.githubusercontent.com/DavidLister/cmapkit/main/docs/img/mccp10_srgb_cvd_black.png?v=f3e730e8)

The figure shows a ten-colour palette on black, as seen with normal vision
(top row) and by the three simulated dichromats. Each row holds, on the
left, a ring figure in which every pair of colours touches twice
([docs/test-figures.md](https://github.com/DavidLister/cmapkit/blob/main/docs/test-figures.md)),
in the centre the six closest pairs with their distances, and on the right
a sample plot. `cmapkit.mccp.figures.report_figure` draws it for any
palette.

## 6. Options of the palettes

| Argument | Meaning |
|---|---|
| `n` | Number of colours. |
| `background` | Background colour, as `'#rrggbb'`, a matplotlib name, or an RGB triple. Default white. |
| `text` | Colour of text and axes, which the palette is kept clear of. Default black on light backgrounds, white on dark ones. |
| `order` | None (the default): no particular order. `'similar'`: neighbouring colours alike. `'contrasting'`: neighbours as different as possible. An integer G: groups of G colours, each well separated, for example to pair with line styles. |
| `observers` | Simulated observers, for example `[cmapkit.Observer("deutan", 1.0, 0.6)]`: type, severity from 0 to 1, and fraction of the normal-vision separation guaranteed. `[]` designs for normal vision alone. |
| `radii` | One number per colour. A colour with a larger radius is kept further from the others and from the background. |
| `fixed` | Colours already in use, which the new colours are kept apart from. |
| `pair_scale` | A symmetric N by N array of factors on the spacing required of each pair of colours, 1 by default. A pair with factor 0.4 may lie 0.4 of the spacing apart, for colours meant to be related. |
| `anchors` | Further colours to keep clear of, each `cmapkit.Anchor(colour, clearance)`, added to the background and text anchors (clearances 20 and 15). `replace_anchors=True` replaces those. |
| `mode` | `'auto'` (the default, currently the same as `'srgb'`), `'srgb'`, or `'standard'`. The standard mode uses unweighted CAM16-UCS, one lightness limit for all hues, and normal vision only unless observers are given. |

Each palette carries `min_distance`, the least distance between two of its
colours for normal vision, and `diagnostics`, which include:

- the least distance for each observer;
- the scale achieved, which is the least distance divided by twice the
  observer's fraction;
- the pairs and conditions that limit it;
- the source of its lightness limits.

## 7. Comparisons

### 7.1 Palettes

The first figure compares MCCP, on white, with six common palettes, each
drawn at the number of colours for which it was designed: Tol bright (7),
Okabe–Ito (8, with black), ColorBrewer Dark2 (8) and Set1 (9), and
matplotlib's tab10 and petroff10 (10). The MCCP palette of the same N
stands before each group, labelled in bold. Each disc holds every colour of
a palette once in each ring, arranged so that every pair of colours meets
at least twice
([docs/test-figures.md](https://github.com/DavidLister/cmapkit/blob/main/docs/test-figures.md)).
The rows show normal vision and simulated deutan, protan and tritan
vision. The number under each disc is the least colour difference between
two colours of the palette for that observer, in the measure that MCCP
maximises, so that the comparison favours MCCP by construction. At each N,
MCCP's colours are the most distinct for normal, deutan and protan vision.
For tritan vision, to which it gives a lower priority (Section 4), MCCP is
ahead at N of 7 to 9 and behind at N = 10, where its least difference of
11.0 is below the 13.2 of tab10 and the 20.1 of petroff10.
`tools/palette_rings.py` draws the figure.

![MCCP beside six common palettes, each at its designed number of colours, as ring discs in normal vision and in simulated deutan, protan and tritan vision, with the least colour difference under each](https://raw.githubusercontent.com/DavidLister/cmapkit/main/docs/img/rings_compare.png?v=79592cf7)

At N = 10 on white, compared with matplotlib's tab10:

- the closest pair in the default MCCP palette is 1.6 times as far apart in
  MCCP's own measure, and 1.5 times in OKLab (Ottosson 2020), a colour space
  that neither palette was designed in;
- for a simulated deuteranope, it is 4.7 times as far apart;
- its least contrast ratio with white is lower: 1.3 against 2.0.

tab10 was designed for other qualities, such as moderate colourfulness, so
the comparison favours MCCP.

The default palettes give up some separation for normal vision in exchange
for separation for colour-deficient readers. For N from 3 to 30, normal
vision keeps 81 to 99 % of the separation it has when MCCP designs for
normal vision alone (`observers=[]`). The least separation for deutans and
protans stays at 0.6 of the normal-vision separation, against 0.02 to 0.44
for those normal-vision-only palettes.

The palette generators glasbey and Qualpal design for normal vision alone by
default. MCCP's defaults are ahead of them in MCCP's own measure at 12 to 14
of 14 values of N. Part of that lead is built in, since the measure's
lightness weight was chosen by the same eye that judged the palettes. In
OKLab, MCCP's defaults are ahead of Qualpal but behind glasbey. In the
measures that glasbey and Qualpal optimise, those programs lead. For
simulated deuteranopes, MCCP's least separation is four to eight times
larger (median over N), although Qualpal's default is ahead at 2 of 14
values. Against glasbey's colour-blind-safe mode, MCCP's defaults are ahead
in nearly every measure at every N from 3 to 12.
[docs/results.md](https://github.com/DavidLister/cmapkit/blob/main/docs/results.md)
gives the comparisons in full.

### 7.2 Maps

The next figure shows each common map above its neo version, as four
colour bars (normal vision and simulated protan, deutan and tritan vision)
beside its path in the plane of L* and the heat index. The neo maps keep
the order of hues of their originals; the added length appears as changes
of chroma and small departures of hue along the way, and as a wider range
of lightness where the original stops short of black and white. Their
steps are also more even for the colour-deficient observers. The ratio of
the largest to the smallest steps (the 95th over the 5th percentile, for
the worst observer) is 1.8 to 1.9 for every neo map, against 2.4 to 4.1
for viridis, plasma, magma and inferno, 6.5 for jet and 11.8 for turbo.
cividis, which
was designed to look nearly the same to normal and deutan observers
(Nuñez et al. 2018), is the exception at 1.4.

![Each common map above its neo version, as four colour bars in normal and simulated colour-deficient vision, beside its path in the plane of L* and the heat index](https://raw.githubusercontent.com/DavidLister/cmapkit/main/docs/img/neo_maps.png?v=88f198d9)

The second figure, a variant of the test image of Kovesi (2015), tests how
plainly each map shows a small difference in the data. In each band the
data rise from left to right and carry a sine of constant amplitude, 0.01
of the range, whose period halves in ten strips from 1024 pixels at the
top to 2 at the bottom, each strip fading into the next. The speed of a
map is its colour difference per unit of data, and a map shows the sine by
a colour difference proportional to its speed at that place. A uniform map
therefore shows the sine equally plainly across the band, and a long map
shows it more plainly than a short one. The figure should be viewed at
full size.

![Small differences shown by each common map and its neo version: a ramp carrying a sine of constant amplitude, in strips of shorter period from the top of each band](https://raw.githubusercontent.com/DavidLister/cmapkit/main/docs/img/neo_maps_ripple.png?v=c2e828d1)

The next two figures show the diverging and the light-to-dark maps in the
same form as the figure of the sequential maps.

![Each diverging map above its neo version, as four colour bars in normal and simulated colour-deficient vision, beside its path in the plane of L* and the heat index](https://raw.githubusercontent.com/DavidLister/cmapkit/main/docs/img/neo_maps_diverging.png?v=c7971ab9)

![Each light-to-dark map above its neo version, as four colour bars in normal and simulated colour-deficient vision, beside its path in the plane of L* and the heat index](https://raw.githubusercontent.com/DavidLister/cmapkit/main/docs/img/neo_maps_light.png?v=9dea1a88)

The last two figures show the five hdr maps beside three established maps,
and the ripple through them. In normal vision, turbo shows the sine most
plainly at its blue end, where its speed is about 400, and least in its
green middle, where it is about 150. Grey and cividis are nearly uniform,
but at a speed of about 110 they show it faintly throughout.
`tools/hdrmaps_figures.py` and `tools/neo_maps.py` draw the figures of this
section.

![The five hdr maps and three references, as seen in normal vision and in simulated protan, deutan and tritan vision](https://raw.githubusercontent.com/DavidLister/cmapkit/main/docs/img/hdrmaps.png?v=a7fe1bf8)

![Small differences shown by each map: a ramp carrying a sine of constant amplitude, in strips of shorter period from the top of each band](https://raw.githubusercontent.com/DavidLister/cmapkit/main/docs/img/hdrmaps_ripple.png?v=769432e1)

## 8. Limitations

- The lightness limits of the palettes rest on one observer. They were
  measured on one display in a wide-gamut mode and checked on two sRGB
  monitors. Backgrounds other than white, black and #333333 use
  interpolated limits not checked by eye.
- No measure of colour difference has been validated for differences as
  large as those between palette colours.
- To keep colours distinct, MCCP admits colours of low luminance contrast
  with the background when they remain clearly visible, such as bright green
  on white. On white, the least contrast ratio is 1.25 to 1.37 at every N
  tested (tab10: 2.0 to 2.5). This is well below the 3 to 1 that the Web
  Content Accessibility Guidelines (W3C 2018) ask for graphical objects.
- The maps have been compared with common maps by one observer, the
  author, on images from the author's own work, and judged improvements;
  they have not been tested in a study of readers. Their measures rest on
  the simulated observers of Machado et al. (2009), whose tritan model is
  the weakest, and the effective length rests on a tolerance of 5 whose
  realism is not established.
- The light-to-dark maps assume that on a white background a darker and
  warmer colour is read as the higher value. A bias to read darker as more
  has been reported; no experiment has shown that warmth is read so
  (Section 12 of docs/order-maps.md).
- The neo diverging maps are locatable to tolerances of 19 to 25, where
  coolwarm, RdYlBu and PuOr are locatable to larger ones. The light ends of neo-PuRd and
  neo-RdPu are tinted mint and lime.
- The multi-diverging maps rest on a measure of the identification of
  segments devised for them, and on the author's judgement by eye; neither
  has been tested with readers. With four or more bounds the observer who
  fares worst cannot tell the segment over a quarter or more of the bar,
  and over two thirds with the pairs of the default MCCP maps at five or
  six bounds. The bounds are faint tints that look white and differ little
  from one another.
  The fast change of colour at a bound also shows noise near the bound
  more plainly, and may be read as an edge in the data (Kovesi 2015).
- The optima found for both palettes and maps are local. Palettes from
  different starting points come within about 1 % of one another; maps
  from different starting curves differed by up to a quarter in length.
- `recolor` handles lines and single-colour scatter plots. Error bars, bars,
  histograms, filled areas, box plots and colour-mapped scatter plots are
  refused.
- Palettes may differ slightly between platforms. They are reproducible for
  the same inputs, package version and platform.

## 9. Related work

Several programs maximise the least distance between colours for any N,
among them Qualpal (Larsson 2025), glasbey (McInnes) and maxdistcolor for
MATLAB. MCCP differs from them in three ways:

- its lightness-weighted CAM16-UCS measure;
- its lightness limits by hue for each background;
- its guarantees for simulated colour-deficient observers.

Uniform colour maps were made in CAM02-UCS for matplotlib (Smith and van
der Walt 2015), for colour-deficient readers (Nuñez et al. 2018) and in
CIELAB (Kovesi 2015). The maps of cmapkit differ in being made as long as
stated conditions of uniformity and readability allow, for each simulated
observer.
[docs/prior-work.md](https://github.com/DavidLister/cmapkit/blob/main/docs/prior-work.md)
reviews earlier work.

Maps with more than one break are in use. The oxy map of cmocean (Thyng
et al. 2016) marks a low and a high level of oxygen, and the
multi-sequential maps oleron and bukavu of Crameri (2018) mark one level.
Each marks its breaks by a jump of colour. The multi-diverging maps of
cmapkit are continuous, and have a jump as their limit.

## 10. Use of AI

The code, tests, benchmarks and documentation, including the review of the
literature, were written by an AI system (Claude, from Anthropic) under the
author's direction. The author set the aims, chose among the alternatives
proposed, supplied the papers, made every visual judgement (the calibration,
the comparisons by eye reported in docs/results.md, and the comparisons of
the maps), reviewed the results, and read the code before its release.
Citations were checked against the sources by the AI system where these
were available; those not confirmed are marked in docs/prior-work.md and in
the notes on the maps. The CAM16 implementation is tested against the
colour-science package.

## References

- Birch, J. (2012). Worldwide prevalence of red-green color deficiency.
  Journal of the Optical Society of America A 29(3), 313–320.
- Brettel, H., Viénot, F., and Mollon, J. D. (1997). Computerized
  simulation of color appearance for dichromats. Journal of the Optical
  Society of America A 14(10), 2647–2655.
- Crameri, F. (2018). Scientific colour maps. Zenodo,
  doi:10.5281/zenodo.1243862.
- Kovesi, P. (2015). Good colour maps: how to design them. arXiv:1509.03700.
- Larsson, J. (2025). Qualpal: qualitative color palettes for everyone.
  Journal of Open Source Software 10(114), 8936.
- Li, C., Li, Z., Wang, Z., Xu, Y., Luo, M. R., Cui, G., Melgosa, M., Brill,
  M. H., and Pointer, M. (2017). Comprehensive color solutions: CAM16, CAT16,
  and CAM16-UCS. Color Research and Application 42(6), 703–718.
- Luo, M. R., Cui, G., and Li, C. (2006). Uniform colour spaces based on
  CIECAM02 colour appearance model. Color Research and Application 31(4),
  320–330.
- Machado, G. M., Oliveira, M. M., and Fernandes, L. A. F. (2009). A
  physiologically-based model for simulation of color vision deficiency.
  IEEE Transactions on Visualization and Computer Graphics 15(6), 1291–1298.
- Nuñez, J. R., Anderton, C. R., and Renslow, R. S. (2018). Optimizing
  colormaps with consideration for color vision deficiency to enable
  accurate interpretation of scientific data. PLOS ONE 13(7), e0199239.
- Ottosson, B. (2020). A perceptual color space for image processing. Web
  article, https://bottosson.github.io/posts/oklab/.
- Ou, L.-C., Luo, M. R., Woodcock, A., and Wright, A. (2004). A study of
  colour emotion and colour preference. Part I: colour emotions for single
  colours. Color Research and Application 29, 232–240.
- Smith, N. J., and van der Walt, S. (2015). A better default colormap for
  matplotlib. Talk, SciPy 2015.
- Thyng, K. M., Greene, C. A., Hetland, R. D., Zimmerle, H. M., and
  DiMarco, S. F. (2016). True colors of oceanography: guidelines for
  effective and accurate colormap selection. Oceanography 29(3), 9–13.
- W3C (2018). Web Content Accessibility Guidelines (WCAG) 2.1.

## Licence

MIT. See [LICENSE](https://github.com/DavidLister/cmapkit/blob/main/LICENSE).
[NOTICE](https://github.com/DavidLister/cmapkit/blob/main/NOTICE) lists
third-party data included in the package.
