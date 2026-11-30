# Lengthened versions of common colour maps

Status: exploratory. The maps described here are shipped in
cmapkit.hdrmaps as the family "neo". They use the construction and the
measures of [absolute-maps.md](absolute-maps.md) and
[order-maps.md](order-maps.md), which are cited below as the earlier notes.
The author has compared them with their originals on images from the
author's own work and judged them improvements; no study of readers
supports them.

![Each common map above its neo version, as four colour bars in normal and simulated colour-deficient vision, beside its path in the plane of L* and the heat index](img/neo_maps.png)

## 1. Purpose

The earlier notes built long maps from helices and found that one of them,
`heatA-n`, which started from cividis, was preferred to cividis by one
observer in informal blind trials. This note applies the same construction
to seven maps in common use (viridis, cividis, plasma, magma, inferno
and jet of matplotlib, and turbo) to obtain for each a map of the same appearance and
greater length. The new maps are named by the prefix `neo-`.

Length is measured as in the earlier notes: the length of the path of the
map in lightness-weighted CAM16-UCS, which is the number of just-noticeable
steps the map holds, up to a constant. It is the dynamic range of the map in
the sense that matters for reading an image. Because a path that zigzags
gains length without helping the reading of values more than a step or two
apart (order-maps.md, Section 5.1), the effective length L_e at a tolerance
of 5, the length of the straight map with the same mean reading error, is
the figure of merit used here.

## 2. Construction

Each map is the curve of its original, resampled to 40 points at equal
steps of colour difference and lengthened by `readable.lengthen` under the
conditions of the readable maps of the earlier note: the map is
distance-monotone and rises in lightness for normal vision and for the
simulated protan, deutan and tritan observers, and its steps are equal in
normal vision and within the band of ±30 per cent for the other observers.
In a second stage the curve is resampled to 60 points and lengthened again
with the turn at each point limited to 30°, which removes the zigzag that
the first stage produces. The two stages give longer maps than the second
alone for viridis and cividis (by 9 and 20 per cent), and maps of about the
same length for the other three. The construction is local: it moves the curve
of the original to the nearest longer curve that meets the conditions, and
the hues of the original are kept in their order.

No warmth condition is applied. In trials with the heat index required to
rise for normal vision, as in `heatA-n`, the maps were shorter in every case
(by 1 to 24 per cent) and magma and inferno lost the fall of the heat index
from red to pale yellow that gives them their appearance.

turbo and jet rise and then fall in lightness and are not
distance-monotone. Their neo versions keep that form: the lightness is left
free and the map is made locatable to a tolerance of 20 (absolute-maps.md,
Section 3), as turbo and jet are in normal vision (32 and 51) but not for
the colour-deficient observers (4.9 and 0.5). The distance-monotone version
of turbo did not meet the conditions.

## 3. Results

Table 1 gives, for each map and its neo version, the length L and the
effective length L_e in normal vision and for the observer who sees each
least, the gain in the least effective length, the spread of the step
(the ratio of the 95th to the 5th percentile of the colour difference per
unit of data, the worst over the observers), the range of J' in normal
vision, and the least locating tolerance δ0 ("none" for a distance-monotone
map).

Table 1. The seven maps and their neo versions.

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

Every neo map is longer than its original in normal vision and for every
observer, by 8 to 52 per cent in L_e for normal vision and by 5 to 109 per
cent for the observer who sees it least. neo-cividis (145; 116) is close to
`heatA-s` (140; 105), its counterpart with the warmth condition, and longer
for every observer. The steps of the neo maps are also more even for the
colour-deficient observers: the spread is near the bound of 1.86 that the
band of ±30 per cent allows, where plasma reaches 4.06, jet 6.47 and turbo 11.83.
cividis is the exception: it was designed to appear nearly the same to
normal and deutan observers (Nuñez et al. 2018), and its spread rises from
1.38 to 1.81.

Part of the gain of viridis, cividis and plasma comes from a wider range of
lightness: their originals stop short of black and white, and the neo
versions extend the range by 10 to 16 units of J'. Lengthened with the
range of J' held to that of the original (the setting `j_range` of
`lengthen`), the three reach effective lengths of 142 (108), 139 (111) and
145 (112), so that about half of the gain of viridis and most of that of
cividis and plasma come from the path and not from the range. magma and
inferno already span the range and gain by the path alone.

## 4. Appearance

The neo maps keep the sequence of hues of their originals (the figure
above, and docs/img/neo_maps_ripple.png, a ramp with a ripple through each
map). The added length appears as changes of chroma and small departures of
hue along the way: neo-viridis passes through a saturated teal and a
yellow-green, neo-cividis through a neutral grey and a pale orange,
neo-plasma and neo-magma through a greyer mauve before a brighter rose. The
ends of viridis, cividis and plasma are darker and lighter than those of the
originals. neo-turbo is darker at both ends, and its middle passes through
a pale cyan and a pale yellow-green where turbo is a saturated green. The
colour-deficient observers see much the same sequence in the two maps, but
in turbo two distant parts of the map come within 4.9 of each other for
them, and in neo-turbo no closer than 19.9.

turbo was designed as a smoother jet with the same sequence of hues
(Mikhailov 2019), but the two neo versions do not coincide, because the
construction moves each map only to the nearest longer curve that meets the
conditions. The mean colour difference between corresponding places of
neo-jet and neo-turbo is 12.9 (the greatest 16.5), against 14.5 between jet
and turbo. neo-jet is the longer, 300 (238) in effective length against
275 (210). It differs from neo-turbo in a violet at the blue end, a
greyer teal and a paler middle in place of the saturated green, and an end
of dark crimson near black where neo-turbo ends in a lighter red. jet
itself, with steps that vary sixfold for the colour-deficient observers
and two places that they see as the same colour (δ0 of 0.5), gains the
most of the seven.

## 5. Limitations

The construction finds local optima, and other starts or settings may give
longer maps (the spread between starts in the earlier note was up to a
quarter). The measures are those of the simulated observers of Machado et
al. (2009), whose tritan model is the weakest. The effective length assumes
a matching tolerance of 5, whose realism is the first unresolved question
of order-maps.md. The neo maps have not been compared with their originals
in the blind trials of `tools/blind_compare.py`, which is the test that
would show whether they are preferred.

## 6. Use

The maps are built and stored in docs/data/absolute_maps.json, shipped in
cmapkit.hdrmaps by `tools/absolute_maps.py ship`, and appear in the viewer
`tools/compare_images.py` and in `tools/blind_compare.py` under their
names. In a program they are used as the other shipped maps are:

    import cmapkit.hdrmaps as hdr
    cmap = hdr.colormap("neo-cividis")
    rgb, details = hdr.render(image, "neo-cividis")

They are rebuilt by:

    python tools/absolute_maps.py build neo-viridis neo-cividis neo-plasma neo-magma neo-inferno neo-turbo neo-jet
    python tools/neo_maps.py table
    python tools/neo_maps.py figures
    python tools/blind_compare.py IMAGE_OR_DIR --candidates cividis,neo-cividis --crop 700 --log neo.csv

The build takes about five minutes on 24 cores.

## References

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
