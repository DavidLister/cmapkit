# Long colour maps from which a value can be read

Status: exploratory. This note takes up a question left open by
[hdrmaps.md](hdrmaps.md): how long a colour map can be while a value can
still be read from its bar. Three of the maps described here, mono, loc20
and loc10, are shipped in cmapkit.hdrmaps in the family "hdr", under the
names hdr-u, hdr-u20 and hdr-u10 (hdr maps with unique colours). loc5,
refined from loc10 and differing little from it, is not shipped, and
neither are the maps of Section 8, each of which a neo map of similar
appearance matches within 2 or exceeds in effective length (Section 5.4 of
[neo-maps.md](neo-maps.md)).
path10 and path20 are shipped as hdr-10 and hdr-20. The measures of
cmapkit.hdrmaps.readable may still change. The author has compared the maps
with common maps on images from the author's own work and judged them
improvements; no study of readers supports them, and Section 9 lists what
is unresolved.

![The candidate maps, five references and the shipped maps, in normal vision and in simulated protan, deutan and tritan vision](img/absolute_maps.png)

## 1. The question and the answer in brief

The maps path10 and path20 of `cmapkit.hdrmaps` are long (302 and 594 in
the measure of Section 3, against 107 for grey) but have no readable order:
a value cannot be read from their colour bar. We ask how long a map can be
while a reader can still read a value from the bar, when one map must serve
observers of normal vision and protan, deutan and tritan observers alike.

The answer depends on one quantity that we could not find measured: the
colour difference δ within which a reader matches a colour in an image to a
colour on the bar. Section 3 defines a map as locatable up to δ0 if, for
every tolerance below δ0, the colours of the bar that match a given colour
form one interval about its true place. Under that definition, with
lightness that rises throughout, and with the steps of every observer held
within a factor of 1.86 of one another, the longest maps found were as
follows.

| Locatable up to δ0 | L normal | L protan | L deutan | L tritan |
|---|---|---|---|---|
| any tolerance (map `mono`) | 201 | 168 | 166 | 175 |
| 18.9 (`loc20`) | 253 | 227 | 224 | 201 |
| 7.2 (`loc10`) | 330 | 298 | 296 | 270 |
| 4.4 (`loc5`) | 360 | 319 | 316 | 296 |

The strictest condition therefore allows a map about 1.9 times as long as
grey in normal vision and 1.6 times for the colour-deficient observers.
Relaxing the tolerance to 4.4 raises these factors to 3.4 and 2.8. The gain in the
precision of a reading is smaller than the gain in length, about a factor
of two at best, and follows from the length by the construction of the
measure (Sections 6 and 7). Normal vision alone would allow a map 741 long
at δ0 near 17; the protan and deutan observers, whose colours lie nearly on
a surface, set the limit. The results are local optima under one colour
difference formula. The property of being locatable at any tolerance does
not survive a moderate change of the weight given to lightness, and rests
on an allowance for small falls of distance (Section 7).

A stronger requirement is that the colours show which of two values is the
greater without reference to the bar. Section 8 takes lightness and the
warmth of a colour as the cues to order, and asks that both change
monotonically and in agreement. When both were required for every
observer, the maps reached only 75 to 106 in length, the less the greater
the required change of warmth. Such maps are no longer than grey or cividis and about half the
length of `mono`.

A later note, [order-maps.md](order-maps.md), continues Section 8. The maps
built with the heat condition gain part of their length by turns of 90° at
alternate points, which raise local contrast and do not improve the reading
of a value at a tolerance of 5 or more. By the measure of Section 3,
`heatA-n` (built with the heat condition for normal vision alone) then
reads little better than cividis; the lengths of `mono` and of the `loc`
maps are little affected. A smooth map of the hues of `heatA-n` can be 145
long. Warmth alone, with the lightness left free, gives every observer a
monotone warmth at a length of 121. The limit of 75 to 106 is not set by
the protan and deutan observers in general, as Section 8.3 says. Asking for
order in normal vision alone, with uniform steps for the other observers,
allows 460 at a locating tolerance near 20.

## 2. Earlier work

Ware (1988) separated two uses of a colour sequence: reading the quantity
at a point against a key (metric information) and seeing the shape of the
surface (form information). In the first experiment ten observers matched a
disc at the centre of a surface to a key of sixteen steps. A sequence that
approximated the spectrum gave readings significantly more accurate than
grey, saturation or red to green sequences, with a mean error less than a
third of any other, and the errors of the grey sequences lay away from the
colour of the surround, as simultaneous contrast predicts. He recommended a
sequence "that increases monotonically in luminance, while cycling through
a range of hues", and described it as a spiral upward through colour space.
Ware gives the errors only in figures, in steps of the key. Reda,
Nalawade and Ansah-Koi (2018) repeated the comparison with ninety
participants who located a stated value on a map with a legend. Every
coloured map they tried gave smaller errors than grey, a rainbow the
smallest, and a cubehelix map an error between those of grey and the
rainbow.

The helix of rising lightness has been built several times. Green (2011)
made cubehelix as a helix about the diagonal of the RGB cube with rising
perceived intensity. Kovesi (2015) made maps of uniform contrast in CIELAB
and argued that lightness carries fine spatial detail; the paper does not
treat the length of a map or the accuracy of readings. Crameri, Shephard
and Heron (2020) require a scientific map to be perceptually uniform,
ordered, readable by colour-deficient observers and readable in grey, and
batlow is such a map. Nuñez, Anderton and Renslow (2018) made cividis, which
runs from blue to yellow with linearly rising lightness and looks nearly
the same to protan and deutan observers. Moreland (2009) lists among the
requirements of a map a maximal perceptual resolution and an order that is
the same for all people.

Bujack et al. (2018) gave definitions that can be computed. As restated by
Nardini et al. (2021), whose text we could read, their discriminative power
is the length of the map or the mean of its speeds, their legend-based
order is invertibility, measured by the least distance between two colours
of the map, and intrinsic order asks of every three values i < j < k that
the colour difference between the outer two exceed both of the others. We
did not see the 2018 paper itself, and Nardini et al. attribute intrinsic
order to a companion paper. The condition that Section 3 derives from the
task of reading is close to intrinsic order.

Two experiments bear on whether a long map helps. Liu and Heer (2018) asked
which of two colours lay nearer a reference, found viridis the most
accurate and jet the least, and state that they were not studying how well
an exact quantity is extracted. Reda and Szafir (2021) found that observers
picked the odd field out of four more accurately with maps that cross many
nameable colours, rainbows included.

A related property is known in geometry. A curve has increasing chords if,
of four points in order along it, the outer two are at least as far apart
as the inner two. Rote (1994) proved that a plane curve with increasing
chords is at most 2π/3 (about 2.09) times as long as the distance between
its ends, and that this is attained; in three dimensions Rote proved a factor
below 30 and gave an example with a factor of about 3.09, which Dumitrescu
and Lángi (2025) report as still the longest known.

## 3. Definitions

Let u(t) be the colour of the map at the value t in [0, 1], for one
observer, in the coordinates of [hdrmaps.md](hdrmaps.md), Section 5:
CAM16-UCS (the uniform colour space of the CAM16 colour appearance model)
under a mid-grey surround with a lightness weight of 0.77
(`paths.PATH_VIEW`), in which the first coordinate is J'/0.77. The
colour-deficient observers are simulated by the method of Machado et al.
(2009) at full severity. The length L of the map is the length of the curve
u, and its speed is the colour difference per unit of t. Let

$$d(s, t) = |u(s) - u(t)|. \tag{1}$$

A reader who sees the colour u(t) in an image looks for the place on the
bar with the same colour. The two colours are seen apart and on different
surrounds, so the match is uncertain. We model the uncertainty by a single
number, the tolerance δ: the reader may settle on any place s of the set

$$A(t, \delta) = \{\, s : d(s, t) \le \delta \,\}. \tag{2}$$

The reading error at the tolerance δ is

$$E(t, \delta) = \max_{s \in A(t, \delta)} |s - t|, \tag{3}$$

a fraction of the range. We report its mean over t, written Ē(δ). For a
straight map of uniform speed E = δ/L, so that Ē falls as the map
lengthens. A map that returns near an earlier colour has places far from t
in A(t, δ), and E is then large however long the map is.

A map is locatable up to δ0 if A(t, δ) is a single interval for every t and
every δ < δ0. Equivalently, as s moves away from t in either direction,
d(s, t) does not fall until it has passed δ0, and does not return below δ0
afterwards. The largest such δ0 is the locating tolerance of the map. Below
it a colour has one place on the bar and a small error of matching gives a
small error of reading. At it some colour acquires a second place, apart
from the first.

A map whose locating tolerance is unlimited is called distance-monotone
here: d(s, t) never falls as s moves away from t. This is the property of
increasing chords of Section 2, applied to u for each observer: for four
places a ≤ b ≤ c ≤ e, d(a, e) ≥ d(a, c) ≥ d(b, c). It is the
strongest form of the condition that colours far apart in the data be far
apart in colour, and it is stronger than the separation of
[hdrmaps.md](hdrmaps.md), Section 6, which asks only that d exceed a
constant beyond a tenth of the range.

The locating conditions say where a colour lies on the bar but not which
end of the bar is the greater. For that we use the conventional rule that
lightness rises with the data, for every observer. Two measures describe
it. The fall of J' is the total of its decreases along the map, and is zero
for a map of monotone lightness. The lightness share is the rise of the
first coordinate divided by the length traversed, taken over the whole map
and as its least value over windows of 1/64 of the range. Grey has a share
of 1. A share near zero over a window means that the map there changes hue
or chroma at nearly constant lightness.

The four measures (the reading error, the locating tolerance, the fall of
J' and the lightness share) are computed by `cmapkit.hdrmaps.readable.readability`
from 600 samples of the map. In finding the locating tolerance, a fall of
d of less than 0.5 below its greatest earlier value is ignored, so that the
rounding of a table is not counted. The result depends on this allowance
(Section 7).

The definition counts a second place however near the first. A second
place close to the first misleads the reader little, so we also give the
locating tolerance apart, which counts only second places that begin more
than 5 % of the range beyond the end of the first interval. The reading
error (3) makes the same distinction by degree, and is the measure to
prefer where the two disagree.

## 4. Bounds

Three limits on the length follow from the definitions.

Lightness. The first coordinate runs from 23 at black to 130 at white, a
range of 107 (J' from 18 to 100), for every observer, since the simulation
leaves the greys unchanged. A map whose lightness share is at least r
throughout has

$$L \le 107 / r. \tag{4}$$

Monotone lightness alone (r near zero) does not limit the length.

Increasing chords. For protan and deutan observers the gamut is nearly a
surface: the standard deviation of its colours about their best plane is
2.4 and 2.5, against 15 for normal vision and 4.8 for tritan. If it were
exactly a plane, the theorem of Rote (1994) would limit a distance-monotone
map to 2π/3 times the distance between its ends, and that distance is at
most the diameter of the gamut, 113 for protan and 115 for deutan. The
limit is then about 240. It is not rigorous here, because the surface is
curved and has some thickness. In three dimensions the proven factor is
below 30 and the longest known example has 3.09, which for ends 107 apart
would be 330.

Thickness. The thickness of a curve (Gonzalez and Maddocks 1999, as used in
[hdrmaps.md](hdrmaps.md), equation (4)) is the diameter of the widest tube
about it that does not meet itself. For a smooth curve of thickness δ0 the
tube has volume π δ0² L / 4 and lies within δ0/2 of the gamut, so that

$$L \le \frac{V(\delta_0 / 2)}{\pi \delta_0^2 / 4}, \tag{5}$$

where V(r) is the volume of the set of points within r of the observer's
gamut. The values, found on a grid, are

| δ0 | normal | protan | deutan | tritan |
|---|---|---|---|---|
| 5 | 14 900 | 1 800 | 1 830 | 6 550 |
| 10 | 4 640 | 990 | 1 000 | 2 350 |
| 20 | 1 710 | 590 | 590 | 1 020 |
| 40 | 790 | 390 | 390 | 560 |

Each doubling of δ0 divides the bound by 3.2, 2.7 and 2.2 for normal vision
and by 1.8, 1.7 and 1.5 for protan vision. A solid would give 4 and a
surface 2 while δ0 is small against the size of the gamut, which it is not
at 20 and 40. The table, the spreads about the best plane and the diameters
are printed by `tools/absolute_maps.py bounds`.

Equation (5) is an indication only. A locatable curve need not have a
thickness of δ0: we have not proved that it does for a smooth curve, and
the maps of Section 6 are polylines with corners of up to 90°, which have
none. It also ignores the conditions on lightness and on speed. For the
protan observer the maps of Section 6 are between 0.18 and 0.43 of the
value of (5) at their tolerance.

## 5. Construction

The function `readable.lengthen` adapts the curve optimiser of
[hdrmaps.md](hdrmaps.md), Section 5. The map is the polyline through M
points, with coordinates u_i in normal vision and u_i^o for the observer o.
The step ℓ, and so the length (M − 1)ℓ, is maximised under the conditions

$$|u_{i+1} - u_i| = \ell, \tag{6}$$

$$|u_i^o - u_j^o| \ge \min(|u_i^o - u_{j-1}^o|,\ \delta_0), \qquad |u_i^o - u_j^o| \ge \min(|u_{i+1}^o - u_j^o|,\ \delta_0) \quad (j \ge i + 2), \tag{7}$$

$$(u_{i+1}^o - u_i^o) \cdot (u_{i+2}^o - u_{i+1}^o) \ge 0, \tag{8}$$

$$J_{i+1}^o - J_i^o \ge r\,\ell, \tag{9}$$

for every observer, together with the limits on the other observers' steps
of [hdrmaps.md](hdrmaps.md), equation (5), with b = 0.3 and q = 0.7, and
the sRGB cube. Equation (7) is the locating condition at the points.
Equation (8) limits the turn at each point to 90° for every observer.
Without it the points satisfy (7) while the polyline does not. At a sharper
corner the distance from a place just before the corner falls just after
it, and maps built without (8) had locating tolerances near 3.5 in place of
an unlimited one. Equation (9) makes the lightness rise, with r = 0.05. The
lightness floor and ceiling of path10 and path20 are not applied, so the
maps run from near black to near white. The method is sequential linear
programming in a trust region, with each condition elastic (its violation
allowed at a penalty).

The start is a helix of rising lightness about the grey axis
(`readable.helix`), with its chroma a fraction of the greatest the gamut
holds at each lightness and hue, resampled to M points at equal steps. The
maps reported here are `mono` (δ0 unlimited, M = 40, from a helix of three
turns at 0.6 of the chroma), `loc20` (δ0 = 20, M = 60, two turns at 0.9),
`loc10` (δ0 = 10, M = 60, three turns at 0.6) and `loc5` (δ0 = 5, M = 100,
started from `loc10`). They are built by `tools/absolute_maps.py build` in
about a minute together, stored in `docs/data/absolute_maps.json`, and
copied into the package by `tools/absolute_maps.py ship`.

## 6. Results

### 6.1 The maps

For each map the table gives the length in normal vision and the least
length over the four observers; the locating tolerance δ0 in normal vision,
its least value over the observers, and the least locating tolerance apart;
the mean reading error Ē, in per cent of the range, of the observer for
whom it is greatest, at tolerances of 5, 10 and 20; the worst ratio of the
95th to the 5th percentile of speed, p95/p5, as in [hdrmaps.md](hdrmaps.md),
Section 6; the greatest fall of J'; and the least lightness share over
windows. It is printed by `tools/absolute_maps.py table`.

| Map | L normal | L least | δ0 normal | δ0 least | δ0 apart | Ē(5) | Ē(10) | Ē(20) | p95/p5 | J' fall | least share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| grey | 107 | 107 | none | none | none | 4.8 | 9.6 | 18.9 | 1.63 | 0.0 | 1.00 |
| cividis | 106 | 98 | none | none | none | 5.2 | 10.6 | 21.2 | 1.38 | 0.0 | 0.72 |
| viridis | 132 | 108 | none | none | none | 4.9 | 9.9 | 19.9 | 2.71 | 0.0 | 0.34 |
| batlow | 138 | 118 | none | 59.0 | 59.0 | 4.7 | 9.9 | 21.1 | 2.51 | 0.0 | 0.21 |
| CET-L20 | 164 | 134 | 41.4 | 33.7 | 33.7 | 4.7 | 9.8 | 20.2 | 4.53 | 0.0 | 0.18 |
| cubehelix | 203 | 157 | 26.6 | 24.5 | 24.5 | 4.2 | 8.2 | 16.1 | 5.14 | 0.0 | 0.25 |
| turbo | 251 | 202 | 32.4 | 4.9 | 4.9 | 4.9 | 9.6 | 17.8 | 11.83 | 64.5 | −1.00 |
| path10 | 302 | 273 | 9.7 | 2.3 | 3.1 | 7.0 | 20.2 | 43.2 | 1.25 | 76.6 | −1.00 |
| path20 | 594 | 498 | 2.1 | 0.6 | 1.4 | 5.8 | 24.1 | 41.8 | 1.52 | 117.0 | −1.00 |
| mono | 201 | 166 | none | none | none | 3.5 | 7.6 | 16.6 | 1.88 | 0.0 | 0.20 |
| loc20 | 253 | 201 | 19.6 | 18.9 | 19.1 | 3.1 | 6.7 | 14.6 | 1.87 | 0.0 | 0.04 |
| loc10 | 330 | 270 | 9.9 | 7.2 | 9.7 | 2.3 | 5.1 | 15.7 | 1.89 | 0.0 | 0.03 |
| loc5 | 360 | 296 | 5.2 | 4.4 | 7.1 | 2.1 | 5.5 | 14.7 | 1.86 | 0.0 | 0.04 |

Of the published maps of monotone lightness, grey, cividis and viridis are
distance-monotone, batlow is so in normal vision, and CET-L20 and cubehelix
are locatable up to 34 and 24. Their extra length over grey brings almost
no gain in the reading error of the worst observer: viridis and batlow are
132 and 138 long in normal vision but 108 and 118 for the observer who sees
them shortest, and their speed is uneven. cubehelix is as long as `mono` in
normal vision, with a speed ratio of 5.1. turbo has a locating tolerance of
32 in normal vision and 4.9 for the deutan observer, to whom its middle
third changes little (Section 6.2).

The path maps are not locatable beyond a tolerance of 2.3 (path10) and
0.6 (path20), or 3.1 and 1.4 when second places close to the first are
left out. Their reading errors are the least of all the maps at small
tolerances: at a tolerance of 3 the worst observer's mean error is 0.9 per
cent for path20 and 1.2 for path10, against 1.1 for `loc5` and 2.9 for
grey. At 4, path10 has risen to 5.1; at 5 they are 7.0 and 5.8, above grey;
and at 10 they are 20 and 24. These figures put a number on the limitation
stated in [hdrmaps.md](hdrmaps.md), Section 7.

Between the points of the polyline, the candidate maps fall short of the
tolerances they were built for: `loc10` measures 7.2 for the protan
observer, and `loc5` 4.4, although every corner turns by 90° or less. The
second places concerned lie close to the first, since the tolerances apart
are 9.7 and 7.1. Their speed ratio is at the limit that the band b = 0.3
allows at the points, 1.86. The least lightness shares of 0.03 and 0.04 lie below
r = 0.05 because (9) is written in the step of normal vision, and the
other observers' steps are longer in places. `mono` reduces the reading
error of the worst observer from the 4.8 per cent of grey to 3.5 at a
tolerance of 5, and `loc5` to 2.1. In normal vision alone the figures are
2.6 for `mono` and 1.5 for `loc5`. At a tolerance of 20 the gain is
smaller: 18.9 for grey against 14.6 to 16.6.

### 6.2 Value lookup

The figure below shows the sets A(t, δ) directly. In each panel the value
shown, t, runs across and the places s of the bar run up, and the shaded
regions are the pairs whose colours differ by at most 20, 10 and 5. A map
from which values can be read has a narrow band about the diagonal. The
reading error is the greater of the heights of the band above and below
the diagonal. Shading away from the diagonal marks second places.

![For each map and observer, the places on the bar whose colour is within 20, 10 and 5 of the colour shown](img/absolute_maps_lookup.png)

The bands of grey, cividis and viridis are wide and single. Those of the
candidate maps are narrower and stay single at the tolerance each was built
for; `loc10` and `loc5` show spurs at a tolerance of 20, where neighbouring
turns of the curve are taken for one another. cubehelix and turbo have wide
patches for the protan and deutan observers where the map moves along the
direction those observers do not see. path10 and path20 have narrow bands
with second places scattered over the range.

### 6.3 Length against tolerance

![Left: length against locating tolerance, each the least over the four observers. Right: mean reading error of the worst observer against the tolerance of the match](img/absolute_maps_tradeoff.png)

The left panel shows the trade-off between length and locating tolerance.
The four candidate maps run from a least length of 166 at an unlimited
tolerance to 296 at 4.4, and the published maps lie below the line through
them. path10 lies near that line and path20 beyond its end, with a least
length of 498 at a tolerance of 0.6. The right panel shows that the
tolerance at which a map is used matters more than its length. Below a
tolerance of about 3 the path maps read best. Between 5 and 20 the
candidate maps read best, by a factor of up to two over grey. The
advantage narrows as the tolerance grows: at 40 the maps of monotone
lightness lie between 30 and 43 per cent. The path maps read worst at
every tolerance above 5.

### 6.4 The cost of the conditions

The colour-deficient observers. With the conditions applied in normal
vision alone, the longest distance-monotone map found was 243 long (against
201), and the longest locatable up to 20 was 741 (against 253; M = 120,
locating tolerance 17.1 as measured). Neither can be read by the protan
observer, for whom their locating tolerances are 1.0 and 0.1 and the
lightness of the second falls by 33. The factor of nearly three at δ0 = 20
is the difference between filling a volume and filling a surface
(Section 4).

The lightness share. With δ0 unlimited, raising the least share r of
equation (9) from 0.05 to 0.5 shortens the map from 201 to 184, and to 0.7,
to 141. The distance-monotone condition already keeps the share above 0.20,
so that (9) costs little. At δ0 = 10 the least share lies at its limit, and
raising r to 0.15 and 0.3 gave lengths of 265 and 237 in place of 327 to
337. A map locatable only up to a small tolerance gains its length from
stretches of nearly constant lightness.

Uniformity. Narrowing the band from b = 0.3 to 0.2 at an unlimited
tolerance shortened the map from 201 to 189.

A margin. Equation (7) holds with equality at many pairs of points. Asking
instead that the distance grow by at least 0.05, 0.1 or 0.2 of a step at
each step outward gave lengths of 194, 187 and 174. These trials are
repeated by `tools/absolute_maps.py variants`.

Starts. The trials of this paragraph, and those at r of 0.15 and 0.3
above, used an earlier form of the turning condition (8) that compared the
chord over two steps with their mean. Twenty-four helices of one to three turns, of both senses and three
starting hues, were optimised at an unlimited tolerance. Twenty-three ended
between 188 and 200 and one at 170, so the figure of 200 does not rest on
one start. At δ0 = 10 the results of forty-two starts of one to six turns
ranged from 207 to 337, and three starts of five and six turns did not
converge. None of eight starts at δ0 = 5, of six and nine turns, converged;
`loc5` was therefore started from `loc10`.

## 7. Limitations

- The model of reading is conjecture. Equation (2) treats the uncertainty of a
  match as a ball of one radius in CAM16-UCS. Ware (1988) found the errors
  of grey maps to be systematic, caused by simultaneous contrast, and much
  larger than those of a sequence of hues; a ball in which lightness counts
  as much as hue is then wrong in the direction that favours lightness. No
  value of δ has been measured. The published experiments report errors in
  steps of a key or per cent of the range, for whole maps.
- The reading error rewards length by its construction. With one tolerance
  in the measure in which length is taken, Ē is about δ/L wherever the map
  has no second place, so the gains of Section 6.1 restate the lengths.
  They are evidence of better reading only so far as equation (2) holds.
- The results depend on the weight of lightness. The least locating
  tolerance over the observers, measured with the weight of 0.77 used
  throughout, with the standard weight of CAM16-UCS, 1.0, and with a weight
  of 1.54, which counts lightness half as much as the weight of 0.77, is

  | Weight | grey | cividis | cubehelix | mono | loc20 | loc10 | loc5 |
  |---|---|---|---|---|---|---|---|
  | 0.77 | none | none | 24.5 | none | 18.9 | 7.2 | 4.4 |
  | 1.0 | none | none | 8.8 | 6.6 | 8.3 | 4.3 | 2.9 |
  | 1.54 | none | 7.5 | 3.3 | 2.2 | 2.4 | 2.3 | 1.7 |

  A map built to the edge of condition (7) under one measure is not
  locatable under a neighbouring one. With the margin of 0.2 of Section 6.4
  the tolerance of the distance-monotone map under the standard weight is
  28, and with r = 0.7 it is unlimited.
- CAM16-UCS is fitted to small and moderate colour differences. Condition
  (7) at an unlimited tolerance compares distances of up to 100, where the
  formula is not known to be valid.
- The locating tolerance depends on the allowance for falls. Its least
  value over the observers is

  | Allowance | cubehelix | mono | loc20 | loc10 | loc5 | path10 |
  |---|---|---|---|---|---|---|
  | 0 | 9.5 | 2.5 | 3.3 | 3.7 | 2.8 | 0.6 |
  | 0.1 | 11.7 | 5.8 | 12.4 | 4.4 | 3.0 | 0.9 |
  | 0.25 | 15.2 | none | 17.8 | 5.1 | 3.6 | 1.6 |
  | 0.5 | 24.5 | none | 18.9 | 7.2 | 4.4 | 2.3 |
  | 1.0 | 28.0 | none | 19.9 | 8.6 | 5.2 | 3.1 |

  `mono` is therefore distance-monotone to within falls of a quarter of a
  unit, and no closer. A fall of that size is below what an observer can
  see, but the dependence shows that the locating tolerance is a fragile
  summary, and the reading error is to be preferred.
- Rounding has a like effect. Sampled to 256 entries of 8 bits, as a
  display would show it, `mono` has a locating tolerance of 36 and
  cubehelix 11.7, with the allowance of 0.5; those of `loc20`, `loc10` and
  `loc5` are 18.7, 6.9 and 4.2.
- The maps are local optima of a problem with many of them, found from
  helical starts only, and the conditions hold at the points of a polyline.
  The values for δ0 of 10 and 5 are the best of a small number of runs and
  could be improved. The longest lengths in normal vision alone (Section
  6.4) were found with steps of 6 to 12, coarse against the tolerance.
- The candidate maps are held to a ratio of steps of 1.86 at their points
  and measure up to 1.89 by p95/p5 and 2.2 by the ratio of the greatest to
  the least speed, against 1.25 and 1.41 for path10. They are less
  uniform than the path maps and than cividis.
- Monotone lightness is taken as the sign of order without test. Where the
  lightness share is 0.05, the lightness rises by 0.05 of each step and hue
  carries the rest; whether a reader perceives the order there is not
  known.
- The maps run from near black to near white. On a white page or a dark
  screen their ends merge with the surround, and the lightness limits that
  MCCP (maximum contrast colour picking, the palette method of cmapkit)
  calibrated for visibility are not applied.
- The simulation of colour vision is a model at full severity. The maps
  have not been seen by colour-deficient observers, nor judged by any
  observer on a calibrated display.
- The bounds of Section 4 are loose or not rigorous. No upper bound is
  given that the constructions approach.
- The tests exercise the measures on curves with known answers and on one
  short run of the optimiser. The capped branch of (7), the band and the
  least step are tested only through the builds.

## 8. Colours that show order

### 8.1 Two cues

The maps of Sections 5 and 6 can be read with the bar. A reader without the
bar, or one comparing two regions of an image, needs the colours themselves
to show which value is the greater. Two properties of colour are reported
to be read as magnitude. The first is lightness. Schloss et al. (2019) found
that observers infer darker colours to stand for larger quantities when
other cues are absent, the dark-is-more bias, and that on dark backgrounds a
bias toward the more opaque-looking colour can cancel or reverse it. The
direction in which lightness is read is therefore not fixed. The second is
warmth, the impression that a colour is warm or cool, as in a scale from
blue to red. Ou et al. (2004a) fitted ratings of warm against cool for
single colours with the heat index

$$H = -0.5 + 0.02\,(C^*)^{1.07} \cos(h - 50^\circ) \tag{10}$$

where $C^*$ and $h$ are the CIELAB chroma and hue angle (D65 white, as for
sRGB; the equation is restated in Ou et al. 2004b). $H$ is greatest for
colourful colours of hue near 50° (orange-red) and least for colourful
blues and cyans. Every neutral colour, black and white among them, has
$H = -0.5$. A map that begins and ends on neutral colours has therefore no
net change of warmth, whatever lies between.

A map is said here to show order if, for each observer, its lightness L*
and its heat index both change monotonically from one end to the other, and
in agreement. Two designs meet this. In design A lightness and warmth rise
together, from dark and cool to light and warm, as in cividis. In design B
warmth rises as lightness falls, from light and cool to dark and warm, which
agrees with the dark-is-more bias. Neither design has been tested for the
order that readers infer, and the use of the heat index (10) for colour-deficient
observers, through the colours of the simulation, assumes that the warmth
of a colour depends on its appearance alone.

### 8.2 Measures

For each observer, `readable.order_cues` gives the change of L* and of H
from the first to the last colour of a map, and the share of the variation
of each that runs against that change (0 for a monotone cue, 0.5 for one
that goes back as far as it goes forward). The table gives, with the length
and locating tolerance of Section 3, the greatest share back over the
observers and the change of H for normal vision and its least value over
the observers. The maps heatA and heatB are built in Section 8.3 to designs
A and B for every observer, and heatA-n and heatB-n for normal vision
alone; heatB and heatB-n are given as used, from light to dark.

| Map | L normal | L least | δ0 least | L* back | H back | ΔH normal | ΔH least |
|---|---|---|---|---|---|---|---|
| heatA | 94 | 89 | none | 0.00 | 0.01 | +1.08 | +0.79 |
| heatA-n | 147 | 114 | none | 0.00 | 0.28 | +1.96 | +0.79 |
| heatB | 83 | 80 | none | 0.00 | 0.02 | +1.13 | +0.78 |
| heatB-n | 158 | 131 | none | 0.00 | 0.49 | +0.62 | +0.03 |
| mono | 201 | 166 | none | 0.00 | 0.50 | 0.00 | 0.00 |
| grey | 107 | 107 | none | 0.00 | (neutral) | 0.00 | 0.00 |
| cividis | 106 | 98 | none | 0.00 | 0.20 | +1.97 | +0.76 |
| plasma | 138 | 117 | none | 0.00 | 0.39 | +1.96 | +0.76 |
| viridis | 132 | 108 | none | 0.00 | 0.47 | +1.57 | +0.14 |
| OrRd | 97 | 84 | none | 0.00 | 0.34 | +1.47 | +0.36 |
| path10 | 302 | 273 | 2.3 | 0.49 | 0.40 | −1.81 | −1.23 |

No reference map has both cues monotone for every observer. cividis comes
nearest: its heat index goes back by 0.20 of its variation, for the tritan
observer only. That of plasma goes back for the protan, deutan and tritan
observers near its yellow end, that of viridis in its green middle, and that
of OrRd at its light end. `mono` and the longer maps of Section 6 have no
net change of warmth, since they run from near black to near white.

![The maps of this section and references, each as four colour bars beside its path in the plane of L* (across) and the heat index (up), in its own colours for normal vision and in grey for the simulated observers](img/absolute_maps_order.png)

### 8.3 Construction and the cost of order

The condition

$$s\,(H^o_{i+1} - H^o_i) \ge w \tag{11}$$

is added to those of `readable.lengthen`, for each observer o of a chosen
set. Here $H^o_i$ is the heat index of point i as seen by observer o, s is
+1 for design A and −1 for design B, and w is the least rise of H per step.
The map is built with rising lightness, as before, and a map of design B is
used reversed. Condition (11) is linearised with the gradient of H taken by
central differences, and enters the linear programme scaled by 50 so that
its shortfalls weigh like those of the other conditions. The other settings
are those of `mono`: unlimited tolerance, lightness share 0.05, band 0.3,
least step 0.7, 40 points.

For each design and each value of w, four starts were lengthened: three
helices of half a turn or more through the hues of the design, and a
published map (cividis or plasma for A, YlOrRd reversed for B). The best
result whose conditions were met is plotted below against the least change
of H over the observers. With every observer held to (11), the least length
over the observers fell from 106 at a change of H of 0.29 to 75 at 1.24 in
design A, and from 97 to 71 in design B. Neither design met the conditions
at w = 0.04 (a change of 1.56). At the change of H of cividis, 0.76, the
construction gave 89 (heatA) and 80 (heatB), against 98 for cividis, which
does not meet (11) for the tritan observer.

![Least length over the observers against the least change of the heat index, for the maps built under condition (11) and for references](img/absolute_maps_order_sweep.png)

Trials from the same starts at w of 0.005 and 0.01, not repeated by the
tool, show which observers set this limit. With (11) for normal vision
alone, the longest maps were 160 to 170 long in normal vision. With the
protan and deutan observers added they were 105 to 115, and adding the
tritan observer changed little further. From these starts the protan and
deutan observers set the limit: for them the heat index (10) varies only
along the axis from blue to yellow, which must then carry the order of
warmth while lightness carries its own. The attribution does not hold in
general. Trials in [order-maps.md](order-maps.md), Section 5, started from
`heatA-n` with a smaller w for the protan and deutan observers, gave a map
157 long whose warmth is monotone for normal, protan and deutan vision, and
none that met the condition with the tritan observer added. Which observer
limits the map depends on the start.

The maps heatA-n and heatB-n hold (11) for normal vision alone. They are 147
and 158 long in normal vision, but their warmth runs back for the simulated
observers by 0.28 and 0.49 of its variation.

The maps built for every observer are of low chroma. heatA runs from navy
through grey to tan, heatB from light blue through olive to dark brown. A
larger w makes them more colourful and shorter.

### 8.4 Order and the number of levels

The maps that show order for every observer are 75 to 106 long. At a
tolerance of 10, such a map holds about eight to ten levels that a reader
could tell apart, close to the nine classes at which the sequential schemes
of ColorBrewer stop (Harrower and Brewer 2003). A map can be longer than
this only by giving up one of the cues for some observer: the warmth for
the colour-deficient observers (heatA-n, heatB-n, about 1.5 times as long),
the warmth altogether (`mono`, about 1.6 to 1.9 times), or the order of
lightness (path10, about 3 times).

## 9. Open questions

1. What is the tolerance of a match between an image and a colour bar, in
   CAM16-UCS, and is it larger along lightness than along hue? The whole
   trade-off of Section 6.3 turns on this number. An experiment of the kind
   of Ware (1988) or Reda et al. (2018), with these maps and with grey,
   would give it.
2. Should the locating condition be asked under a family of measures (a
   range of lightness weights), so that the result does not sit on the edge
   of one of them? The cost in length is not known.
3. Is a least lightness share of 0.05 enough for order, or is something
   near the 0.20 of `mono` needed? The answer decides between `mono` and
   the longer maps.
4. Is there a use for a map between `mono` and path10: one that can be read
   to a few per cent and also shows more structure than viridis? The ripple
   figure of [hdrmaps.md](hdrmaps.md) drawn for these maps would show the
   second property.
5. Can the limit of about 240 for a surface be made rigorous for the protan
   and deutan gamuts, and is 166 to 175 near the true maximum under the
   speed and lightness conditions?
6. Would a start other than a helix, such as a zigzag in the plane of
   lightness and blue to yellow that protan and deutan observers share, do
   better for those observers?
7. Does a finer polyline remove the shortfall of `loc10` and `loc5` from
   their tolerances between the points?
8. Do readers infer order from warmth as from lightness, and which of the
   designs A and B do they read in the intended direction on light and on
   dark backgrounds? An experiment of the kind of Schloss et al. (2019)
   with heatA, heatB and cividis would answer this.
9. Does equation (10), fitted to ratings of single patches by observers of
   normal vision, describe what colour-deficient observers see as warm?
   In the trials of Section 8.3 the limit was set by simulated observers.

Questions 3, 4, 8 and 9 are taken further, and not settled, in
[order-maps.md](order-maps.md): Sections 5, 7.1, 2 and 2 of that note.

## 10. Use

```python
import numpy as np
from cmapkit.hdrmaps import readable

r = readable.readability(lut)             # lut: sRGB (n, 3) at equal steps
r["deutan"]["locating_tolerance"]         # inf for a distance-monotone map
r["deutan"]["error"][10.0]                # (worst, mean) reading error
r["deutan"]["lightness"]                  # low, high, rise, fall, share, least_share

x0 = readable.helix(turns=2, chroma=0.6, hue=30)
x, info = readable.lengthen(x0, tolerance=20.0, band=0.3, least_step=0.7, rise=0.05)

readable.order_cues(lut)["protan"]        # dL, L_back, dH, H_back
x, info = readable.lengthen(x0, rise=0.05, warmth=0.02)   # condition (11), design A
```

`tools/absolute_maps.py` builds the candidate maps, prints the tables of
Sections 6.1 and 8.2, repeats the trials of Section 8.3 (`sweep`) and draws
the figures. `tools/absolute_maps.py ship` copies the shipped maps (mono,
loc20 and loc10 as hdr-u, hdr-u20 and hdr-u10, and the neo maps of
[neo-maps.md](neo-maps.md)) into cmapkit/hdrmaps/data/readable.json, from
which `cmapkit.hdrmaps.path_map` and `colormap` give them by name. The rows and points for batlow and
CET-L20 need their published tables (`--tables`), which are not distributed
with cmapkit. `build` makes the maps named, or all of them, in parallel;
the recipes after `heatB-n` belong to [order-maps.md](order-maps.md) and
[neo-maps.md](neo-maps.md). The
module `readable` is exploratory and its interface may change.

## References

- Bujack, R., Turton, T. L., Samsel, F., Ware, C., Rogers, D. H., and
  Ahrens, J. (2018). The good, the bad, and the ugly: a theoretical
  framework for the assessment of continuous colormaps. IEEE Transactions on
  Visualization and Computer Graphics 24(1), 923–933. (Not seen; cited
  through Nardini et al. 2021.)
- Crameri, F., Shephard, G. E., and Heron, P. J. (2020). The misuse of
  colour in science communication. Nature Communications 11, 5444.
- Dumitrescu, A., and Lángi, Z. (2025). Preprint, arXiv:2509.01580 (title
  not recorded).
- Gonzalez, O., and Maddocks, J. H. (1999). Global curvature, thickness, and
  the ideal shapes of knots. Proceedings of the National Academy of Sciences
  96(9), 4769–4773.
- Green, D. A. (2011). A colour scheme for the display of astronomical
  intensity images. Bulletin of the Astronomical Society of India 39,
  289–295.
- Harrower, M., and Brewer, C. A. (2003). ColorBrewer.org: an online tool
  for selecting colour schemes for maps. The Cartographic Journal 40(1),
  27–37.
- Kovesi, P. (2015). Good colour maps: how to design them. arXiv:1509.03700.
- Liu, Y., and Heer, J. (2018). Somewhere over the rainbow: an empirical
  assessment of quantitative colormaps. Proceedings of CHI 2018, 1–12.
- Machado, G. M., Oliveira, M. M., and Fernandes, L. A. F. (2009). A
  physiologically-based model for simulation of color vision deficiency.
  IEEE Transactions on Visualization and Computer Graphics 15(6), 1291–1298.
- Moreland, K. (2009). Diverging color maps for scientific visualization.
  Advances in Visual Computing (ISVC 2009), Lecture Notes in Computer
  Science 5876, 92–103.
- Nardini, P., Chen, M., Bujack, R., Böttinger, M., and Scheuermann, G.
  (2021). Computer Graphics Forum 40(3), 361–373 (title not recorded).
- Nuñez, J. R., Anderton, C. R., and Renslow, R. S. (2018). Optimizing
  colormaps with consideration for color vision deficiency to enable
  accurate interpretation of scientific data. PLOS ONE 13(7), e0199239.
- Ou, L.-C., Luo, M. R., Woodcock, A., and Wright, A. (2004a). A study of
  colour emotion and colour preference. Part I: colour emotions for single
  colours. Color Research and Application 29, 232–240.
- Ou, L.-C., Luo, M. R., Woodcock, A., and Wright, A. (2004b). A study of
  colour emotion and colour preference. Part III: colour preference
  modeling. Color Research and Application 29(5), 381–389.
- Reda, K., Nalawade, P., and Ansah-Koi, K. (2018). Graphical perception of
  continuous quantitative maps: the effects of spatial frequency and
  colormap design. Proceedings of CHI 2018.
- Reda, K., and Szafir, D. A. (2021). Rainbows revisited: modeling effective
  colormap design for graphical inference. IEEE Transactions on
  Visualization and Computer Graphics 27(2), 1032–1042.
- Rote, G. (1994). Curves with increasing chords. Mathematical Proceedings
  of the Cambridge Philosophical Society 115(1), 1–12.
- Schloss, K. B., Gramazio, C. C., Silverman, A. T., Parker, M. L., and
  Wang, A. S. (2019). Mapping color to meaning in colormap data
  visualizations. IEEE Transactions on Visualization and Computer Graphics
  25(1), 810–819. (Abstract seen; volume and pages not checked.)
- Ware, C. (1988). Color sequences for univariate maps: theory, experiments
  and principles. IEEE Computer Graphics and Applications 8(5), 41–49.
