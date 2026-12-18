# Dormant black-hole candidates from Gaia DR4

A search for dormant (non-accreting) stellar-mass black holes in
Gaia DR4 data. Everything here produces *follow-up targets*, not
detections. A candidate is a star whose motion implies a massive,
dark companion. Confirmation requires new spectroscopy.

## Method

A dormant black hole betrays itself only through gravity. Its
companion star wobbles. We look for red giants within 1 kpc that
wobble in two independent ways at once. The first is astrometric.
Gaia's RUWE and astrometric excess noise trace the photocenter
moving on the sky. The second is spectroscopic. The radial
velocities scatter from epoch to epoch.

A forward model simulates both observables over companion mass and
orbital period. It runs twice for each star. One run assumes a
dark companion. The other assumes a luminous companion. A luminous
companion dilutes the photocenter wobble because its light pulls
the photocenter toward itself. A dark companion does not. The
score is how much of the posterior sits above 3 solar masses.
Scores are rankings, not calibrated probabilities.

The selection starts from the same basic idea as Mueller-Horn
et al. 2026 (A&A 709, A62). The scoring is different, as described
above. Overlap with their candidate list is small because the
selection differs. The two methods agree where both looked.

## Selection funnel

The search ran natively on DR4 (66 months of data) in December
2026, through the Gaia@AIP mirror while ESA's archive was
saturated.

- 60,323 stars passed the astrometric cuts: parallax 1-20 mas,
  G < 13, BP-RP > 1, RUWE > 3.
- 25,059 of those also showed radial-velocity scatter
  (`rv_amplitude_robust` > 20 km/s).
- 1,335 of those are red giants: log g < 3.5 and Teff < 5500 K.

One correction mattered. DR4's `rv_amplitude_robust` is inflated
for some stars, up to 11x the actual epoch-RV range. Final scores
use the trimmed epoch-RV range from `vari_rad_vel_statistics`
instead. Rescoring cut the clean list from 82 to 37.

After scoring and vetting, **11 candidates** remain. Vetting
checked bright neighbors, SIMBAD, the VSX variable catalog,
archival LAMOST/APOGEE/GALAH spectra, Gaia and ZTF photometry,
and WISE colors. None of the 11 is in Gaia's DR4 black-hole table.
None has a VSX entry.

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

RV range is the trimmed epoch-RV range. Two targets have no
`vari_rad_vel_statistics` entry, so that cell is blank. Their
selection used `rv_amplitude_robust` instead (70.2 and 47.9 km/s).

The cleanest photometric profiles are 4517581502584265088,
1978830628881236608, and 4202559665880913024. Five of the 11 have
ZTF coverage (501 to 1,726 epochs each). The other six have none.
Per-target ZTF counts are in `data/ztf_summary_final11.csv`.

Three of the 11 carry a catalog flag. They appear in Gaia's
`gaiadr4.nss_masses` table: 4471086694883222400 (companion mass
lower bound 0.57 Msun), 4517581502584265088 (0.30 Msun), and
149587255586055168 (0.36 Msun). An entry there means Gaia has an
orbital solution for the system, with a lower mass limit below
3 Msun. That deprioritizes these three but does not rule out a
black hole. A near face-on orbit would reconcile the two. The
best northern winter target is 149587255586055168 (RA 4.2h, about
341 pc by parallax, archival LAMOST spectrum in hand). Its
photometric distance is larger, so the distance is unsettled.

## Validation

The known-binary test checks the dark-versus-luminous branch
directly in DR4 (`scripts/known_binary_test_dr4.py`). We scored 36 systems
from the same giants sample with known stellar-mass companions
(0.3 to 3.0 Msun, from `gaiadr4.nss_masses`). Their median score
was 0.090. None scored above 0.5. The maximum was 0.419. The 11
candidates score 0.63 to 0.93. They sit clear of every known
luminous binary in the test.

Known black holes cannot be scored the same way. For 25 of the 26
named systems in `gaiadr4.bh_two_body_orbit`, RUWE and astrometric
excess noise are null because Gaia's orbital solution absorbs the
wobble. A sensitivity scoring with the measured photocenter
semimajor axis gives a median of 0.944 for the 13 with RV data.
That uses a better observable than the pipeline proxy, so it tests
the scoring branch rather than end-to-end recall. Full design and
caveats are in `VETTING.md`.

A sensitivity test varied the scoring judgment calls one at a time.
The ranking and the separation from known binaries held. Absolute
score values moved, as expected for a ranking. See
`docs/scoring-sensitivity.md`. A deflation check bounds the
amplitude-inflation risk on the two candidates without epoch RV
statistics. See `docs/rv-deflation-check.md`. Keplerian fits to
the epoch RVs find short periods and small mass functions for
eight candidates, which weakens them. See
`docs/epoch-rv-fits.md`. Goodness-of-fit and grid-edge
diagnostics show all 11 candidates fit the model well, with
three best fits on grid edges. See `docs/goodness-of-fit.md`.
A matched control sample of 203 known SB1 binaries shows the
false-positive rate rises steeply with RUWE: 5 of 30 controls at
RUWE 10 or more score above 0.5. The score does not separate
candidates from matched luminous binaries. See
`docs/matched-controls.md`.

Most candidates will still be ordinary binaries, triples, or
variable giants. That is what follow-up spectroscopy is for.

## Next steps

1. Spectroscopic follow-up of the cleanest, best-placed candidates.
   One epoch each is already decisive against many alternatives.
2. Epoch-RV fitting where archive data allow. Formal mass-function
   posteriors with eccentricity marginalisation.
3. Model improvements: physical priors, and eccentricity and
   inclination marginalisation.

## Repository guide

- `scripts/` — current DR4 and shared scripts. Run them from the
  repository root. Tracked data files are read from and written to
  `data/`. Large intermediates stay in the root and are gitignored.
  - `scripts/giants_dr4.py`, `scripts/aip_fetch.py`, `scripts/tap.py`
    — DR4 data access.
  - `scripts/score_dr4.py` — initial DR4 scoring.
  - `scripts/rescore_dr4.py` — rescoring with the trimmed-RV-range
    correction.
  - `scripts/vet_dr4.py`, `scripts/vet_dr4_vsx_spectra.py` —
    candidate vetting.
  - `scripts/known_binary_test_dr4.py` — known-binary validation.
- `data/` — tracked data tables.
  - `data/final11_deep_vet.csv` — the 11 survivors with vetting data.
  - `data/ztf_summary_final11.csv` — per-target ZTF coverage for the 11.
  - `data/known_binary_test_dr4.csv` — known-binary test output.
  - `data/followup_list_dr4_rescored.csv` — rescored follow-up list.
- `archive/dr3/` — superseded DR3 scripts and lists, kept for record.
- `VETTING.md` — dated vetting log. DR4 sections are current.
- `PAPER.md` — draft note outline.
- `docs/dr3-history.md` — the superseded DR3 era, kept for record.

Practical notes: Gaia TAP sync truncates silently at 16,385 rows,
so queries are chunked. Use POST, not GET, for long source_id
lists. Use the CfA VizieR and SIMBAD mirrors when CDS is down.
Gaia@AIP (gaia.aip.de) mirrors the full DR4 with a free account,
though its result downloads are intermittent.

## History

The project started on Gaia DR3 in December 2026, days before the
DR4 rerun. That work is superseded. It is summarized in
[docs/dr3-history.md](docs/dr3-history.md), with the full dated log
in `VETTING.md`.
