# Review notes for the study of readable long maps

These notes accompany [absolute-maps.md](absolute-maps.md). They record
what was checked, what was not, and what deserves attention first. The work
was done unattended in one session and has not been seen by its owner.

## 1. What to look at first

1. The figure `img/absolute_maps.png`, on a good display. The candidate
   maps are judged here only by numbers. Whether `mono` reads as an ordered
   map, and whether the pale hue changes of `loc10` and `loc5` in their
   light halves can be told apart at all, are questions for the eye.
2. Section 7 of the note, the items on the weight of lightness and on the
   allowance for falls. The property that gives `mono` its name holds under
   the lightness weight of 0.77 and fails under the standard weight of 1.0,
   and holds only to within falls of a quarter of a unit. If that is judged fatal, the useful results are
   the measures and the comparison of existing maps, and the constructions
   should be rebuilt with a margin (Section 6.4 of the note) or under
   several weights at once.
3. The model of reading, equations (2) and (3) of the note. Every result
   follows from it, and it has no experimental support. The decision that
   matters is whether a single tolerance in CAM16-UCS is an acceptable
   stand-in until one is measured.
4. The figure `img/absolute_maps_lookup.png`, which shows the measures at
   work on familiar maps (turbo for the deutan observer, path20 for all).
   If its picture of the familiar maps is wrong, the measures are wrong.

## 2. What was checked

- The existing tests and nine new ones (`tests/test_readable.py`) pass:
  105 in all. The new tests check the measures on curves with known answers
  (a line, a hairpin, circular arcs) and that `lengthen` lengthens a short
  curve while keeping it locatable.
- The shipped maps, their data and the existing modules are unchanged. The
  new code is `cmapkit/hdrmaps/readable.py` and `tools/absolute_maps.py`;
  `readable` is not exported from `cmapkit.hdrmaps`.
- Each figure was drawn and inspected.
- The locating tolerances of the candidate maps were measured on the
  polyline at 600 and 1200 samples and with allowances of 0.25, 0.5 and 1.0
  for falls (Section 7 of the note).
- An adversarial review of the first draft was made by a separate reader,
  who checked the signs of the linear programme, the measures and the
  table against the code and found them correct. The review led to these
  changes: the corner condition (8) is now a condition on the scalar
  product for every observer, without a cap at the tolerance, and the maps
  were rebuilt; the locating tolerance apart was added, since the plain
  locating tolerance counts second places next to the first; the tables of
  sensitivity to the lightness weight and to the allowance for falls were
  extended to every candidate; the scaling claimed for bound (5) was
  corrected and its hypothesis stated; and the `bounds` and `variants`
  commands were added so that Sections 4 and 6.4 can be repeated.
- The references were looked up by a separate search. Ware (1988), Kovesi
  (2015), Moreland (2009, the author's expanded version), Liu and Heer
  (2018), Reda and Szafir (2021), Reda et al. (2018), Crameri et al. (2020),
  Green (2011), Rote (1994, the author's report version) and Dumitrescu and
  Lángi (2025) were read in full text. Nuñez et al. (2018) was read through
  a summary of the publisher's page.

## 3. What was not checked

- Bujack et al. (2018) is closed access and was not seen. Its definitions
  are quoted from Nardini et al. (2021), whose title is omitted from the
  reference list because it was not recorded; the attribution of intrinsic
  order to the 2018 paper or to a companion short paper is unresolved.
- The title of Dumitrescu and Lángi (2025) was not recorded.
- The error sizes of Ware (1988) and of Reda et al. (2018) exist only in
  their figures and were not read off.
- The gamut volumes of Section 4 are counted on a grid of cells of δ0/8,
  from 128³ samples of the sRGB cube. The values were not converged against
  a finer grid, and the smallest (δ0 = 5) may be low.
- The survey of starts was made before the corner condition was changed
  and was not repeated; the note says so where it is used.
- The survey of starts in Section 6.4 (twenty-four helices at an unlimited
  tolerance, forty-two at δ0 = 10) and the trials at a lightness share of
  0.15 and 0.3 at δ0 = 10 were run from scratch scripts that are not in the
  repository. The other trials of that section are repeated by
  `tools/absolute_maps.py variants`.
- The builds were run once, on one machine (scipy 1.17.1, HiGHS). As with
  the shipped maps, another platform may give other local optima.
- No ripple figure or image was rendered through the candidate maps.

## 4. Constraints met in the work

No package was installed and nothing was downloaded and run. The published
tables of batlow and CET-L20 in `figures/hdrmaps/maps/` were read for the
table of the note and for two points of the trade-off figure; no copy of
them is committed. matplotlib's cubehelix stands in for a map of the batlow
kind in the two figures that show colours.

## Addendum: Section 8, colours that show order

Section 8 was added in a later session. It takes lightness and the heat
index of Ou et al. (2004a) as cues to order, adds condition (9) to
`readable.lengthen`, and finds that maps whose cues are monotone and in
agreement for every observer are 75 to 106 long. The points to examine are
`img/absolute_maps_order.png` by eye (heatA and heatB are of low chroma),
the assumption that equation (8) applies to the simulated colours of the
colour-deficient observers, and the fact that the direction in which
readers take either cue has not been tested. The tradeoff figure was not
redrawn, since it needs the published tables of batlow and CET-L20; `python
tools/absolute_maps.py figures --tables DIR` redraws it with them.
