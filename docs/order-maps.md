# Order in long colour maps: warmth alone, the neighbours of heatA-n, and other cues

Status: exploratory. This note continues Section 8 of
[absolute-maps.md](absolute-maps.md), which is cited below as the earlier
note and whose definitions it uses. None of the maps of this note
is shipped in cmapkit.hdrmaps. `mono-u` is nearly `mono`, and `loc20-u` and
`wave-u` are garish. Each of the others is matched within 2, or exceeded, in
effective length by a neo map of similar appearance, built without the warmth
condition: neo-cividis, neo-plasma, neo-bwr, neo-coolwarm, neo-RdYlBu,
neo-RdPu and neo-OrRd (Section 5.4 of [neo-maps.md](neo-maps.md)). Of the
maps of the earlier note used here for comparison, `mono`, `loc20` and
`loc10` are shipped as hdr-u, hdr-u20 and hdr-u10, and path10 as hdr-10.
The measures may still change. No perceptual experiment supports them
beyond the informal preference of the owner of the project, reported in
Section 1. Section 10 gives the limits of the work and Section 11 the
questions to examine first.

![The neighbours of heatA-n, with heatA, cividis and plasma, each as four colour bars beside its path in the plane of L* and the heat index](img/order_maps_family.png)

## 1. The question and the answer in brief

The earlier note said that a map shows order if, for each observer, its
lightness L* and its warmth, measured by the heat index H of Ou et al.
(2004a), both change monotonically and in agreement. The four observers
are normal vision and the protan, deutan and tritan observers simulated by
the method of Machado et al. (2009). The earlier note found that lightness
alone allows a map 201 long (`mono`; 166 for the observer to whom it is
shortest), that warmth added for normal vision alone allows 147 (`heatA-n`;
114), and that warmth added for every observer allows 75 to 106 for the
worst observer, no more than grey (107). Lengths are measured in the
CAM16-UCS of that note, with its weight on lightness, and are written below
as the length in normal vision followed, in parentheses, by the least
length over the four observers.

Since then the owner of the project has compared the maps on images from
the owner's own work, and reports that `mono` works well. In several blind
trials, in which the maps were assigned at random and the owner chose the
preferred image, `heatA-n` was chosen over cividis every time. This is the
informal preference of one person. It is the reason for the attention given
to `heatA-n` here, and it is not evidence that the map is read more
accurately.

The first finding qualifies the lengths themselves. `heatA-n` turns through
90° at seven of every ten of its points: it is a zigzag whose legs are one
step, 3.8 units, long. The construction allows such turns and gains length
by them, by a factor of up to √2 in a plane. The turns raise the colour
difference between neighbouring values and do nothing for values further
apart than about two steps. The effective length (Section 3.1), which is
the length of the straight map with the same reading error, is 107 (92)
for `heatA-n` at a tolerance of 5 and 122 (92) at a tolerance of 3,
against 103 (95) and 104 (96) for cividis. By the measures of this study,
then, `heatA-n` is read like cividis at any tolerance of 5 or more and
about a sixth better at a tolerance of 3, in normal vision; what it adds to
cividis is colour difference between close values. With the turn at each
point limited to 30° the same construction gives `heatA-s`, 145 (121) long
with an effective length of 140 (105). `mono`, the maps of the `loc`
family and the maps of warmth alone with free lightness have few sharp
turns, and their effective lengths in normal vision are within a tenth of
their lengths. Both figures are given throughout.

Four questions were answered by construction with
`readable.lengthen` under altered conditions (Section 3).

Warmth alone (Section 4). With the lightness left free and the heat index
required to rise, the longest distance-monotone maps found (maps in which
no colour has a second place on the bar at any tolerance) were 135 (127)
when the heat index was required to rise for normal vision (`warm-n`) and
131 (121) when it was required for every observer (`warm`). They are
shorter than `mono` and no longer than coolwarm (145; 135), which is
nearly such a map already. Warmth alone does reach every observer at a
length of 121, where warmth with rising lightness reached 75 to 106 in the
earlier note and 99 here (Section 5.3). Held within a band of lightness the
maps shorten and begin to zigzag: within ten units of J', the lightness of
CAM16-UCS, the best was 116 (95) with an effective length of 92 (73),
below grey. A map of warmth alone has no order of lightness, and by the
literature of Section 2 it is a poor carrier of fine detail.

The neighbours of `heatA-n` (Section 5). The stored map had not finished
its optimisation. Continued with more points, it reaches 165 (133) by
further zigzag (`heatA-n2`, effective length 122; 104). Its length is
insensitive to the required lightness share (the least rise of lightness
per unit of length) up to 0.3, and falls by about
ten for each five units of J' by which the ends are kept from black and
white. A start from plasma gives a smooth map through purple and orange,
162 (137) with an effective length of 146 (123) (`heatP-n`). The heat
index can be made to rise for the protan and deutan observers as well as
for normal vision at no loss (`heatA-pds`, 149 (125), effective length
147 (112)); no map near `heatA-n` was found that adds the tritan observer.
The earlier note attributed the limit of 75 to 106 to the protan and
deutan observers. That does not hold in general: which observer limits the
map depends on where in the gamut the map lies.

Order for normal vision alone (Section 6). If the locating, corner and
lightness conditions are asked of normal vision only, while the steps of
the other observers stay within the band of uniformity, a
distance-monotone map can be 230 (179) in place of 201 (166) (`mono-u`). At
a locating tolerance of 20 the gain is large: 460 (367) in place of 253
(201), with an effective length in normal vision of 414 (`loc20-u`). The
colour-deficient observers then see a map that is still uniform and still
nearly monotone in lightness, but in which a colour has a second place on
the bar at a tolerance below 1, and their effective lengths (151 to 239)
are near those of `mono` and `loc20` (138 to 203).

Other cues (Section 7). A map of two scales, in which the lightness rises
over every tenth of the range and may fall within it, can be 520 long in
normal vision with a locating tolerance of 9 (`wave-u`). It was found only
with the locating condition dropped for the colour-deficient observers;
asked of every observer, the trials did not meet the conditions. Contrast
against the background, chroma and the sequence of a heated body were
examined as cues by measurement only, and none gave a longer ordered map.

The maps are compared in Section 8. They are local optima under one colour
difference formula and one model of colour-deficient vision, and the
reading of warmth as magnitude has no experimental support (Sections 2 and
10). A tool for blind comparison by preference, `tools/blind_compare.py`,
is described in Section 9.

## 2. Earlier work

Lightness as a cue to magnitude. Schloss et al. (2019) measured how fast
thirty observers read maps whose legend assigned the larger quantity to the
dark or to the light end, with the scales Autumn, Hot, Gray and Jet of
MATLAB and the blues of ColorBrewer, on white and on black backgrounds.
Readings were faster when dark stood for more. For the grey scale this held
on the white background only, and they explain the exception by a second
bias, opaque-is-more: a scale that looks like one colour of varying opacity
over the background is read with the more opaque end as the greater. Sibrel
et al. (2020) found a third bias, hotspot-is-more, in which a compact region
that stands out is taken to be high; it cancelled or overcame dark-is-more
only when the hotspots were light and salient. Soto, Schoenlein and Schloss
(2023) found that dark-is-more follows the numbers of the legend when the
legend names no concept.

Warmth and chroma as cues. We found no experiment that shows warm colours
to be read as more in a colour map. Schloss et al. (2019) did not vary hue
as a factor; in their supplement, the readings of Jet were faster when its
cool end stood for more, which they attribute to the cool half of Jet being
the darker. Moreland (2009) chose blue and red as the ends of a diverging
map because cool and warm colours "most naturally have 'low' and 'high'
connotations", on the authority of the literature on colour naming and
without a test of reading. The association of red with hot and blue with
cold is a convention of temperature maps, and Cuff (1973, abstract seen)
preferred a scale of lightness even there. For chroma, Schoenlein, Sidibe
and Schloss (2026) report a saturated-is-more bias with lightness held at
L* = 50, which they describe as preliminary. The order by warmth assumed in
Section 8 of the earlier note is therefore a convention without measured
support, and this note inherits that weakness.

The heat index. Equation (10) of the earlier note is the model of Ou et al.
(2004a), restated as equation (5) of Ou et al. (2004b), which we read. It
was fitted to the ratings of twenty colour samples by thirty-one observers;
we did not verify that they were screened for colour vision. For
colour-deficient observers we found one study. Sato and Inoue (2016) scaled
the warmth of single colours for thirteen red-green deficient men, ten of
them deuteranomalous and three dichromats. Warmth still ran from red to
blue, less sharply than for normal observers. In a regression on cone
contrasts the weight of the L−M contrast was lower than for normal
observers, and for the three dichromats it was smaller than the weights of
the S contrast and of luminance. The authors call the result preliminary.
It agrees in direction with the assumption made here, that a dichromat's
warmth follows the axis from blue to yellow, and it suggests that lightness
enters the dichromat's judgement of warmth, which equation (10) does not
allow.

Lightness and form. Ware (1988) predicted from the properties of the
luminance channel that "a luminance gradient will be better at revealing
the shape or form of a surface than a gradient that changes only in color",
and found grey sequences rated better than a spectrum sequence for two of
the surfaces, in the paper's words a partial confirmation. No sequence of
constant luminance was tested. The contrast sensitivity of the chromatic
channels is low-pass: Mullen (1985, abstract seen) found that red-green and
blue-yellow gratings of constant luminance are seen less well than
luminance gratings above about 0.5 cycles per degree and not at all above
11 to 12. Kovesi (2015, Section 4.2) writes that maps of constant lightness
"are designed for use with relief shading. On their own these colour maps
are not very useful because features in the data are very hard to discern",
and shows a sine pattern that is "almost impossible to discern" in such a
map. Moreland (2009) notes that the reversal of lightness at the middle of
a diverging map makes a Mach band there unless the lightness is levelled
off.

Named sequences. The sequence of a heated body, from black through red,
orange and yellow to white, is often called naturally ordered. Its
lightness rises throughout, which is enough to account for the order.
Levkowitz and Herman (1992, abstract seen) found observers to do
significantly better with a linearised grey scale than with the heated-body
sequence. We found no
experiment that shows the sequence to be read as ordered apart from its
lightness.

Maps with a fast component of lightness. Lombeyda and Desbrun (2003,
abstract seen) state that maps "exhibiting a high frequency luminosity
component have proven to be useful" where features or contours are to be
detected. The wave maps of Samsel, as described by Zeller and Rogers
(2020), "cycle through luminance distribution across many hues" to give
more contrast along the map. Neither source treats the order that such a
map keeps. In the terms of Bujack et al. (2018), as restated by Nardini et
al. (2021), a wave of lightness on a slow trend loses intrinsic order
wherever the wave outruns the trend, and can keep legend-based order if no
colour recurs. Section 3.1 gives a measure of the scale at which the order
is lost.

## 3. Measures and conditions

The coordinates, the observers, the length L, the locating tolerance δ0,
the reading error Ē(δ), the lightness share and the order cues are those of
the earlier note, Sections 3 and 8. Its equation numbers are cited with the
prefix A. Four measures and six conditions are added or brought into use.

### 3.1 Measures

The effective length. For a straight map of uniform speed the mean reading
error at the tolerance δ is Ē(δ) = δ/L. The effective length of any map at
that tolerance is

$$L_e(\delta) = \delta \,/\, \bar{E}(\delta), \tag{1}$$

the length of the straight map that reads as well. A map that winds, or
zigzags, at a scale below δ has an effective length below its length,
because its turns add to the colour difference between neighbouring values
and not to the difference between values that the tolerance can tell
apart. A map with second places has a small effective length however long
it is. L_e depends on δ, and is given at δ = 5 unless another value is
stated. Three properties limit it. It is a mean over the map, and does not
show a rare gross error; the greatest reading error is given where that
matters. It falls where the speed is uneven, so that grey, which is
straight, has 102 against a length of 107, and the published maps are
discounted for unevenness where the maps built here at equal steps are
not. And it rests on the model of reading of the earlier note. In
computing it, the reading error of each of the 600 samples is carried, by
interpolation, to the place between samples where the colour difference
crosses δ. Counted in whole samples, as the reading error of the earlier
note is, the effective length of a map 450 long would be too great by a
fifteenth. The length remains the measure of the colour difference between
neighbouring values, which is what the maps of [hdrmaps.md](hdrmaps.md)
were made for; the effective length is the measure of how well a value is
read. `readable.effective_length` and the entry `effective` of
`readable.readability` give it.

The order scale. Let v(t) be a cue, L* or H, along the map for one
observer, with v(1) > v(0); otherwise its sign is changed. The order scale
is

$$\sigma = \max\,\{\, t - s \;:\; s < t,\ v(t) < v(s) - a \,\}, \tag{2}$$

the greatest separation in the data of two places that the cue shows in the
wrong order by more than an allowance a, taken as 1 for L* and 0.04 for H.
It is zero for a monotone cue. Two values further apart than σ are shown in
the right order by the cue. A cue that returns near its first value has σ
near 1, and σ is not defined when the ends differ by less than a. The share
of the variation that runs back, used in the earlier note, does not
distinguish a ripple from a reversal; σ does. `readable.order_cues`
returns both.

Shares. The lightness share of the earlier note counts the net rise of
lightness. To describe what carries the local contrast of a map we use
instead the total variation of the first coordinate, J'/0.77, divided by
the length, and call it the light share; it is 1 for grey. The heat share
is the total variation of H, multiplied by 50, divided by the length. The
factor 50 is the scale at which condition (A9) of Section 8 enters the
linear programme and is only a rough conversion to colour difference: on
the maps of Section 4 the heat share reaches 1.4 to 1.5, so that one unit
of H is nearer 35 units of colour difference along those paths. The shares
are given by `readable.shares`.

Contrast against a background. `readable.contrast_cue` gives the colour
difference between each colour of the map and a background colour: its
least value, its change from the first colour to the last, and the share of
its variation that runs against that change.

### 3.2 Conditions

The conditions of `readable.lengthen` are (A6) to (A9) of Section 5 of the
earlier note and (A9) of its Section 8. The six below are added to them,
except the last, which existed but had not been used.

1. Free lightness (`rise=None`). Condition (A9) of Section 5, that the
   lightness rise at each step, is dropped.
2. A band of lightness (`j_range`). The lightness J' of each point, in
   normal vision, lies between two limits.
3. A peak (`peak=p`). The lightness rises up to the place p of the range
   and falls after it, as in a diverging map.
4. A span (`span=k`). The lightness is required to rise over every k
   steps,

   $$J^o_{i+k} - J^o_i \ge r\,k\,\ell, \tag{3}$$

   and may fall within them. Here $J^o_i$ is the first coordinate of point
   i for observer o, r the lightness share required and ℓ the step.
5. Order for some observers (`order_kinds`). Conditions (A7), (A8) and
   (A9) of Section 5 are applied to the observers named and dropped for
   the others, for whom only the limits on the steps remain: each step
   within a factor 1 ± 0.3 of their mean, and at least 0.7 of the step of
   normal vision.
6. A limit on the turn (`turn`). Condition (A8) allows the polyline to
   turn through 90° at each point. A smaller limit, 30° to 60°, forbids
   the zigzag described in Section 5.1.

The least rise w of the heat index per step, condition (A9) of Section 8,
may also be given separately for each kind of observer. Unless stated, the
settings are those of `mono` and `heatA-n`: unlimited tolerance, r = 0.05,
band 0.3, least step 0.7, turns of up to 90°, and 40 points. The shortfall
of a condition is the amount by which the result fails it, and that of the
heat condition is taken as 50 times the shortfall in H. A map is counted
only if every shortfall is less than 0.02 of a step; at a step of 4 this
passes a rise of H of 0.0016 less than the one asked.

The trials below are defined in `tools/order_maps.py` and stored in
`docs/data/order_trials.json`. Each lengthens one start under one setting
and is cut off after five minutes (ten for the trials of Section 7.1). Their
results are local optima; the spread between starts is given where it
matters. A trial that does not meet its conditions has usually stalled
within seconds at a point from which the linearised problem offers no
acceptable step. Such a trial shows that the method failed from that
start, and does not show that no map exists.

## 4. Warmth alone

### 4.1 Trials

The heat index was required to rise by at least w = 0.005 at each step, for
normal vision or for every observer, with the lightness free. The starts
ran from blue to red: the diverging maps coolwarm, bwr, RdYlBu, seismic,
berlin, vanimo and managua of matplotlib, two arcs of constant lightness
(through purple, and through green and yellow), and three polylines whose
lightness rises and falls in other ways. The table gives the best result of
each kind of trial.

| Condition on lightness | Heat rises for normal vision | Heat rises for every observer |
|---|---|---|
| free | 135 (127), from bwr | 131 (121), from bwr |
| rising to a peak at the middle | 137 (120), from bwr | 130 (117), from bwr |
| J' within 55 to 65 | 116 (95), from coolwarm | 108 (86), from RdYlBu |
| J' within 57 to 63 | 107 (93), from coolwarm | 97 (80), from RdYlBu |
| J' within 59 to 61 | 95 (79), from coolwarm | 97 (77), from RdYlBu |
| free, locatable up to 20 | 252 (197), from RdYlBu | 143 (132), from RdYlBu |

Among the other starts with free lightness, the diverging maps gave 114 to
126 in normal vision and the arcs of constant lightness 65 to 116. One
polyline, from light cyan through blue and purple to red, gave 150 (120)
with the heat index rising for normal vision. Its lightness falls nearly
throughout, so that it is a map of the design B of the earlier note more
than a map of warmth alone, and its warmth runs back for the protan and
deutan observers by 0.39 and 0.30. Eight spirals about the line from blue
to red, of one and two turns, were also tried in a trial not repeated by
the tool. Those that met the conditions were 95 to 113 long, and most did
not meet them.

Four maps are kept: `warm-n` and `warm` (free lightness, from bwr),
`warm-band` (J' within 55 to 65, heat for normal vision) and `warm20-n`
(locatable up to 20, heat for normal vision).

![Maps of warmth alone, with coolwarm and bwr](img/order_maps_warm.png)

### 4.2 What the maps are

With the lightness free the optimiser keeps the form of a diverging map:
`warm-n` and `warm` run from a saturated blue through pale lavender or
white to orange-red, with the lightness rising and then falling. They are
smooth, with a median turn of 6° to 7° at their points and effective
lengths of 126 (116) and 124 (114). Their heat share is about 1.4, so that
they run nearly straight down the gradient of H, and their change of H is
3.6 to 3.7 in normal vision against 1.96 for `heatA-n`. Like `mono`, they
spend little length on turns. Longer maps may exist. The level surfaces of
H are cylinders along the lightness axis, so a path could in principle wind in lightness while H
creeps upward, and the theorem of Rote (1994) would allow a plane curve of
increasing chords about twice as long as the distance between its ends;
the ends of `warm-n` are 73 apart, so about 150. The optimiser did not find such a path from
any start tried.

The published maps are close to these. coolwarm is 145 (135) long, its
heat index runs back by 0.03 in normal vision and 0.13 for the protan
observer, and it is locatable up to 43. bwr is 152 (149) long and its heat
index is monotone to within 0.06 for every observer, but it is locatable
only up to 8, because its white middle is approached at an acute angle.
The construction makes such a map distance-monotone and uniform, and
shortens it in doing so.

For the protan and deutan observers the maps of warmth alone are maps from
blue to dark yellow. Their change of H for those observers is 2.0 to 2.4,
about that of cividis (2.2 and 1.9) and twice that of `heatA` (0.9 and
1.0); for the tritan observer it is 2.9 to 3.3, against 0.8 for both of
those maps. Their lengths for the protan and deutan observers (121 to 128)
are close to those of normal vision. Of the ways found to give every
observer a monotone heat index, warmth alone is therefore the cheapest: 121
for the worst observer against 89 for `heatA`.

`warm20-n` (locatable up to 20) gains its length differently. It turns
through more than 80° at
half of its points, and its effective length is 193 (164) against a length
of 252 (197).

### 4.3 What a map of warmth alone loses

The order of lightness is lost. The lightness of `warm-n` and `warm` runs
back by 0.49 of its variation and has an order scale of 0.7 to 0.98,
according to the observer: two values at opposite ends of the map may have
the same lightness. A reader who takes lightness as the cue (Section 2)
will read each half of the map correctly and the whole map wrongly, as with
any diverging map used for sequential data. The middle of the map is a
point of greatest lightness and will show as a band (Moreland 2009).

A band of lightness removes the peak and little else. `warm-band` has a
light share of 0.53: half of its colour difference is still lightness,
which zigzags within the band of ten units, and its effective length is
92 (73) against a length of 116 (95). In a band of two units the same
happens on a smaller scale: the trials gave lengths of 84 to 97 with light
shares of 0.2 to 0.5, made of steps of two units of J' up and down, and
mean reading errors of 12 to 17 per cent of the range at a tolerance of 10
against 9.6 for grey. A map of warmth at truly constant lightness is thus
shorter than grey by these measures. By Kovesi (2015) and Mullen (1985) it
will also show fine detail poorly, a loss that the measures of this note
cannot show, since they count a unit of chromatic difference as much as a
unit of lightness at every spatial scale. By eye `warm-band` is muddy: it
passes through a grey-violet and a grey-brown middle.

One property is gained. The maps of free lightness remain
distance-monotone when the weight of lightness in the colour difference is
changed from 0.77 to the standard 1.0, where `mono`, `heatA-n` and their
neighbours fall to locating tolerances of 6 to 9 (Section 10). They do not
depend on a small share of lightness.

## 5. The neighbours of heatA-n

`heatA-n` was built from cividis with the heat index rising by at least
w = 0.01 per step for normal vision, and with rising lightness and the
locating conditions for every observer. Its settings were changed one at a
time, starting in most trials from the stored map.

### 5.1 Turns

Condition (A8) of Section 5 of the earlier note allows a turn of up to 90°
at each point of the polyline, the limit at which a map stays
distance-monotone at its corners. The optimiser uses the allowance. Of the
38 interior points of `heatA-n`, 71 per cent turn through more than 80°,
and the median turn is 90°: the map is a zigzag about a path that
resembles cividis. A plane zigzag of right angles is √2 times as long as
its axis, and a staircase in three dimensions √3 times. Over two steps the
chord of `heatA-n` is 0.78 of the arc, and over four steps 0.73. The table
gives the turns of each map in normal vision, with the length and the
effective lengths at tolerances of 3, 5 and 10. It is printed by
`tools/order_maps.py turns`.

| Map | points | step | median turn | points turning more than 80° | L | L_e(3) | L_e(5) | L_e(10) |
|---|---|---|---|---|---|---|---|---|
| cividis |  |  |  |  | 106 (98) | 104 (96) | 103 (95) | 102 (93) |
| `heatA-n` | 40 | 3.8 | 90° | 0.71 | 147 (114) | 122 (92) | 107 (92) | 104 (90) |
| `heatA-n2` | 60 | 2.8 | 57° | 0.43 | 165 (133) | 132 (106) | 122 (104) | 116 (101) |
| `heatA-mid` | 40 | 3.9 | 89° | 0.66 | 152 (116) | 126 (91) | 112 (93) | 110 (90) |
| `heatA-pd` | 40 | 4.0 | 59° | 0.26 | 157 (132) | 139 (114) | 128 (113) | 121 (107) |
| `heatP-n` | 40 | 4.1 | 10° | 0.08 | 162 (137) | 152 (125) | 146 (123) | 139 (121) |
| `heatA-s` | 60 | 2.5 | 18° | 0.00 | 145 (121) | 144 (108) | 140 (105) | 130 (101) |
| `heatA-mids` | 40 | 3.6 | 18° | 0.00 | 141 (118) | 140 (106) | 139 (102) | 132 (96) |
| `heatA-pds` | 40 | 3.8 | 21° | 0.00 | 149 (125) | 148 (114) | 147 (112) | 139 (111) |
| `mono` | 40 | 5.2 | 33° | 0.11 | 201 (166) | 190 (145) | 185 (138) | 170 (130) |

The legs of the zigzag are one step long, 2.8 to 4 units, and the chord
over two steps of `heatA-n` is 5.4. A reader who matches a colour to the
bar within a tolerance of 5 or more gains nothing from the zigzag: the
effective length of `heatA-n` is 107 (92) at 5 and 104 (90) at 10, and
that of cividis 103 (95) and 102 (93). At tolerances below the chord the
zigzag begins to count. At a tolerance of 3 the effective length is 122 in
normal vision against 104 for cividis, and at 1 it is 134 against 104. The
worst observer gains nothing at any of these. Hence `heatA-n` reads like
cividis if the tolerance of a match is 5 or more, and gains about a sixth
if the tolerance is 3; which tolerance applies is not known (the earlier
note, Section 9).

What `heatA-n` adds to cividis at every tolerance is colour difference
between neighbouring values: a small change of the data moves the colour
1.4 times as far, alternately toward teal and toward rose, and the faint
bands seen in the colour bar are the legs of the zigzag. The smooth map
`heatA-s` below adds as much, in one direction. The comparison of
`heatA-n` with cividis that the owner of the project made (Section 1) was
thus a comparison of maps of unequal length and nearly equal effective
length. A
comparison of `heatA-n` with `heatA-s` holds the length fixed and varies
the banding and the effective length (Section 11).

With the turn limited to 30° the construction gives maps whose effective
length at a tolerance of 5 is within a twentieth of their length in normal
vision. From `heatA-n` with 60 points the result was 145 (121), `heatA-s`;
with 40 points it was 127 (110). With limits of 45° and 60° the lengths
from `heatA-n` were 141 to 147 and the effective lengths 124 to 141. From
cividis the result depended on the limit, 106 (93) at 30°, 127 (108) at
45° and 121 (105) at 60°, with effective lengths of 102, 119 and 104. The
gains from that start are smaller and less regular than those from
`heatA-n`, a further sign that the results are local optima. From plasma the result is nearly the
same with any limit, 149 to 153 against 162, because that map was smooth
already. `mono` loses a seventh of its length under a limit of 30° (173;
150) and little of its effective length (170; 134).

`heatA-s` is not `heatA-n` straightened. Its points lie 2.9 from the curve
of `heatA-n` in the mean and 5.5 at most, and 4.8 and 10.4 from cividis:
it is a neighbour of `heatA-n` with broader regions of hue.

The smooth maps are also less sensitive to the weight of lightness. With
the standard weight of 1.0 the least locating tolerance is 12 for
`heatA-s`, 21 for `heatA-mids` and 42 for `heatA-pds`, against 5.6 to 8.8
for the zigzag maps (Section 10).

The remaining trials of this section were made with turns of up to 90°,
and their lengths include zigzag. They show how the settings act on the
family. For the choice of a map the effective lengths of the table above
and of Section 8 are the figures to use.

### 5.2 Settings

Convergence. The stored map is 147 (114) long. The same settings continued
from it gave 162 (125): the building loop of the earlier note stops when a
round of sixty iterations gains less than a thousandth, and the trust
region, reset at each round, then found further gains. With 60 points in
place of 40 the result was 165 (133), and with 80 points 164 (126). The
stored map is kept under its name, since it is the map that was judged by
eye, and the map of 60 points is `heatA-n2`.

Warmth per step. The figure below shows the length and the effective
length against the change of H in normal vision for six starts at eight
values of w from 0.0025 to 0.06, and for the trials of Section 5.1. The
change of H that results is set more by the start than by w: maps started
from cividis, plasma or `heatA-n` keep a change near 2 for any w up to
0.04, and helices started near the grey axis keep a change of 0.3 to 0.6
at lengths of 173 to 181. The longest maps found were 201 at no change of H
(`mono`), about 175 to 180 at a change of 0.5 to 1.0, about 165 to 170 at
a change of 2.0, and 130 at 2.5. A larger w at the same change of H
shortens the map (147 at w = 0.04 and 130 at w = 0.06, from `heatA-n`) and
spreads the warmth more evenly along it. In effective length the smooth
maps at a change of H near 2 reach 139 to 150, against 185 for `mono`:
warmth for normal vision at the level of cividis costs a fifth to a
quarter of what lightness alone allows.

![Length and effective length against the change of the heat index in normal vision, for the trials in which the heat index rises for normal vision, and for the named maps](img/order_maps_rate.png)

The ends. With J' held between limits, the lengths from `heatA-n` were 161
(123) for 25 to 95, 152 (116) for 30 to 92, 141 (109) for 35 to 90 and 128
(98) for 40 to 88, against 162 (125) without limits, where the map runs
from 25 to 96. Each five units by which both ends are drawn in costs about
ten units of length. The change of H grows as the ends are drawn in (2.14
at 30 to 92 and 2.3 at 35 to 90), because the dark blue and the light
yellow that remain are more colourful than near-black and near-white. The
maps for 30 to 92 are `heatA-mid` and, with the turn limited to 30°,
`heatA-mids` (141; 118). No colour of `heatA-mids` comes within 17 of a dark
grey background (sRGB 0.15) or within 27 of white, so that neither end
merges with the surround (Section 7.2). The limits by hue that MCCP
calibrated for discrete colours were not applied. They concern the
legibility of marks, and a floor of J' near 46, as the shipped maps have,
would shorten the map further than any of these trials.

The lightness share. Raising the required share r from 0.05 to 0.15 and
0.3 gave 168 (132) and 164 (126), at no cost. Over the whole map the net lightness share is
already about 0.5, and a requirement of 0.3 at every step can be had
without loss.

Uniformity. A band of uniformity of 0.2 in place of 0.3 gave 153 (121),
with the ratio p95/p5 of speeds (the 95th percentile of the speed along the
map over the 5th) at 1.48 in place of 1.84, and a band of 0.5 gave 176
(138). Dropping the band and keeping only a least step of 0.5 gave 168
(131).

The start. From plasma the result was 162 (137), with the same change of H
as from cividis (`heatP-n`). From viridis it was 150 (119); from inferno
152 (121) at a change of H of 1.1; from magma 158 (130) at 0.9; from hot
136 (98) at 0.6; from turbo 117 (95) at a change of 2.8, between J' of 45
and 86. Three helices of half a turn gave 116, 121 and 160, and three of
one and a half turns 158 to 178, with changes of H of 0.4 to 0.6.

A finite tolerance. Asking for a map locatable up to 40, 20 or 10 in place
of distance-monotone, with 60 points, gave 160 to 167, no gain over
`heatA-n2`. The family is limited by the heat condition and gains nothing
from a relaxed locating condition.

### 5.3 The observers given the heat condition

With w = 0.01 for normal vision and w = 0.0025 for the protan and deutan
observers, from `heatA-n`, the result was 157 (132), and the heat index of
those observers changes by 2.1 and 1.9 with 0.01 or less of its variation
running back (`heatA-pd`). With the turn limited to 30° the result was 149
(125) with an effective length of 147 (112) (`heatA-pds`); in normal vision
this effective length and that of `heatP-n` are the greatest of the family.
With w = 0.005 for the two observers it was 148 (124), and the settings of `heatA-pd` started from cividis gave 123
(107). Adding the tritan observer at either value, or taking normal vision
and the tritan observer alone, did not meet the conditions: the results
were about 100 long with shortfalls of a quarter to two fifths of a step.
For the tritan observer the simulation turns the blue end of this map teal
and the yellow end pink, and no path near `heatA-n` was found that keeps H
rising for that observer and for normal vision at once. These trials
stalled within seconds of their start (Section 3.2), and are evidence
about the method from this start more than about the gamut.

The earlier note reported, from other starts, that the protan and deutan
observers set the limit of 75 to 106 on maps whose heat index rises for
every observer. Near `heatA-n` they cost almost nothing (157 against 162)
and no map was found that meets the condition for the tritan observer. The
same question was put from `heatA`, the map of low chroma whose heat index rises for all four, with
w = 0.01 for normal vision and 0.0025 for the others. For all four
observers the result was 113 (99); without the tritan observer 124 (100);
without the protan and deutan observers 132 (106); for normal vision alone
138 (112). There each kind of observer costs a tenth or so, the protan and
deutan pair somewhat more than the tritan. No one kind of observer sets
the limit: it depends on the part of the gamut the map runs through, and
the two regions tried are two local families. The map of 113 (99) is
itself longer than `heatA` (94; 89) at nearly the same change of H, which
the smaller w for the colour-deficient observers explains. It also shows
that the range of 75 to 106 quoted from the earlier note was not a limit.
Tritan defects are rare, and a map that gives warmth to normal, protan and deutan
observers and lightness to all four is a reasonable compromise where it
can be had.

### 5.4 Appearance

`heatA-n2` and `heatA-mid` are close to `heatA-n`: a muted blue, then
grey, olive and tan, then yellow, with faint bands of teal and rose.
`heatA-n2` is darker at its start, a clearer yellow at its end and greener
in the middle. `heatA-mid` has the more saturated blue. `heatA-pd` is
darker and passes through a long grey-brown middle; it is the muddiest of
the family. The smooth maps have fewer and broader regions of hue.
`heatA-s` runs from blue through slate, a grey olive and a rose tan to
yellow, and reads as a more colourful cividis. `heatA-mids` is like it,
with a greener middle and a yellow-green end. `heatA-pds` runs from navy
through a brown mauve, olive and salmon to pale yellow, less muddy than
`heatA-pd`. `heatP-n` is vivid, a plasma with more steps in it, and to the
protan and deutan observers it is blue, grey and yellow like the others.

## 6. Order for normal vision alone

Section 6.4 of the earlier note found that with the conditions applied in
normal vision alone a map locatable up to 20 could be 741 long, and that
the protan observer could not read it. A middle course keeps the
conditions of order (locating, corners, rising lightness, and the heat
condition where used) for normal vision, drops them for the other
observers, and keeps for those observers the uniformity that path10 and
path20 have: steps within the band, and at least 0.7 of the step of normal
vision. In the table, the locating tolerance apart counts only second
places more than 5 per cent of the range from the first.

| Map | L | L_e(5) normal | L_e(5) protan, deutan, tritan | δ0 normal | δ0 least | δ0 apart, least | L* back, worst |
|---|---|---|---|---|---|---|---|
| `mono` | 201 (166) | 185 | 140, 142, 138 | none | none | none | 0.00 |
| `mono-u` | 230 (179) | 204 | 142, 142, 152 | none | 0.5 | 9.8 | 0.00 |
| `heatA-n` | 147 (114) | 107 | 96, 104, 92 | none | none | none | 0.00 |
| `heatA-u` | 175 (141) | 131 | 106, 115, 101 | none | 1.0 | 12.7 | 0.04 |
| `loc20` | 253 (201) | 240 | 203, 196, 159 | 19.6 | 18.9 | 19.1 | 0.00 |
| `loc20-u` | 460 (367) | 414 | 151, 178, 239 | 14.9 | 0.1 | 0.6 | 0.09 |
| path10 | 302 (273) | 268 | 244, 225, 70 | 9.7 | 2.3 | 3.1 | 0.49 |
| grey | 107 (107) | 102 | 102, 102, 102 | none | none | none | 0.00 |

At an unlimited tolerance the gain is small: 230 against 201 for lightness
alone, 175 against 162 for the heat family, and 170 (146) against 135 (127)
for warmth alone (a trial from bwr, not kept as a map). The colour-deficient
observers lose the property of being distance-monotone, with second places
at a tolerance of 0.5 to 2.7, but those second places lie close to the
first, and their lightness, their reading errors and their effective
lengths change by a tenth or less. `mono-u` is nearly the same map as `mono` to the
eye. `heatA-u` is a zigzag like `heatA-n`. The gain is hardly worth a
separate map.

At a tolerance of 20 the gain is large for normal vision. `loc20-u` is 460
long, with an effective length of 414 at a tolerance of 5 and 375 at 10,
against 240 and 226 for `loc20`, and its lightness rises throughout. Its
locating tolerance is 14.9, short of the 20 asked; as with the earlier
maps, the shortfall lies between the points of the polyline. Counting
distant second places only, it is 19.9. With the turn limited to 45° the same trial
gave 322 (274), with an effective length of 313.

For the protan and deutan observers a colour of `loc20-u` has a second
place at a tolerance of 0.1, and a distant one at 1.2 and 0.6. The least
colour difference between parts of the map a tenth of the range apart is
3.3 and 3.6, against 8.7 and 9.8 for path10. Their lightness runs back by
0.09 and 0.02 of its variation, with an order scale of 0.11 for the protan
observer. Their effective lengths are 151 and 178, between those of `mono`
and of `loc20`, and their greatest reading errors at a tolerance of 10 are
18 and 15 per cent of the range, against 8 for `loc20` and 84 for the
protan observer with path10. The confusions are local for the most part.
The effective length is a mean and does not show the worst case, which
the separation of 3.3 and the greatest error do. With r raised to 0.2 and
0.3 the map was 364 (294) and 298 (237), and the lightness of every
observer was monotone to within 0.01.

`loc20-u` therefore serves a reader of normal vision as a long map of
rising lightness. To the protan and deutan observers it is a uniform map
whose lightness is nearly in order, and it serves them about as well as
`mono` does for reading a value, and worse than `loc20`. It does not serve
them as a map in which every colour has one place. By eye it is garish: a rainbow
of two turns laid on a ramp of lightness, through violet, brown, magenta,
olive, pink, sky blue and lime. The simulated protan and deutan bars show
alternating blue and dark yellow bands on the ramp.

![The maps of Sections 6 and 7.1, with mono, loc20 and path10](img/order_maps_other.png)

## 7. Other approaches

### 7.1 Two scales

path10 is long because its lightness rises and falls many times, and for
that reason it has no order. A map of two scales would keep a rising trend
of lightness, which gives order between values that are far apart, and lay
a wave of lightness upon it, which gives local contrast in the channel that
carries detail (Section 2). Condition (3) expresses this: the lightness
rises over every k steps. The order scale (2) of L* measures what is kept.

The starts were helices about the grey axis with five to ten waves of
lightness upon the trend (`absolute_maps.wave`). As constructed, before any
optimisation, such a curve is 310 to 540 long in normal vision with an
order scale of 0.1 to 0.3, and its parts a tenth of the range apart differ
by at least 10 to 20. For the protan and deutan observers the same curves
have parts that coincide: two values far apart in the data are shown in
one colour. A wave of lightness returns to each lightness three times, and
hue must tell the three apart. Normal vision has a plane of hues at each
lightness and the dichromat a line.

Eight trials asked for the locating condition at a tolerance of 10 for
every observer, with spans of 4 and 8 of the 79 steps of the map and
r = 0.1. None met the
conditions: the shortfalls were 0.3 to 0.7 of a step, and the protan and
deutan locating tolerances of the results were 0.1 or less in seven of
the eight. A further thirty-two, with other waves, at tolerances of 5 and
10 and with r of 0.1 and 0.2, failed likewise and are not repeated by the
tool. With the conditions of order for normal vision alone (Section 6), the
same eight trials met their conditions. With a span of 4 they gave lengths of 520 to
630 in normal vision (424 to 542 for the worst observer), locating
tolerances of 8.5 to 8.9 in normal vision, and order scales of L* of 0.08
to 0.13. With a span of 8 they gave 702 to 798 (594 to 657), and order
scales of 0.17 to 0.26. One of the first is kept as `wave-u`.

`wave-u` is 520 long in normal vision, longer than path10 and nearly as
long as path20 (594). Its lightness is in order between any two values
more than 0.09 of the range apart (0.17 for the protan observer), where
that of path10 has no order at any separation. Its effective length in
normal vision is 437 at a tolerance of 5 and 319 at 10, the second being
beyond the tolerance it was built for. Its light share is 0.47 against
0.23 for `loc20-u`: about half of its local contrast is lightness. For the
protan and deutan observers it has distant second places at a tolerance of
0.2 to 0.3 and parts that coincide, effective lengths of 110 and 120,
little better than grey, and greatest reading errors of 25 and 15 per cent
of the range.

The figure shows a ramp with a ripple of constant amplitude through some of
the maps, as in [hdrmaps.md](hdrmaps.md). The ripple is plainer in
`loc20-u` and `wave-u` than in the maps of monotone lightness and warmth.
By eye `wave-u` is the least pleasing map of this note: dark teeth cross a
sequence of saturated hues, and an image shown through it would be banded.
Whether the bands help or mislead a reader is a question for a trial with
images, which these measures cannot answer.

![A ramp with a ripple of constant amplitude, in strips of shorter period downward, through eight maps](img/order_maps_ripple.png)

### 7.2 The background

The opaque-is-more bias (Section 2) suggests that a map reads as rising if
its colours draw away from the background. The table gives, for normal
vision, the colour difference of each map from a dark grey background
(sRGB 0.15, that of the image viewer) and from white: its least value, its
change from the first colour to the last, and the share that runs back. It
gives the change and the share back of the CIELAB chroma also. It is
printed by `tools/order_maps.py cues`.

| Map | dark: least | change | back | white: least | change | back | chroma change | back |
|---|---|---|---|---|---|---|---|---|
| grey | 0 | +79 | 0.13 | 0 | −107 | 0.00 | 0 | – |
| cividis | 19 | +71 | 0.02 | 32 | −63 | 0.02 | +51 | 0.31 |
| plasma | 32 | +62 | 0.00 | 34 | −61 | 0.02 | +12 | 0.43 |
| inferno | 14 | +79 | 0.00 | 21 | −85 | 0.00 | +44 | 0.33 |
| OrRd | 37 | −54 | 0.00 | 5 | +82 | 0.00 | +55 | 0.21 |
| coolwarm | 41 | +8 | 0.44 | 11 | +3 | 0.49 | 0 | 0.50 |
| `mono` | 4 | +79 | 0.12 | 0 | −107 | 0.00 | 0 | 0.50 |
| `heatA-n` | 21 | +66 | 0.09 | 29 | −63 | 0.10 | +37 | 0.39 |
| `heatA-s` | 19 | +66 | 0.10 | 29 | −63 | 0.08 | +29 | 0.41 |
| `heatA-mids` | 17 | +61 | 0.14 | 27 | −59 | 0.12 | +25 | 0.43 |
| `heatP-n` | 26 | +70 | 0.08 | 34 | −67 | 0.05 | +38 | 0.40 |
| `warm-n` | 46 | +21 | 0.30 | 15 | −16 | 0.43 | −19 | 0.45 |
| `heatB-n` | 9 | −75 | 0.09 | 13 | +91 | 0.00 | −2 | 0.49 |
| path10 | 32 | −2 | 0.50 | 20 | −12 | 0.46 | −44 | 0.44 |

A map of rising lightness draws away from a dark background and toward a
white one. On a dark surround, then, light-is-more, opaque-is-more and the
warmth of design A (dark and cool to light and warm) all agree, and maps of
design A (`heatA-n` and its neighbours) are the ones to use. On a white page the same maps run toward
the background, and the dark-is-more and opaque-is-more biases both favour
reading them backwards; a map of design B (`heatB-n` as stored, light and
cool to dark and warm) draws away from white with no part running back.
The background can therefore decide between the designs. No new map is
needed for it, and no trial has shown that readers follow the cue.

The share running back on the dark background, about 0.1 for the maps that
begin near black, comes from a first colour darker than the background.
`mono` and grey pass through the background colour itself (least
difference 0 to 4). The maps of the heat family begin with a blue that
differs from the dark grey by 17 to 26.

Maps of warmth alone have no monotone contrast against either background,
since their ends are both colourful and their middle is light.

### 7.3 Chroma

If saturated-is-more holds (Schoenlein et al. 2026), chroma is a third
cue. No map above has monotone chroma. Those of the heat family are
colourful at both ends and grey in the middle, so that their chroma runs
back by 0.4 of its variation, as that of cividis does by 0.3. A map whose
lightness, warmth and chroma all rise must leave a neutral colour for a
colourful warm one. Since the heat index of every neutral colour is −0.5,
such a map has no cool colours: it is a single-hue ramp such as OrRd, 97
(84) long, whose chroma still runs back by 0.21 at its dark end. Chroma as
a cue therefore restricts a map to the length of the single-hue schemes,
and was not built into a construction.

### 7.4 Named sequences, and a cue for each observer

The sequence of a heated body has no net change of the heat index, since
it begins at black and ends at white; hot and afmhot of matplotlib measure
so. Maps of the heat family started from hot and inferno keep a rising
heat index in normal vision only by ending at yellow: they were 136 (98)
and 152 (121) long with changes of H of 0.6 and 1.1, and the second is a
muddy sequence of maroon, brown, olive and yellow-green. They are dominated
by the maps started from cividis and plasma.

A map may give each observer a different cue. `heatA-n` and `heatA-s` give
warmth and lightness to normal vision and lightness to the others.
`heatA-pds` gives warmth to three observers. `warm` gives warmth to all
four and lightness to none. The maps of Section 6 give order to normal
vision and uniformity to the others. These are the combinations that the
conditions of Section 3.2 allow, and each is represented in Section 8.

## 8. The maps

The table gives, for each map: the length L in normal vision and its least
value over the observers; the effective length L_e at a tolerance of 5, in
normal vision and its least value; the locating tolerance in normal vision
and its least value; the greatest share of L* running back and the
greatest order scale of L* over the observers; the share of the heat index
running back, for normal vision, for the worse of the protan and deutan
observers, and for the tritan observer; the change of H in normal vision
and its least value over the observers, which for every map of the heat
family is that of the tritan observer; the light share in normal vision;
and the worst ratio p95/p5 of speeds. A dash marks a heat index that does
not vary, and a circle one whose net change is less than 0.25. The table is
printed by `tools/order_maps.py table`.

| Map | L normal | L least | Le normal | Le least | δ0 normal | δ0 least | L* back | L* scale | H back normal | H back p, d | H back tritan | ΔH normal | ΔH least | light share | p95/p5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| grey | 107 | 107 | 102 | 102 | none | none | 0.00 | 0.00 | – | – | – | +0.00 | +0.00 | 1.00 | 1.63 |
| cividis | 106 | 98 | 103 | 95 | none | none | 0.00 | 0.00 | 0.07 | 0.08 | 0.20 | +1.97 | +0.76 | 0.81 | 1.38 |
| plasma | 138 | 117 | 136 | 90 | none | none | 0.00 | 0.00 | 0.13 | 0.10 | 0.39 | +1.96 | +0.76 | 0.62 | 4.06 |
| coolwarm | 145 | 135 | 134 | 121 | 51.3 | 42.6 | 0.50 | 0.95 | 0.03 | 0.13 | 0.06 | +2.51 | +1.24 | 0.75 | 2.28 |
| bwr | 152 | 149 | 125 | 121 | 9.8 | 8.4 | 0.48 | 0.89 | 0.00 | 0.06 | 0.02 | +3.75 | +1.96 | 0.76 | 5.50 |
| `mono` | 201 | 166 | 185 | 138 | none | none | 0.00 | 0.00 | ∘ | ∘ | ∘ | +0.00 | +0.00 | 0.53 | 1.88 |
| `loc20` | 253 | 201 | 240 | 159 | 19.6 | 18.9 | 0.00 | 0.00 | ∘ | ∘ | ∘ | +0.03 | −0.08 | 0.41 | 1.87 |
| `loc10` | 330 | 270 | 310 | 214 | 9.9 | 7.2 | 0.01 | 0.00 | ∘ | ∘ | ∘ | +0.13 | +0.00 | 0.32 | 1.89 |
| `heatA` | 94 | 89 | 93 | 87 | none | none | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | +1.08 | +0.79 | 0.88 | 1.58 |
| `heatA-n` | 147 | 114 | 107 | 92 | none | none | 0.00 | 0.00 | 0.00 | 0.13 | 0.28 | +1.96 | +0.79 | 0.58 | 1.85 |
| `heatA-n2` | 165 | 133 | 122 | 104 | none | none | 0.01 | 0.02 | 0.00 | 0.19 | 0.34 | +1.94 | +0.59 | 0.58 | 1.79 |
| `heatA-mid` | 152 | 116 | 112 | 93 | none | none | 0.02 | 0.03 | 0.00 | 0.11 | 0.26 | +2.14 | +0.90 | 0.53 | 1.88 |
| `heatA-pd` | 157 | 132 | 128 | 113 | none | none | 0.03 | 0.07 | 0.00 | 0.01 | 0.36 | +1.93 | +0.59 | 0.61 | 1.81 |
| `heatP-n` | 162 | 137 | 146 | 123 | none | none | 0.02 | 0.12 | 0.00 | 0.19 | 0.43 | +1.99 | +0.58 | 0.60 | 1.87 |
| `heatA-s` | 145 | 121 | 140 | 105 | none | none | 0.01 | 0.00 | 0.00 | 0.07 | 0.31 | +2.03 | +0.73 | 0.60 | 1.85 |
| `heatA-mids` | 141 | 118 | 139 | 102 | none | none | 0.03 | 0.08 | 0.00 | 0.07 | 0.31 | +1.87 | +0.67 | 0.57 | 1.80 |
| `heatA-pds` | 149 | 125 | 147 | 112 | none | none | 0.02 | 0.06 | 0.00 | 0.00 | 0.35 | +1.93 | +0.62 | 0.62 | 1.86 |
| `heatA-u` | 175 | 141 | 131 | 101 | none | 1.0 | 0.04 | 0.03 | 0.00 | 0.17 | 0.36 | +1.92 | +0.64 | 0.53 | 1.86 |
| `mono-u` | 230 | 179 | 204 | 142 | none | 0.5 | 0.00 | 0.00 | ∘ | ∘ | ∘ | +0.01 | +0.01 | 0.46 | 1.88 |
| `loc20-u` | 460 | 367 | 414 | 151 | 14.9 | 0.1 | 0.09 | 0.11 | ∘ | ∘ | ∘ | +0.05 | +0.04 | 0.23 | 1.91 |
| `wave-u` | 520 | 424 | 437 | 110 | 8.8 | 0.1 | 0.30 | 0.17 | ∘ | ∘ | 0.49 | +0.09 | −0.17 | 0.47 | 1.80 |
| `warm-n` | 135 | 127 | 126 | 116 | none | none | 0.49 | 0.98 | 0.00 | 0.07 | 0.02 | +3.67 | +2.03 | 0.65 | 1.85 |
| `warm` | 131 | 121 | 124 | 114 | none | none | 0.49 | 0.85 | 0.00 | 0.01 | 0.00 | +3.58 | +2.19 | 0.67 | 1.79 |
| `warm-band` | 116 | 95 | 92 | 73 | none | none | 0.48 | 0.97 | 0.00 | 0.02 | 0.00 | +3.46 | +1.88 | 0.53 | 1.85 |
| `warm20-n` | 252 | 197 | 193 | 164 | 27.8 | 20.3 | 0.49 | 0.97 | 0.00 | 0.37 | 0.19 | +2.51 | +1.32 | 0.60 | 1.83 |
| path10 | 302 | 273 | 268 | 70 | 9.7 | 2.3 | 0.49 | 0.98 | 0.34 | 0.40 | 0.38 | +1.81 | +1.23 | 0.66 | 1.25 |

The maps of the earlier note are unchanged. The new maps are stored with
them in `docs/data/absolute_maps.json`, built by
`tools/absolute_maps.py build` (about a minute for the fifteen, in
parallel). They are not shipped in cmapkit.hdrmaps;
`tools/absolute_maps.py` gives their tables by name (`table_of`).

By effective length for the worst observer, some of the maps whose
conditions hold for every observer rank as follows: `loc10` 214,
`warm20-n` 164, `loc20` 159, `mono` 138, `heatP-n` 123, `warm-n` 116,
`warm` 114, `heatA-pds` 112, `heatA-s` 105, cividis 95 and `heatA-n` 92.
The maps ordered for normal vision alone are far longer in normal vision
and fall to 101 to 151 for the worst observer.

## 9. A tool for blind comparison

`tools/blind_compare.py` replaces the randomised comparison previously made
by hand. It is given images, or directories of images, and the names
of candidate maps: any map that the viewer knows, of cmapkit, experimental
or of matplotlib. Each trial shows one image through two maps, side by
side and without names. The image is drawn at random, the pair of maps is
drawn at random from the pairs shown least often so far, and the sides are
drawn at random. The observer chooses the left image, the right image or
neither, with the keys or the buttons. Each choice is added at once to a
file of comma-separated values (CSV), with the time, the image, the map on
each side, the choice, the map chosen and the map rejected, the time taken,
the scaling, and the region if one was cut out. The last choice can be
taken back.

```
python tools/blind_compare.py IMAGES --candidates heatA-n,heatA-s --crop 700 --log pair.csv
python tools/blind_compare.py IMAGES --candidates cividis,heatA-n,heatA-s,heatA-pds,heatP-n --crop 700 --log five.csv
python tools/blind_compare.py --tally --log five.csv
```

The tally is shown at the end of a session, and gives for each map its
wins, losses and trials without preference, the share of wins among the
decided trials with its Wilson interval at 95 per cent, and its strength
in the model of Bradley and Terry (1952), in which map i is preferred to
map j with probability $p_i / (p_i + p_j)$. The strengths are fitted by
the iteration of Zermelo (1929), as given by Hunter (2004). A trial
without preference counts as half a win for each map, and each map is
given one imagined trial, half won, against a map of strength 1, so that a
map that has won every trial has a finite strength. The tally also gives
the count of each pair and the share of choices of the left image, which
shows a bias of side.

Few trials say little, and the tally says how little. Beside the ratio of
the greatest strength to the least it gives the median and the 90th
percentile of that ratio over simulated sessions with the same pairs in
which every choice is the toss of a coin. For sixty trials among five
maps, six of each pair, those are 2.2 and 3.7; a session whose ratio lies
below them shows no preference. Six trials of one pair are significant at
5 per cent (two-sided) only if all six agree. A question between two maps
is better put in a session with those two alone: of 40 decided trials 27
for one map are significant, and of 60 trials 39, and a true preference
of three to one is then detected nine times in ten.

Four further cautions apply. The comparison is blind as to labels only:
an observer who knows the maps may recognise them, and the tally is
withheld during a session because it would name the pair just seen. An
image fitted to the window is resampled after the map is applied, which
averages neighbouring colours and removes the fine alternation of a zigzag
map; a region shown pixel for pixel (`--crop`) avoids this. The intervals
treat the trials as independent, which trials on the same few images are
not, and are not corrected for the number of maps. And a preference is
not a measure of accuracy: a map may please and mislead. The tool records
which map an observer would rather look at.

## 10. Limitations

The limitations of the earlier note, Section 7, apply in full. The
following are added or sharpened.

- Length rewards turns. The construction maximises the step of a polyline
  and allows turns of 90°, and the optimiser zigzags where it can. Every
  length in the earlier note and in this one that comes from
  `readable.lengthen` with the default turn includes this gain, which is
  large for the heat family (a quarter of the length of `heatA-n`) and
  small for `mono` and the `loc` maps (under a tenth at a tolerance of 5).
  The effective length removes it, at the price of a tolerance that must
  be chosen and of resting on the model of reading of the earlier note,
  which is conjecture. Below the chord over two steps, 5.4, the zigzag of
  `heatA-n` begins to count (Section 5.1). A limit on the turn is the direct
  remedy, and 30° was chosen without study.
- Warmth as a cue to magnitude has no experimental support (Section 2).
  Every result on the heat index here is a result about the equation of Ou
  et al., equation (10) of Section 8 of the earlier note, and says nothing
  of readers.
- A monotone heat index is specific to the hue of 50° in that equation,
  which was fitted to twenty colours. With the axis at 30° in its place,
  the heat index of `heatA-n`, `heatA-s`, `heatA-pds` and `heatP-n` in
  normal vision runs back by 0.26 to 0.39 of its variation, where that of
  cividis runs back by 0.07 at any axis from 30° to 70°; at 40° the
  figures are 0.09 to 0.18. At 60° and 70° the built maps stay within
  0.09. The construction fits the maps to the equation as given, and they
  are less monotone than cividis under a modest change of it.
- The heat index of a simulated observer is computed from the simulated
  colour clipped to the sRGB gamut, while the colour differences are
  computed without the clip. A quarter to two fifths of the points of
  these maps have tritan colours outside the gamut. A separate check, not
  repeated by the tools, found the tritan change of H of
  `heatA-n` to be 0.79 with the clip and 1.24 without it, with 0.28 and
  0.18 of it running back. The tritan figures of this note, and the least
  change of H in Section 8, are in part products of the clip.
- The simulation of tritan vision is the weakest of the three. The
  documentation of a widely used implementation of Machado et al. (2009)
  describes the tritan case as an approximation not meant to model
  tritanopia; we have not checked this against the paper.
- A trial that fails shows a failure of the method from one start. The
  statements that the tritan observer could not be added near `heatA-n`
  and that a map of two scales could not be built for every observer are
  of this kind.
- The heat index is used for simulated colour-deficient observers on the
  assumption that warmth depends on appearance alone, and that the
  simulation of Machado et al. (2009) at full severity gives the
  appearance. Sato and Inoue (2016) suggest that dichromats weigh lightness
  in judging warmth. The failure to add the tritan observer near
  `heatA-n` rests on the simulated tritan colours of a blue and a yellow,
  and has no other support.
- The measures reward the wrong thing in a map of nearly constant
  lightness. Length and reading error count chromatic difference as much
  as lightness at every spatial scale, and so cannot show the loss of fine
  detail that the literature reports.
- The order scale has an allowance, as the locating tolerance has. With an
  allowance of 0.04 in H, coolwarm has an order scale of warmth of 0.19 in
  normal vision although only 0.03 of its warmth runs back: a shallow dip
  over a long stretch counts in full.
- The light and heat shares are comparative. The factor 50 is not a
  measured equivalence between a unit of H and a colour difference.
- The results are local optima. The stored `heatA-n` was itself found to
  be short of its optimum by a tenth. Lengths from different starts under
  the same settings differ by up to a quarter (123 to 157 for the settings
  of `heatA-pd`), and the comparisons of Section 5.2 between settings,
  which are mostly a few per cent, are within that spread unless made from
  the same start. No upper bound is given for a map of warmth alone.
- The distance-monotone property of the heat family depends on the weight
  of lightness, as that of `mono` does. With the standard weight of 1.0 in
  place of 0.77 the least locating tolerance is 8.2 for `heatA-n`, 5.6 for
  `heatA-n2`, 8.8 for `heatA-mid`, 7.9 for `heatA-pd`, 13.6 for `heatP-n`,
  and 12, 21 and 42 for `heatA-s`, `heatA-mids` and `heatA-pds`. The maps
  of warmth alone with free lightness remain distance-monotone.
- A condition of order dropped for an observer is not replaced by a
  separation, as the shipped maps have. `loc20-u` and `wave-u` therefore
  let parts of the map come within 3 and 0 of each other for the protan
  observer. A construction with a least separation for those observers
  would cost length that was not measured.
- The preference that motivates Section 5 is that of the owner of the
  project, on the owner's own images and display, between two maps already
  known. The proposals of Section 11 are for the owner to test, and are not
  recommendations.
- The new maps have been judged by eye only in the figures of this note,
  rendered from tables and not seen on a calibrated display or by a
  colour-deficient observer.

## 11. What to examine first

1. Section 5.1 and its table. If the argument about turns is accepted, the
   lengths of the heat family in the earlier note overstate what those
   maps do for reading at a tolerance of 5 or more, and the default turn
   of `readable.lengthen` should be lowered before more maps are built.
2. `heatA-n` beside `heatA-s` on real images, pixel for pixel. The two are
   equally long and close in hue; one zigzags, with an effective length of
   107, and the other is smooth, with 140. A preference for the first
   would say that the fine banding itself pleases. A preference for the
   second, or none, would say that the earlier preference over cividis
   came from the greater colour difference between close values, which
   both have, or from the hues.
3. `heatA-pds`, which adds warmth for the protan and deutan observers to a
   smooth map at no loss by the measures, and the trials on which
   observers limit the heat family (Section 5.3).
4. `loc20-u` on an image with fine structure, beside `loc20` and path10.
   It is the one map here that is much longer than its predecessor. The
   judgement to be made is whether second places for the protan and deutan
   observers are acceptable in exchange.
5. Section 4.3 and `warm-n` on an image. The claim that a map of warmth
   alone reads wrongly across its middle is an expectation from the
   literature and has not been measured.

For blind comparison we propose two sessions (Section 9). The first puts
the question of item 2 with two maps alone, `heatA-n` and `heatA-s`, in
40 to 60 trials on regions shown pixel for pixel. The second ranks five
maps: cividis and `heatA-n` as references, with

- `heatA-s`, smooth: 145 (121), effective length 140 (105) against 107
  (92) for `heatA-n`;
- `heatA-pds`, smooth, with warmth for the protan and deutan observers:
  149 (125), effective length 147 (112);
- `heatP-n`, from plasma, smooth and vivid: 162 (137), effective length
  146 (123).

Five maps make ten pairs. Sixty trials show each pair six times, which
ranks the maps coarsely and settles no single pair; a hundred and fifty
would show each pair fifteen times. A later session might set `heatA-n2`
and `heatA-mids` (more zigzag, and ends clear of black and white) and
`mono`, `warm-n` and `loc20-u` against the winner.

## 12. Open questions

1. Is warmth read as magnitude at all, and in which direction, when
   lightness is held constant or opposed to it? `warm-band` and its
   reverse, shown without a legend in the manner of Schloss et al. (2019),
   would answer this for normal observers.
2. What do tritan observers, and protan and deutan observers, see as warm
   in these maps? The trials of Section 5 on which observer limits the
   heat family cannot be trusted until this is known.
3. Is there a map of warmth alone much longer than 135? A start that winds
   in lightness between blue and red and meets the conditions was not
   found.
4. Does a wave of lightness on a trend, as in `wave-u`, help a reader see
   structure, and can the reader still judge which of two distant values
   is the greater? What order scale is tolerable?
5. Can the conditions of order be replaced, for the colour-deficient
   observers, by a least separation between distant parts of the map, and
   what does that cost `loc20-u`?
6. Does the preference for `heatA-n` over cividis hold for other observers
   and images, does it follow the zigzag or the hues, and does it go with
   any gain in accuracy?
7. What limit on the turn, or what other condition, makes the length that
   the construction maximises equal to the length that serves a reader?
   Maximising the effective length directly is one candidate.

## 13. Use

```python
from cmapkit.hdrmaps import readable

r = readable.readability(lut, (5.0,))
r["normal"]["effective"][5.0]             # effective length at a tolerance of 5
c = readable.order_cues(lut)["protan"]    # dL, L_back, L_scale, dH, H_back, H_scale
readable.shares(lut)["normal"]            # light, least_light, heat, least_heat
readable.contrast_cue(lut, [0.15, 0.15, 0.15])["normal"]   # change, back, low

# Warmth alone for normal vision, with J' between 55 and 65.
x, info = readable.lengthen(x0, rise=None, warmth=0.01, warm_kinds=("normal",),
                            j_range=(55, 65), band=0.3, least_step=0.7)
# Warmth for three observers, lightness for all, turns of at most 30 degrees
# (heatA-pds).
x, info = readable.lengthen(x0, rise=0.05, band=0.3, least_step=0.7, turn=30.0,
                            warmth=dict(normal=0.01, protan=0.0025, deutan=0.0025))
# Order for normal vision alone; lightness rising over every four steps.
x, info = readable.lengthen(x0, tolerance=10.0, rise=0.1, span=4, band=0.3, least_step=0.7,
                            order_kinds=("normal",))
```

`tools/order_maps.py` repeats the trials (`trials`), prints them (`show`),
prints the tables of Sections 5.1, 7.2 and 8 (`turns`, `cues`, `table`) and
draws the figures. The module is exploratory and its interface may change.

## References

- Bradley, R. A., and Terry, M. E. (1952). Rank analysis of incomplete
  block designs: I. The method of paired comparisons. Biometrika 39,
  324–345. (Not seen; the model is standard.)
- Bujack, R., Turton, T. L., Samsel, F., Ware, C., Rogers, D. H., and
  Ahrens, J. (2018). The good, the bad, and the ugly: a theoretical
  framework for the assessment of continuous colormaps. IEEE Transactions on
  Visualization and Computer Graphics 24(1), 923–933. (Not seen; cited
  through Nardini et al. 2021.)
- Cuff, D. J. (1973). Colour on temperature maps. The Cartographic Journal
  10(1), 17–21. (Abstract seen.)
- Hunter, D. R. (2004). MM algorithms for generalized Bradley-Terry models.
  The Annals of Statistics 32(1), 384–406. (Not seen for this note.)
- Kovesi, P. (2015). Good colour maps: how to design them. arXiv:1509.03700.
- Levkowitz, H., and Herman, G. T. (1992). Color scales for image data.
  IEEE Computer Graphics and Applications 12(1), 72–80. (Abstract seen.)
- Lombeyda, S. V., and Desbrun, M. (2003). Interactive extraction of
  high-frequency aesthetically-coherent colormaps. Technical report, Center
  for Advanced Computing Research, California Institute of Technology.
  (Abstract seen.)
- Machado, G. M., Oliveira, M. M., and Fernandes, L. A. F. (2009). A
  physiologically-based model for simulation of color vision deficiency.
  IEEE Transactions on Visualization and Computer Graphics 15(6), 1291–1298.
- Moreland, K. (2009). Diverging color maps for scientific visualization.
  Advances in Visual Computing (ISVC 2009), Lecture Notes in Computer
  Science 5876, 92–103.
- Mullen, K. T. (1985). The contrast sensitivity of human colour vision to
  red-green and blue-yellow chromatic gratings. Journal of Physiology 359,
  381–400. (Abstract seen.)
- Nardini, P., Chen, M., Böttinger, M., Scheuermann, G., and Bujack, R.
  (2021). Computer Graphics Forum 40(3), 361–373 (title not recorded).
- Ou, L.-C., Luo, M. R., Woodcock, A., and Wright, A. (2004a). A study of
  colour emotion and colour preference. Part I: colour emotions for single
  colours. Color Research and Application 29(3), 232–240. (Abstract seen.)
- Ou, L.-C., Luo, M. R., Woodcock, A., and Wright, A. (2004b). A study of
  colour emotion and colour preference. Part III: colour preference
  modeling. Color Research and Application 29(5), 381–389.
- Rote, G. (1994). Curves with increasing chords. Mathematical Proceedings
  of the Cambridge Philosophical Society 115(1), 1–12.
- Sato, K., and Inoue, T. (2016). Perception of color emotions for single
  colors in red-green defective observers. PeerJ 4, e2751.
- Schloss, K. B., Gramazio, C. C., Silverman, A. T., Parker, M. L., and
  Wang, A. S. (2019). Mapping color to meaning in colormap data
  visualizations. IEEE Transactions on Visualization and Computer Graphics
  25(1), 810–819.
- Schoenlein, M. A., Sidibe, M., and Schloss, K. B. (2026). Understanding
  the opaque-is-more bias and saturated-is-more bias for colormap data
  visualizations. Attention, Perception, and Psychophysics 88(3), article
  69.
- Sibrel, S. C., Rathore, R., Lessard, L., and Schloss, K. B. (2020). The
  relation between color and spatial structure for interpreting colormap
  data visualizations. Journal of Vision 20(12), 7.
- Soto, A., Schoenlein, M. A., and Schloss, K. B. (2023). More of what?
  Dissociating effects of conceptual and numeric mappings on interpreting
  colormap data visualizations. Cognitive Research: Principles and
  Implications 8, 38.
- Ware, C. (1988). Color sequences for univariate maps: theory, experiments
  and principles. IEEE Computer Graphics and Applications 8(5), 41–49.
- Zeller, S., and Rogers, D. (2020). Visualizing science: how color
  determines what we see. Eos 101.
- Zermelo, E. (1929). Die Berechnung der Turnier-Ergebnisse als ein
  Maximumproblem der Wahrscheinlichkeitsrechnung. Mathematische Zeitschrift
  29, 436–460. (Not seen; cited through Hunter 2004.)
