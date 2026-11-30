# Lengthened versions of common colour maps

Status: exploratory. The maps of this note are shipped in cmapkit.hdrmaps
as the family "neo". They use the construction and the measures of
[absolute-maps.md](absolute-maps.md) and [order-maps.md](order-maps.md),
referred to below as the earlier notes.
The author has compared them with their originals on images from the
author's own work and judged them improvements; no study of readers
supports them.

![Each common map above its neo version, as four colour bars in normal and simulated colour-deficient vision, beside its path in the plane of L* and the heat index](img/neo_maps.png)

## 1. Purpose

The earlier notes built long maps from helices and found that one of them,
`heatA-n`, which started from cividis, was preferred to cividis by one
observer in informal blind trials. Here the same construction is applied
to sixteen maps in common use, to give for each a map of the same
appearance and greater length. They are seven sequential maps (viridis,
cividis, plasma, magma, inferno and jet of matplotlib, and turbo; Sections
2 to 4), five diverging maps (coolwarm, bwr, RdBu, RdYlBu and PuOr) and
four light-to-dark maps (YlOrRd, OrRd, PuRd and RdPu; Section 5). The new
maps carry the prefix `neo-`.

Length is measured as in the earlier notes, as the length of the path of
the map in lightness-weighted CAM16-UCS. Up to a constant it is the number
of just-noticeable steps the map holds, and so the dynamic range of the map
in the sense that matters for reading an image. A path that zigzags gains
length without helping to read values more than a step or two apart
(order-maps.md, Section 5.1). The figure of merit used here is therefore
the effective length L_e at a tolerance of 5, the length of the straight
map with the same mean reading error.

## 2. Construction

Each map starts as the curve of its original, resampled to 40 points at
equal steps of colour difference. `readable.lengthen` lengthens it under
the conditions of the readable maps of absolute-maps.md. For normal vision
and for the simulated protan, deutan and tritan observers, the map is
distance-monotone (its colours grow steadily more different from any one
of its colours in both directions along it) and rises in lightness. Its
steps are equal in normal vision and within a band of ±30 per cent for the
other observers. In a second stage the curve is resampled to 60 points and
lengthened again with the turn at each point limited to 30°, which removes
the zigzag that the first stage produces. The two stages give longer maps
than the second alone for viridis and cividis (by 9 and 20 per cent), and
maps of about the same length for plasma, magma and inferno. The construction is
local: it moves the curve of the original to the nearest longer curve that
meets the conditions, and so keeps the hues of the original in their
order.

No warmth condition is applied. In trials with the heat index (the measure
of warmth used in order-maps.md) required to rise for normal vision, as in
`heatA-n`, the maps were shorter in every case (by 1 to 24 per cent), and
magma and inferno lost the fall of the heat index from red to pale yellow
that gives them their appearance.

turbo and jet rise and then fall in lightness and are not
distance-monotone. Their neo versions keep that form. The lightness is left
free, and the map is made locatable to a tolerance of 20, which means that
no two places of the map further apart than 20 have colours closer than 20
(absolute-maps.md, Section 3). turbo and jet meet this in normal vision
(32 and 51) but not for the colour-deficient observers (4.9 and 0.5). The
distance-monotone version of turbo did not meet the conditions.

## 3. Results

Table 1 gives, for each map and its neo version, the length L and the
effective length L_e in normal vision and for the observer who sees each
least, the gain in the least effective length, the spread of the step
(the ratio of the 95th to the 5th percentile of the colour difference per
unit of data, the worst over the observers), the range of J' (the
lightness of CAM16-UCS) in normal vision, and the least locating tolerance
δ0 ("none" for a distance-monotone map).

Table 1. The seven sequential maps and their neo versions.

| Map | L normal | L least | Le normal | Le least | Gain in Le least | p95/p5 | J' range | δ0 least |
|---|---|---|---|---|---|---|---|---|
| viridis | 132 | 108 | 131 | 100 |  | 2.71 | 30 to 93 | none |
| neo-viridis | 163 | 143 | 158 | 123 | +23% | 1.87 | 20 to 98 | none |
| cividis | 106 | 98 | 103 | 95 |  | 1.38 | 28 to 93 | none |
| neo-cividis | 151 | 136 | 145 | 116 | +22% | 1.81 | 22 to 97 | none |
| plasma | 138 | 117 | 136 | 90 |  | 4.06 | 30 to 95 | none |
| neo-plasma | 156 | 137 | 153 | 122 | +36% | 1.86 | 23 to 96 | none |
| magma | 154 | 140 | 152 | 123 |  | 2.44 | 18 to 98 | none |
| neo-magma | 180 | 155 | 178 | 138 | +12% | 1.86 | 18 to 98 | none |
| inferno | 162 | 146 | 160 | 130 |  | 2.60 | 18 to 98 | 40.9 |
| neo-inferno | 175 | 150 | 173 | 136 | +5% | 1.86 | 18 to 99 | none |
| turbo | 252 | 202 | 212 | 101 |  | 11.83 | 27 to 92 | 4.9 |
| neo-turbo | 279 | 233 | 275 | 210 | +109% | 1.84 | 19 to 95 | 19.9 |
| jet | 262 | 223 | 197 | 132 |  | 6.47 | 28 to 96 | 0.5 |
| neo-jet | 304 | 260 | 300 | 238 | +80% | 1.86 | 21 to 97 | 20.0 |

Each of the seven neo maps is longer than its original in normal vision and
for every observer, by 8 to 52 per cent in L_e for normal vision and by 5
to 109 per cent for the observer who sees it least. neo-cividis, with
effective lengths of 145 in normal vision and 116 for the least observer,
is close to `heatA-s` (140 and 105), its counterpart with the warmth
condition, and longer for every observer. The steps of the neo maps are
also more even for the colour-deficient observers. Their spread is near the
bound of 1.86 that the band of ±30 per cent allows, where plasma reaches
4.06, jet 6.47 and turbo 11.83. cividis is the exception: it was designed
to appear nearly the same to normal and deutan observers (Nuñez et al.
2018), and its spread rises from 1.38 to 1.81.

Part of the gain of viridis, cividis and plasma comes from a wider range of
lightness: their originals stop short of black and white, and the neo
versions extend the range by 8 to 15 units of J'. Lengthened with the
range of J' held to that of the original (the setting `j_range` of
`lengthen`), the three reach effective lengths of 142, 139 and 145 in
normal vision (108, 111 and 112 for the least observer), so that about
half of the gain of viridis and most of that of cividis and plasma come
from the path and not from the range. magma and
inferno already span the range and gain by the path alone.

## 4. Appearance

The neo maps keep the sequence of hues of their originals (the figure at
the head of this note, and docs/img/neo_maps_ripple.png, a ramp with a
ripple through each map). The added length appears as changes of chroma
and small departures of hue along the way: neo-viridis passes through a
saturated teal and a yellow-green, neo-cividis through a neutral grey and a
pale orange, neo-plasma and neo-magma through a greyer mauve before a
brighter rose. The dark ends of neo-viridis, neo-cividis and neo-plasma
are darker, and their light ends lighter, than those of the originals.
neo-turbo is darker at both ends, and its middle passes through a pale
cyan and a pale yellow-green where turbo is a saturated green. The
colour-deficient observers see much the same sequence in the two maps, but
in turbo two distant parts of the map come within 4.9 of each other for
them, and in neo-turbo no closer than 19.9.

turbo was designed as a smoother jet with the same sequence of hues
(Mikhailov 2019), but the two neo versions do not coincide, because the
construction moves each map only to the nearest longer curve that meets the
conditions. The mean colour difference between corresponding places of
neo-jet and neo-turbo is 12.9 (the greatest 16.5), against 14.5 between jet
and turbo. neo-jet is the longer, with effective lengths of 300 in normal
vision and 238 for the least observer, against 275 and 210. It differs from
neo-turbo in a violet at the blue end, a greyer teal and a paler middle in
place of the saturated green, and an end of dark crimson near black where
neo-turbo ends in a lighter red. jet itself, with steps that vary sixfold
for the colour-deficient observers and two places that they see as the
same colour (δ0 of 0.5), gains the most of the seven in normal vision (52
per cent); for the least observer turbo gains more (109 against 80 per
cent).

## 5. Diverging and light-to-dark maps

### 5.1 Construction

A diverging map rises in lightness from one end to a light middle and falls
to the other end, with a cool hue on one side and a warm one on the other.
Its two ends have similar lightness, and no such map is distance-monotone
for every observer. Built to be distance-monotone, the neo versions were
shorter than their originals (101 to 138 against 145 to 196 in normal
vision). They are therefore made locatable to a tolerance of 20, as
neo-turbo is. For the worst observer, RdBu (20.3) barely meets this
tolerance and bwr (8.4) misses it, while coolwarm (42.6), RdYlBu (33.4) and
PuOr (23.8) exceed it. The lightness is made to rise up to the place of its
peak in the original, measured at equal steps of colour difference in
normal vision, and to fall after it (the setting `peak` of `lengthen`). It
is also held within the range of J' of the original (`j_range`). Without
that range the maps were a further 9 to 44 per cent longer in effective
length, but their ends became nearly black and their middles gained yellow
and cyan, so that neo-coolwarm, for example, looked more like a rainbow
than like coolwarm.

The light-to-dark maps are the sequential maps of Brewer's ColorBrewer
(Harrower and Brewer 2003) whose light end is pale and whose dark end is a
deep red or purple, so that on a white background the darker and the
warmer colour both stand for the higher value. Each is built from the
reversed original, rising in lightness, under the conditions of Section 2
with the range of J' of the original held, and is stored reversed. Without
the range held they were a further 2 to 24 per cent longer, with dark ends
near black.

### 5.2 Results

Table 2. The diverging and light-to-dark maps and their neo versions, with
the measures of Table 1.

| Map | L normal | L least | Le normal | Le least | Gain in Le least | p95/p5 | J' range | δ0 least |
|---|---|---|---|---|---|---|---|---|
| coolwarm | 145 | 135 | 134 | 121 |  | 2.28 | 49 to 91 | 42.6 |
| neo-coolwarm | 221 | 168 | 218 | 147 | +21% | 1.86 | 49 to 91 | 19.0 |
| bwr | 152 | 149 | 125 | 121 |  | 5.50 | 45 to 100 | 8.4 |
| neo-bwr | 225 | 189 | 221 | 168 | +38% | 1.84 | 45 to 99 | 19.9 |
| RdBu | 196 | 184 | 172 | 156 |  | 3.26 | 32 to 98 | 20.3 |
| neo-RdBu | 274 | 231 | 270 | 208 | +33% | 1.85 | 32 to 98 | 20.0 |
| RdYlBu | 186 | 169 | 162 | 143 |  | 2.84 | 40 to 99 | 33.4 |
| neo-RdYlBu | 260 | 213 | 256 | 189 | +32% | 1.85 | 40 to 99 | 25.1 |
| PuOr | 188 | 183 | 171 | 162 |  | 3.00 | 25 to 98 | 23.8 |
| neo-PuOr | 296 | 243 | 292 | 215 | +33% | 1.85 | 25 to 98 | 20.0 |
| YlOrRd | 104 | 85 | 89 | 73 |  | 2.85 | 39 to 99 | none |
| neo-YlOrRd | 134 | 106 | 130 | 90 | +23% | 1.86 | 39 to 99 | none |
| OrRd | 97 | 84 | 85 | 73 |  | 2.60 | 38 to 98 | none |
| neo-OrRd | 128 | 108 | 123 | 93 | +28% | 1.86 | 38 to 98 | none |
| PuRd | 109 | 97 | 97 | 82 |  | 3.26 | 34 to 98 | none |
| neo-PuRd | 141 | 112 | 137 | 97 | +18% | 1.86 | 34 to 97 | none |
| RdPu | 111 | 96 | 100 | 80 |  | 2.99 | 32 to 98 | none |
| neo-RdPu | 146 | 127 | 142 | 111 | +39% | 1.85 | 32 to 98 | none |

The neo diverging maps are 1.6 to 1.8 times as long as their originals in
effective length in normal vision, and 21 to 38 per cent longer for the
observer who sees each least. The light-to-dark maps gain 41 to 46 per cent
in normal vision and 18 to 39 per cent for the least observer. As for the
sequential maps, the steps become nearly even for every observer. The
price, for coolwarm, RdYlBu and PuOr, and slightly for RdBu, is a smaller
locating tolerance than the original's.

### 5.3 Appearance

The neo diverging maps keep the hues of the ends and the light middle of
their originals (docs/img/neo_maps_diverging.png). The added length is
taken mostly near the middle, where the light neutral of the original is
replaced by pale tints: neo-coolwarm and neo-bwr pass through a pale cyan
and a pale yellow, neo-RdBu through a pale orange and a teal, neo-PuOr
through a pale yellow and a lavender. For the protan and deutan observers
the two halves are olive and blue in both the originals and the neo maps.

The neo light-to-dark maps keep the hues of their originals
(docs/img/neo_maps_light.png), with a deeper red in neo-YlOrRd and
neo-OrRd and a brighter magenta in neo-PuRd and neo-RdPu. The light end
of neo-PuRd is tinted mint and that of neo-RdPu lime. neo-YlOrRd and
neo-OrRd differ by a mean colour difference of 6.0 between corresponding
places, about as much as their originals (6.7).

### 5.4 The maps of order-maps.md

For each map that order-maps.md built to show order by warmth, a neo map
of similar appearance matches its effective length within 2 or exceeds it,
and the maps of order-maps.md are no longer shipped. Table 3 pairs them.

Table 3. The maps of order-maps.md and the neo maps that replace them, with
the effective length in normal vision and for the least observer.

| Map of order-maps.md | Le normal | Le least | Neo map | Le normal | Le least |
|---|---|---|---|---|---|
| heatA-s, heatA-pds | 140, 147 | 105, 112 | neo-cividis | 145 | 116 |
| heatP-n | 146 | 123 | neo-plasma | 153 | 122 |
| warm | 124 | 114 | neo-bwr | 221 | 168 |
| warm-band | 92 | 73 | neo-coolwarm | 218 | 147 |
| warm20-n | 193 | 164 | neo-RdYlBu | 256 | 189 |
| heatB-n | 125 | 106 | neo-RdPu | 142 | 111 |
| heatB | 82 | 78 | neo-OrRd | 123 | 93 |

Two properties are lost. warm and warm-band were distance-monotone, where
neo-bwr and neo-coolwarm are locatable to 20; and heatB and heatA-pds held
the heat index rising for the colour-deficient observers, which no neo map
is required to do. Whether readers take the warmer colour as the higher
value has not been tested (order-maps.md, Section 12).

## 6. Limitations

The construction finds local optima, and other starts or settings may give
longer maps (the spread between starts in the earlier note was up to a
quarter). The peaks and ranges of lightness of Section 5 are taken from the
originals and were not varied. The measures rest on the simulated observers
of Machado et al. (2009), whose tritan model is the weakest. The effective
length assumes a matching tolerance of 5, whose realism is the first
unresolved question of order-maps.md. The neo maps have not been compared
with their originals in the blind trials of `tools/blind_compare.py`, the
test that would show whether they are preferred.

## 7. Use

The maps are built and stored in docs/data/absolute_maps.json, shipped in
cmapkit.hdrmaps by `tools/absolute_maps.py ship`, and appear in the viewer
`tools/compare_images.py` and in `tools/blind_compare.py` under their
names. In a program they are used as the other shipped maps are:

    import cmapkit.hdrmaps as hdr
    cmap = hdr.colormap("neo-cividis")
    rgb, details = hdr.render(image, "neo-cividis")

They are rebuilt by:

    python tools/absolute_maps.py build neo-viridis neo-cividis ...   # or every neo- recipe
    python tools/neo_maps.py table
    python tools/neo_maps.py figures
    python tools/blind_compare.py IMAGE_OR_DIR --candidates cividis,neo-cividis --crop 700 --log neo.csv

The build takes about ten minutes on 24 cores for the sixteen maps.

## References

Harrower, M. and Brewer, C. A. (2003). ColorBrewer.org: an online tool for
selecting colour schemes for maps. The Cartographic Journal 40(1), 27–37.

Machado, G. M., Oliveira, M. M. and Fernandes, L. A. F. (2009). A
physiologically-based model for simulation of color vision deficiency.
IEEE Transactions on Visualization and Computer Graphics 15(6), 1291–1298.

Mikhailov, A. (2019). Turbo, an improved rainbow colormap for
visualization. Google AI Blog, 20 August 2019.

Nuñez, J. R., Anderton, C. R. and Renslow, R. S. (2018). Optimizing
colormaps with consideration for color vision deficiency to enable accurate
interpretation of scientific data. PLoS ONE 13(7), e0199239.

Smith, N. and van der Walt, S. (2015). A better default colormap for
matplotlib. Talk at SciPy 2015, Austin.
