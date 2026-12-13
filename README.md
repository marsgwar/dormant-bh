# Dormant black-hole candidate search

A search for dormant (non-accreting) stellar-mass black holes in Gaia
data. Everything here produces *follow-up targets*, not detections:
a candidate is a star whose motion implies a massive, dark companion,
and confirmation requires new spectroscopy.

## Method in one paragraph

A dormant black hole betrays itself only through gravity: its
companion star wobbles. We look for red giants within 1 kpc that
wobble in two independent ways at once — astrometrically (Gaia's
RUWE / astrometric excess noise, the photocenter moving on the sky)
and spectroscopically (radial-velocity scatter). A forward model
simulates both observables over companion mass and orbital period,
for a dark companion and for a luminous one (whose light dilutes the
photocenter motion), and scores each star by how much of the
posterior sits above 3 solar masses. Scores are rankings, not
calibrated probabilities.

## What we found

**Gaia DR3 (2026-12-08).** Three channels were run. Astrometric
orbits recovered Gaia BH1 on top (validating the method) but the
best unknown was already refuted by follow-up spectroscopy;
spectroscopic binaries were similarly mined out. The RUWE+RV giants
channel produced a clean list of 28 candidates. None appears in
Gaia DR4's black-hole table, so that list is superseded; it is kept
for the record (`followup_list.csv`, `VETTING.md`).

**Gaia DR4 (2026-12-11/12).** The giants channel was rerun natively
on DR4 (66 months vs 34), via the Gaia@AIP mirror while ESA's
archive was saturated: 60,323 stars passed the astrometric cuts,
25,059 also showed RV scatter, and 1,335 are red giants
(log g < 3.5, Teff < 5500 K). One important correction emerged:
DR4's `rv_amplitude_robust` is inflated for some stars (up to 11x
the actual epoch-RV range), so final scores use the trimmed epoch-RV
range from `vari_rad_vel_statistics` instead.

After scoring and vetting (bright neighbors, SIMBAD, VSX variable
catalog, archival LAMOST/APOGEE/GALAH spectra, Gaia/ZTF photometry,
WISE colors), **11 candidates** remain:

| Gaia DR4 source_id | score | RA (deg) | Dec (deg) | dist (pc) | G | RUWE | RV range (km/s) |
|---|---|---|---|---|---|---|---|
| 4471086694883222400 | 0.93 | 271.35 | +4.67 | 854 | 12.90 | 41.3 | 107 |
| 6280469001210450816 | 0.82 | 222.92 | -20.74 | 678 | 12.50 | 33.4 | — |
| 1978830628881236608 | 0.79 | 325.06 | +49.10 | 904 | 12.62 | 23.0 | 79 |
| 4517581502584265088 | 0.75 | 284.49 | +18.82 | 841 | 12.71 | 24.3 | 68 |
| 149587255586055168 | 0.74 | 65.22 | +24.87 | 341 | 11.35 | 6.7 | 82 |
| 1924615939585270784 | 0.70 | 350.43 | +42.33 | 886 | 12.12 | 13.6 | 73 |
| 4202559665880913024 | 0.70 | 285.37 | -9.72 | 653 | 12.78 | 22.9 | 77 |
| 3399225070121831424 | 0.67 | 85.74 | +19.24 | 795 | 12.56 | 27.4 | — |
| 6639689379969442176 | 0.66 | 290.01 | -57.06 | 879 | 12.46 | 55.4 | 18 |
| 5984199172160085504 | 0.65 | 240.02 | -49.09 | 931 | 12.94 | 57.8 | 26 |
| 4314199815963422848 | 0.63 | 286.09 | +13.14 | 602 | 11.72 | 15.5 | 37 |

The cleanest profiles (flat Gaia+ZTF photometry, no catalog flags)
are 4517581502584265088, 1978830628881236608, and
4314199815963422848. The most observable from the northern winter
is 149587255586055168 (RA 4.2h, 341 pc, archival LAMOST spectrum
in hand). The top scorer carries a flag: Gaia's NSS mass lower
bound for it is 0.57 Msun, which deprioritizes but does not exclude
a black hole. The DR3-era favorite, 2174128495546481408 (coherent
-50 to -140 km/s epoch-RV swing, flat photometry), rescores 0.79 in
DR4 but falls outside the giant cuts (log g = 3.64); it remains of
interest.

## How much to trust it

- Known systems rank sensibly: Gaia BH2 scores 0.54, BH1 0.36
  (outside the giants design), refuted candidates ~0.000-0.005.
- Injection-recovery is self-consistency only; the simulation
  shares the model's assumptions.
- Against Mueller-Horn et al. 2026 (A&A 709, A62), an independent
  red-giant search, overlap is small (different selection) but
  agreeing where both looked.
- Most candidates will still be ordinary binaries, triples, or
  variable giants. That is what follow-up spectroscopy is for.

## Next steps

1. Spectroscopic follow-up of the cleanest, best-placed candidates
   (one epoch each is already decisive against many alternatives).
2. Epoch-RV fitting where archive data allow; formal mass-function
   posteriors with eccentricity marginalisation.
3. Model improvements: physical priors, eccentricity/inclination
   marginalisation.

## Repository guide

- `score_dr4.py`, `rescore_dr4.py` — DR4 scoring (the latter with
  the trimmed-RV-range correction).
- `vet_dr4.py`, `vet_dr4_vsx_spectra.py` — candidate vetting.
- `final11_deep_vet.csv` — the 11 survivors with vetting data.
- `VETTING.md` — dated vetting log. `PAPER.md` — draft note.
- DR3-era scripts: `pipeline.py` (astrometric), `sb1.py`,
  `giants.py`, `forward2.py`, `followup.py`.

Practical notes: Gaia TAP sync truncates silently at 16,385 rows,
so queries are chunked; POST, not GET, for long source_id lists;
use the CfA VizieR/SIMBAD mirrors when CDS is down; Gaia@AIP
(gaia.aip.de) mirrors the full DR4 with a free account, though its
result downloads are intermittent.
