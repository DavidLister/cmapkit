# Colour maps for images of high dynamic range

The subpackage `cmapkit.hdrmaps` gives colour maps for images of high
dynamic range. This note states their purpose, and gives the construction,
the comparison with established maps and the limits of the hdr maps hdr-10
and hdr-20 (named path10 and path20 in version 0.1.0; those names are still
accepted). Section 8 gives the interface. The other shipped maps are
described in [neo-maps.md](neo-maps.md) (neo: common maps lengthened) and
[absolute-maps.md](absolute-maps.md) (hdr-u, hdr-u20 and hdr-u10: hdr maps
whose colours are unique, so that a value can be read from the colour);
[order-maps.md](order-maps.md) describes maps ordered by warmth, which are
not shipped.

![The five hdr maps and three references, as seen in normal vision and in simulated protan, deutan and tritan vision](img/hdrmaps.png)

## 1. Purpose

Some images hold detail at many levels of the signal at once. A scanning
electron micrograph, for example, may show a bright flake on a dark
substrate, with faint contrast inside the flake and inside the substrate.
Shown through a grey map, or through a monotone map (one whose lightness
rises steadily) such as viridis, the detail at each level gets only the
small part of the map's colour range that falls at that level.

A colour map is a curve through a colour space, traversed as the data run
from their least to their greatest value. Its length L, the sum of the
colour differences along it, measured here in CAM16-UCS (Li et al. 2017),
is the total contrast it can give the data; Bujack et al. (2018) call it
the map's discriminative power. A monotone map is short: grey is 107 long,
viridis 132 (Section 6). With its lightness still rising, a map can be made
somewhat longer by bending through the hues: to 201 with colours that never
recur (hdr-u) and to 330 with colours that recur only within a colour
difference of 10 (hdr-u10; [absolute-maps.md](absolute-maps.md)). A much
longer map must wind through the colour space, giving up the steady rise of
lightness that makes a monotone map easy to read.

hdr-10 and hdr-20, the maps described here, are long, winding maps with
three properties:

- uniform: equal steps in the data give equal colour differences, for
  observers of normal vision and for simulated protan, deutan and tritan
  observers;
- separated: parts of the map far apart in the data stay distinct in
  colour, for every one of these observers;
- matched to the noise: the length a map needs is set by the noise of
  the image (Sections 3 and 4).

## 2. An earlier approach

The first maps tried cycled the lightness several times over the range,
with a steady turn of hue to tell the cycles apart. A rounded sawtooth of
four cycles is 684 long, but its curve turns back on itself by up to 159°
at each peak, so that the map reverses over a few steps there. Its least
separation is nearly zero for protan and deutan observers, to whom values a
cycle apart look the same, and its worst speed ratio p95/p5 is 6.5 (both
measures are defined in Section 6). The approach was abandoned, and its
code (the module `cmapkit/hdrmaps/maps.py`) was removed after commit
bf54cd9.

## 3. Scaling and noise

Let the raw image be scaled to t in [0, 1] by its square root, after
clipping at the 0.1 and 99.9 percentiles. For shot noise, whose variance is
proportional to the signal, the square root makes the noise equal at every
level. Let σ(s) be the standard deviation of the noise in t after a
Gaussian blur of s pixels. The range of the data in units of the noise is

$$D(s) = 1 / \sigma(s). \tag{1}$$

σ(0) is estimated from the image by the method of Immerkær (1996). The
image is filtered with the 3 × 3 mask formed as the outer product of
(1, −2, 1) with itself, which removes planes and nearly removes smooth
signal, and the median absolute response gives the noise with little
influence from edges. Pixels whose 3 × 3 neighbourhood is constant, or
touches the least or greatest value of t (as clipped regions do), are left
out, since regions without noise would pull the median towards zero. For
white noise σ(s) = σ(0) ‖k_s‖, where ‖k_s‖ is the root sum of squares of
the blur kernel.

## 4. Length of a map

A map of length L traversed at uniform speed shows a change dt in the data
as a colour difference L dt, and so shows the noise as a colour fluctuation
of standard deviation L σ(s). We ask that this equal a threshold T, in
colour difference per noise standard deviation. The length an image
supports is then

$$L = T\,D(s), \tag{2}$$

and L / T is the number of noise steps the map shows across the range. Below
T the map wastes detail present in the data; above it the grain of the
noise is plainly visible. We take T = 3 throughout, a provisional value
that has not been measured (Section 7).

Equation (2) is read in either direction. For an image and a blur it gives
the length; for a map of given length it gives the blur. For an image with
σ(0) = 0.025 (D(0) = 40), viridis needs a blur of 0.37 pixels, hdr-10 0.72
and hdr-20 1.41. For a noisier image with σ(0) = 0.07 the blurs are 0.87,
2.0 and 3.9 pixels. A long map therefore trades resolution for contrast: it
suits an image whose detail is larger than the blur it needs.

The blur is not applied by default. It changes the image, and in a
scientific image the change can be taken for structure. Without it the
noise is shown at L σ(0) rather than T. The eye, however, averages
neighbouring pixels, so that when the image is viewed at a scale at which
single pixels are not resolved the map still shows detail at every level.
Equation (2) then serves to judge how plainly the noise will show, and the
matched blur is available when wanted.

## 5. Construction

hdr-10 and hdr-20 are each made in four stages by `tools/make_hdrmaps.py`,
which gives every setting.

1. Palette. MCCP chooses N colours (N = 10 or 20) with its closest pair as
   distinct as it can make them. It runs in image mode, in which the
   lightness floor and ceiling by hue calibrated for MCCP
   ([calibration.md](calibration.md)) are carried over to a mid-grey
   surround. Protan and deutan observers are guaranteed 0.6 of the
   separation and tritan observers 0.2.
2. Order. The colours are put in the order of a short open path, from the
   darker end. The path is found by nearest neighbour from several starts,
   then shortened by 2-opt, which reverses segments of it.
3. Curve. The polyline through the colours is resampled to M points at
   equal steps of colour difference (M = 40 or 70).
4. Optimisation. The points are moved to satisfy the conditions below, in
   several stages, and the map is the polyline through them, sampled at
   4096 equal steps.

Distances are measured in CAM16-UCS with a lightness weight of 0.77, as in
MCCP's calibrated modes, under viewing conditions of a mid-grey surround
(`paths.PATH_VIEW`). Each colour-deficient observer o is simulated by the
method of Machado et al. (2009) at full severity, and given a priority p_o.
Let u_i be the coordinates of point i in normal vision, u_i^o those for
observer o, and a_ij the length of the polyline between points i and j. The
conditions are

$$|u_{i+1} - u_i| = \ell, \tag{3}$$

$$|u_i^o - u_j^o| \ge p_o\,\rho\,\sin(\min(a_{ij}/\rho,\ \pi/2)) \quad (|i - j| \ge 2), \tag{4}$$

$$(1 - b)\,\ell_o \le |u_{i+1}^o - u_i^o| \le (1 + b)\,\ell_o, \qquad \ell_o \ge q_o\,\ell, \tag{5}$$

together with the lightness floor and ceiling and the sRGB cube. Here ℓ is
the step in normal vision and ρ the thickness of the curve; b, ℓ_o and q_o
are defined with (5) below. Equation (3) makes the map uniform in normal
vision. The right side of (4) is the chord of a circle of diameter ρ
spanning the arc a_ij, up to half a turn, and ρ beyond. Parts of the
curve far apart along it therefore stay ρ apart, and nearby parts may
approach no closer than on that circle, so that the curve cannot turn more
sharply. This is a discrete form of the thickness of a curve (Gonzalez and
Maddocks 1999). Equation (5) holds each colour-deficient observer's steps
within the fraction b of a step ℓ_o of its own, so that its speed varies by
no more than (1 + b)/(1 − b), and holds ℓ_o at least q_o times the normal
step. Equal steps for every observer at once cannot be had in general: a
direction has two degrees of freedom, and fixed ratios of speed for three
other observers are three conditions on it.

The conditions are met by sequential linear programming in a trust region.
Each linear programme may violate the conditions, at a penalty set for
each, so that a start that does not meet them can still move. With ℓ fixed
the thickness ρ is maximised; with ρ fixed the step ℓ, and so the length,
is maximised. The stages of both maps begin with q_o alone (no band), which
leaves the deficient observers' steps uneven. Imposing a narrow band on
such a curve in one stage folds it, so hdr-10 is brought to b = 0.1
through bands of 0.3, 0.2 and 0.15, with ℓ fixed. hdr-20 is held at
ρ = 9 with b = 0.15, then lengthened with b = 0.2. The build checks that
(3) and (5) hold at the points of each map, with the band of its last
stage; the measured step ratios are 1.22 for hdr-10 and 1.50 for hdr-20,
the limits of their bands.

For protan and deutan observers the simulated colours lie nearly on a
surface, spanned by lightness and a blue to yellow axis, so that in their
view the map is a curve in a plane. A curve in a plane cannot pass through
itself without its thickness first falling to zero, so the optimiser cannot
undo a crossing that is present in their view at the start. For hdr-20 the
palette is therefore ordered by the larger of the protan and deutan
distances, rather than by the normal ones, since a path that is short in a
plane does not cross itself. In the separation condition (4), hdr-10 uses
MCCP's priorities, 0.6 for protan and deutan and 0.2 for tritan. hdr-20
uses 0.7 and 0.6, since at its thickness MCCP's would guarantee tritan a
separation of only about 1.4.

## 6. Results

The measures (`cmapkit.hdrmaps.assess`) are the length L; the speed, in
colour difference per unit of data averaged over windows of 1/64 of the
range, given by the ratio p95/p5 of its 95th to its 5th percentile and the
ratio max/min of its greatest to its least value; and the separation, the
least colour difference between parts of the map at least 10 % of the range
apart. A perfectly uniform map has speed ratios of 1.

| Map | L normal | L protan | L deutan | L tritan | worst p95/p5 | worst max/min | least separation | J' |
|---|---|---|---|---|---|---|---|---|
| grey | 107 | 107 | 107 | 107 | 1.66 | 1.90 | 8.0 | 18 to 100 |
| cividis | 106 | 103 | 108 | 98 | 1.39 | 1.94 | 8.0 | 27 to 93 |
| viridis | 132 | 110 | 108 | 130 | 2.71 | 3.65 | 5.2 | 30 to 93 |
| batlow | 138 | 124 | 128 | 118 | 2.51 | 3.12 | 7.1 | 26 to 91 |
| CET-L20 | 164 | 141 | 139 | 134 | 4.53 | 8.15 | 6.3 | 32 to 96 |
| turbo | 251 | 225 | 202 | 228 | 12.14 | 25.30 | 2.2 | 27 to 92 |
| hdr-10 | 302 | 286 | 273 | 283 | 1.25 | 1.41 | 3.1 | 50 to 93 |
| hdr-20 | 594 | 513 | 498 | 617 | 1.52 | 1.69 | 3.8 | 46 to 94 |

The worst ratio and the least separation are taken over the four observers.
J' is the lightness of CAM16-UCS under these viewing conditions, in which
white is 100 and black 18. The table is printed by `tools/hdrmaps_table.py`;
the rows for batlow and CET-L20 need their published tables, which are not
distributed with cmapkit. The references are cividis (Nuñez et al. 2018),
viridis (Smith and van der Walt 2015), batlow (Crameri et al. 2020),
CET-L20 (Kovesi 2015) and turbo (Mikhailov 2019). For every observer,
hdr-10 is 2.5 to 2.9 times as long as cividis and hdr-20 4.6 to 6.3 times.
hdr-10 is more uniform than every reference, grey included. hdr-20 is less
uniform than cividis by p95/p5, though not by max/min, and more uniform
than the others. Their separations are lower than those of the monotone
maps, whose separation is about a tenth of their length by construction. A
separation above the threshold T = 3 of Section 4 means that two parts of
the map at least 10 % of the range apart differ in colour by more than one
standard deviation of the noise as the map shows it. Single pixels from
the two parts can still be confused; the means of regions a few pixels
across differ by several standard deviations of their noise.

The figure below shows the speed directly. In each band the data rise from
left to right and carry a sine of constant amplitude, 0.01 of the range,
whose period halves in ten strips from 1024 pixels at the top to 2 at the
bottom (a variant of the test image of Kovesi 2015). In the lower half of
each strip but the last its sine fades out as that of the next fades in, so
that one strip passes into the next without an edge. A map shows the sine
with a colour difference proportional to its speed at that place, so that a
uniform map shows it equally plainly across the band, and a long map more
plainly than a short one. The eye sees the sine most plainly at the middle
periods. In the strips of shortest period it averages the sine away, as it
averages the noise of an image, and sees the mean colour; in those of
longest period the sine is a slow change that it hardly notices. The
periods at which this happens depend on the display and the distance from
it. The bands are 2048 pixels wide. `tools/hdrmaps_figures.py` draws this
figure and the one at the head of this note; it should be viewed at full
size.

![Small differences shown by each map: a ramp carrying a sine of constant amplitude, in strips of shorter period from the top of each band](img/hdrmaps_ripple.png)

Built for normal vision alone, the same construction gives much longer
maps: about 860 at N = 50 and 1900 at N = 200. For protan and deutan
observers these maps cross themselves, and they are not shipped. Maps made
from palettes of 50 colours with the colour-deficient observers included
also cross themselves for protan and deutan observers, whether the palette
is ordered by the normal or by the protan and deutan distances (Section 5).

## 7. Limitations

- The threshold T = 3 is provisional. No perceptual experiment has
  measured the colour difference at which noise becomes objectionable, or
  shown that the maps reveal more detail than a monotone map at the same
  noise.
- The maps were developed and viewed on scanning electron micrographs from
  one instrument. The noise model assumes shot noise and white noise; noise
  correlated along the scan line makes the blur too small.
- The maps have no readable order. Lightness rises and falls, so a value
  cannot be read from the colour bar, and a long map is not suited to
  judging magnitudes. It is meant for seeing structure.
- The lightness floor keeps the maps from dark colours: their J' runs from
  about 46 to 94, against 30 to 93 for viridis.
- The optimum is local, and sensitive to the settings of the construction
  and to the linear programming solver: in a trial of hdr-20 with ρ = 10 in
  place of 9 (and slightly different priorities), the protan and deutan
  separation fell to zero. hdr-10 and hdr-20 were built with scipy's HiGHS
  solver on Linux. `tools/make_hdrmaps.py` checks its
  result against conditions (3) and (5) and against targets (worst p95/p5
  at most 1.7, separation at least 3), and writes nothing if they are
  missed.
- The conditions hold at the points of the curve. Between them the map
  follows straight segments in normal vision, which are not straight for
  the deficient observers, so the measured speed ratios (Section 6) exceed
  the limits of the band: max/min is 1.41 against 1.22 for hdr-10, and 1.69
  against 1.50 for hdr-20.
- The sharpest turn of hdr-20 is 133° between successive points, so its
  colour bar shows some abrupt changes of hue; hdr-10's is 89°.
- The least separations, 3.1 for hdr-10 (tritan) and 3.8 for hdr-20
  (protan), are close to the target of 3 and rest on the priorities given
  to the deficient observers.
- When asked to, `render` matches the blur to the map's length in normal
  vision. An observer for whom the map is longer sees more noise. hdr-20 is
  617 long for tritan vision against 594, so that tritan observers see the
  noise at about 3.1 rather than 3.
- The simulation of colour vision is a model (Machado et al. 2009); the
  maps have not been checked by colour-deficient observers.

## 8. Use

```python
import matplotlib.pyplot as plt
import cmapkit.hdrmaps as hdr

hdr.names()                        # every shipped map, by family
hdr.names("neo")                   # ['neo-viridis', 'neo-cividis', ...]
rgb, d = hdr.render(image)         # hdr-20, no blur
d                                  # sigma0, blur (pixels), length, noise shown
rgb, d = hdr.render(image, "hdr-10", blur="matched")   # noise shown at T = 3
rgb, d = hdr.render(image, "viridis", blur=1.5)        # any matplotlib map

cmap = hdr.colormap("hdr-20")      # a matplotlib colormap
plt.imshow(hdr.scale(image, "sqrt"), cmap=cmap)   # scaled as render scales it
hdr.assess(hdr.path_map("hdr-20").lut)         # measures of Section 6
hdr.info("hdr-20")                 # what was recorded when it was made
```

`render` scales the image by its square root, estimates its noise, blurs it
if asked (with `blur="matched"`, as equation (2) requires) and maps it to sRGB
in [0, 1]. `tools/compare_images.py` shows an image through two maps side by
side, with a loupe and histograms, and optionally with the blur of each map
matched to the noise; images are chosen in a browser of the file system, and
Page Down and Page Up step through a directory.

## References

- Bujack, R., Turton, T. L., Samsel, F., Ware, C., Rogers, D. H., and
  Ahrens, J. (2018). The good, the bad, and the ugly: a theoretical
  framework for the assessment of continuous colormaps. IEEE Transactions on
  Visualization and Computer Graphics 24(1), 923–933.
- Crameri, F., Shephard, G. E., and Heron, P. J. (2020). The misuse of
  colour in science communication. Nature Communications 11, 5444.
- Gonzalez, O., and Maddocks, J. H. (1999). Global curvature, thickness, and
  the ideal shapes of knots. Proceedings of the National Academy of Sciences
  96(9), 4769–4773.
- Immerkær, J. (1996). Fast noise variance estimation. Computer Vision and
  Image Understanding 64(2), 300–302.
- Kovesi, P. (2015). Good colour maps: how to design them. arXiv:1509.03700.
- Li, C., Li, Z., Wang, Z., Xu, Y., Luo, M. R., Cui, G., Melgosa, M., Brill,
  M. H., and Pointer, M. (2017). Comprehensive color solutions: CAM16, CAT16,
  and CAM16-UCS. Color Research and Application 42(6), 703–718.
- Machado, G. M., Oliveira, M. M., and Fernandes, L. A. F. (2009). A
  physiologically-based model for simulation of color vision deficiency.
  IEEE Transactions on Visualization and Computer Graphics 15(6), 1291–1298.
- Mikhailov, A. (2019). Turbo, an improved rainbow colormap for
  visualization. Google AI Blog.
- Nuñez, J. R., Anderton, C. R., and Renslow, R. S. (2018). Optimizing
  colormaps with consideration for color vision deficiency to enable
  accurate interpretation of scientific data. PLOS ONE 13(7), e0199239.
- Smith, N. J., and van der Walt, S. (2015). A better default colormap for
  matplotlib. Talk, SciPy 2015.
