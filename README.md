# A dormant black-hole search in Gaia DR4: null result

**Status: project closed December 17, 2026. No surviving
candidates.**

This repository documents a search for dormant (non-accreting)
stellar-mass black holes around red giants in Gaia DR4.
The search produced 11 candidates.
Follow-up checks with archive data dissolved the list.
Eight are short-period spectroscopic binaries with small mass
functions.
Two more deflate under a consistent amplitude statistic.
One remains degenerate, neither confirmed nor killed.
Matched controls show the scoring does not separate candidates
from known low-mass binaries at candidate-like RUWE.
The result is null.
The repository is kept as a record of the method, the failure
mode, and the checks that exposed it.

## What was searched

A dormant black hole betrays itself only through gravity.
Its companion star wobbles.
We looked for red giants within 1 kpc that wobble in two ways
at once.
The first is astrometric.
Gaia's RUWE and astrometric excess noise trace the photocenter
moving on the sky.
The second is spectroscopic.
The radial velocities scatter from epoch to epoch.

The selection starts from the same basic idea as Mueller-Horn
et al. 2026 (A&A 709, A62).
The scoring is different, as described below.
Overlap with their candidate list is small because the
selection differs.

## Selection funnel

The search ran natively on DR4 (66 months of data) in December
2026, through the Gaia@AIP mirror while ESA's archive was
saturated.

- 60,323 stars passed the astrometric cuts: parallax 1-20 mas,
  G < 13, BP-RP > 1, RUWE > 3.
- 25,059 of those also showed radial-velocity scatter
  (`rv_amplitude_robust` > 20 km/s).
- 1,335 of those are red giants: log g < 3.5 and Teff < 5500 K.

One correction mattered.
DR4's `rv_amplitude_robust` is inflated for some stars, up to
11x the actual epoch-RV range.
Final scores use the trimmed epoch-RV range from
`vari_rad_vel_statistics` instead.
Rescoring cut the clean list from 82 to 37.

After scoring and vetting, 11 candidates remained.
Vetting checked bright neighbors, SIMBAD, the VSX variable
catalog, archival LAMOST/APOGEE/GALAH spectra, Gaia and ZTF
photometry, and WISE colors.
None of the 11 is in Gaia's DR4 black-hole table.
None has a VSX entry.
Five of the 11 have ZTF coverage (501 to 1,726 epochs each).
The other six have none.
Per-target ZTF counts are in `data/ztf_summary_final11.csv`.

## Scoring

A forward model simulates both observables over companion mass
(0.1 to 30 Msun) and orbital period (50 to 5,000 days).
It runs twice for each star.
One run assumes a dark companion.
The other assumes a luminous companion.
A luminous companion dilutes the photocenter wobble because
its light pulls the photocenter toward itself.
A dark companion does not.
The score is how much of the posterior sits above 3 solar
masses.
Scores are rankings, not calibrated probabilities.

The original validation looked clean.
We scored 36 systems from the same giants sample with known
stellar-mass companions (0.3 to 3.0 Msun, from
`gaiadr4.nss_masses`).
Their median score was 0.090.
None scored above 0.5.
The maximum was 0.419.
The 11 candidates scored 0.63 to 0.93.
That separation did not survive matched controls, as shown
below.
The controls were not matched to the candidates in RUWE,
excess noise, or amplitude statistic.

## The candidate list

| Gaia DR4 source_id | score | RA (deg) | Dec (deg) | dist (pc) | G | RUWE | RV range (km/s) | outcome |
|---|---|---|---|---|---|---|---|---|
| 4471086694883222400 | 0.93 | 271.35 | +4.67 | 854 | 12.90 | 41.3 | 107 | SB1, P 6.43 d |
| 6280469001210450816 | 0.82 | 222.92 | -20.74 | 678 | 12.50 | 33.4 | — | SB1, P 3.79 d |
| 1978830628881236608 | 0.79 | 325.06 | +49.10 | 904 | 12.62 | 23.0 | 79 | SB1, P 3.31 d |
| 4517581502584265088 | 0.75 | 284.49 | +18.82 | 841 | 12.71 | 24.3 | 68 | SB1, P 6.78 d |
| 149587255586055168 | 0.74 | 65.22 | +24.87 | 341 | 11.35 | 6.7 | 82 | SB1, P 5.35 d |
| 1924615939585270784 | 0.70 | 350.43 | +42.33 | 886 | 12.12 | 13.6 | 73 | SB1, P 9.47 d |
| 4202559665880913024 | 0.70 | 285.37 | -9.72 | 653 | 12.78 | 22.9 | 77 | SB1, P 5.55 d |
| 3399225070121831424 | 0.67 | 85.74 | +19.24 | 795 | 12.56 | 27.4 | — | deflated to 0.21 |
| 6639689379969442176 | 0.66 | 290.01 | -57.06 | 879 | 12.46 | 55.4 | 18 | degenerate |
| 5984199172160085504 | 0.65 | 240.02 | -49.09 | 931 | 12.94 | 57.8 | 26 | deflated to 0.20 |
| 4314199815963422848 | 0.63 | 286.09 | +13.14 | 602 | 11.72 | 15.5 | 37 | SB1, P 5.55 d |

RV range is the trimmed epoch-RV range.
Two targets have no `vari_rad_vel_statistics` entry, so that
cell is blank.
Their selection used `rv_amplitude_robust` instead (70.2 and
47.9 km/s).
Distances are parallax distances.
The wobble corrupts parallaxes at high RUWE, so treat them as
rough.
For 149587255586055168 the photometric distance is about
1,140 pc, against 341 pc from parallax.

## What dissolved the list

### Epoch-RV Keplerian fits

All 11 candidates have epoch RVs in the DR4 DataLink product
`EPOCH_PARAMETERS_RVS_SINGLE`.
Keplerian fits find clear short periods for eight of them:
3.3 to 9.5 days.
That is far below the scoring grid, which started at 50 days.
Their mass functions run from 0.003 to 0.091 Msun.
Minimum companion masses run from 0.18 to 0.54 Msun.
These are close stellar binaries unless the orbits are near
face-on.
A 3 Msun companion would need sin i of 0.15 to 0.36.
That is possible for one star.
It is not a good bet for eight.

The astrometry does not match these orbits.
The predicted photocenter semimajor axis at minimum companion
mass is 0.01 to 0.05 mas.
The observed excess noise, times sqrt(2), is 2.5 to 7.3 mas.
That is about 100 times larger.
The RV companion cannot be causing the astrometric wobble.
The wobble needs another cause.
A wider third body, a blend, or a resolved double are the
options.
The scoring assumed one companion causes both signals.
For these eight stars that assumption fails.
Full fits are in `docs/epoch-rv-fits.md` and
`data/epoch_rv_fits_final11.csv`.

Two more candidates deflate under a consistent amplitude
statistic.
Rescoring every star with the epoch-RV range excluding the
minimum and maximum epoch drops 3399225070121831424 to 0.21
and 5984199172160085504 to 0.20.
Both fits were already degenerate.
The last candidate, 6639689379969442176, has a flat
periodogram and fits only at the eccentricity cap.
It is neither confirmed nor killed.
No candidate was strengthened by any of these checks.

### NSS solutions

Only 3 of the 11 have any Gaia NSS entry.
All 3 are SB1 spectroscopic solutions, and all 3 are among the
eight short-period binaries above.
Their NSS periods, K values, and mass functions match our fits
closely.
Gaia already had these solutions published.
None of the 11 is in `gaiadr4.bh_two_body_orbit`.
Gaia accepted no astrometric orbit for any of them.
A clean Keplerian wobble this large, at a period under the DR4
baseline, should be fittable.
These wobbles apparently are not clean Keplerian orbits.
That absence is itself evidence against a simple
dark-companion reading.
Details are in `docs/nss-solutions.md`.

### Matched controls

The original 36 negatives were unmatched.
Their median RUWE is 4.85.
The candidate median is 24.
A matched control sample fixes this.
Controls are 203 giants from the same 1,335 with NSS SB1
solutions and mass functions below 0.1 Msun.
Known low-mass binaries, from the same parent sample.
Every control and candidate is scored with the same amplitude
statistic.

The false-positive rate rises steeply with RUWE.
At RUWE 3 to 5, none of 111 controls scores above 0.5.
At RUWE 10 or more, 5 of 30 score above 0.5.
That is about one in six.
A nearest-neighbour subset matched to the candidates gives
4 of 16 above 0.5, about one in four.
The maximum matched-control score is 0.81.
That star is a known 18.8-day SB1.
It would rank second on the candidate list.
Control score correlates with log RUWE at 0.71.
The score largely tracks how big the wobble is.
It does not separate candidates from matched luminous
binaries.
Details are in `docs/matched-controls.md`.

### Other checks

Goodness-of-fit diagnostics confirm a structural weakness.
Two observables and two parameters mean a good fit is nearly
guaranteed.
All 11 candidates fit well, chi2 from 0.001 to 0.066.
Three best fits sit on grid edges.
The top candidate fits best at m2 = 30 Msun, the grid maximum.
See `docs/goodness-of-fit.md`.

A sensitivity test varied the scoring judgment calls one at a
time.
The ranking held.
Absolute score values moved, as expected for a ranking.
See `docs/scoring-sensitivity.md`.
A deflation check bounded the amplitude-inflation risk on the
two candidates without epoch RV statistics.
See `docs/rv-deflation-check.md`.
Both checks were overtaken by the epoch-RV fits and matched
controls.
They are kept for record.

Known black holes cannot be scored the same way.
For 25 of the 26 named systems in `gaiadr4.bh_two_body_orbit`,
RUWE and astrometric excess noise are null because Gaia's
orbital solution absorbs the wobble.
A RUWE-selected pipeline is blind to confirmed systems.
That is a further warning about this selection route.

## Lessons

For anyone repeating this search:

- Fit the epoch RVs before scoring.
  A range statistic carries no period information.
  Our scoring assumed periods of 50 to 5,000 days.
  The real periods were 3.3 to 9.5 days.
  The scoring median periods were wrong by about 100x.
- Check NSS solutions before scoring.
  Gaia had already published SB1 solutions for three of our
  eleven candidates.
  A mass-function cut would have removed them at the start.
- Match controls on RUWE.
  Unmatched low-RUWE controls made the score look clean.
  At candidate-like RUWE, known low-mass binaries score high
  at a rate of about one in six to one in four.
- Do not assume one companion causes both signals.
  In this sample the RV swing and the astrometric wobble
  usually come from different companions.
  Close binaries in triples and blends are the main
  contaminant.
- Distrust `rv_amplitude_robust` without an epoch check.
  It is inflated up to 11x for some stars.
  One extreme epoch can also carry a whole range.
- Treat a missing astrometric orbit as information.
  Gaia fitted no astrometric orbit for any candidate.
  Large excess noise is not an orbit.

## Repository guide

- `scripts/` — DR4 and shared scripts.
  Run them from the repository root.
  Tracked data files are read from and written to `data/`.
  Large intermediates stay in the root and are gitignored.
  - `scripts/giants_dr4.py`, `scripts/aip_fetch.py`,
    `scripts/tap.py` — DR4 data access.
  - `scripts/score_dr4.py` — initial DR4 scoring.
  - `scripts/rescore_dr4.py` — rescoring with the
    trimmed-RV-range correction.
  - `scripts/forward2.py` — forward model, with goodness-of-fit
    and grid-edge diagnostics.
  - `scripts/vet_dr4.py`, `scripts/vet_dr4_vsx_spectra.py` —
    candidate vetting.
  - `scripts/known_binary_test_dr4.py` — original known-binary
    test.
  - `scripts/fit_epoch_rv.py` — Keplerian epoch-RV fits.
  - `scripts/matched_controls.py` — matched control sample.
  - `scripts/scoring_diagnostics.py` — goodness-of-fit run over
    all 1,335 giants.
- `data/` — tracked data tables.
  - `data/final11_deep_vet.csv` — the 11 candidates with
    vetting data.
  - `data/epoch_rv_final11.csv`,
    `data/epoch_rv_fits_final11.csv` — epoch RVs and fits.
  - `data/nss_solutions_final11.csv` — NSS solutions for the 11.
  - `data/matched_controls.csv` — matched control scores.
  - `data/known_binary_test_dr4.csv` — original known-binary
    test output.
  - `data/ztf_summary_final11.csv` — per-target ZTF coverage.
- `docs/` — dated analysis notes: epoch-RV fits, NSS
  solutions, matched controls, goodness of fit, sensitivity,
  deflation check, DR3 history.
- `archive/dr3/` — superseded DR3 scripts and lists, kept for
  record.
- `VETTING.md` — dated vetting log, including the closing
  entry.
- `PAPER.md` — short null-result note.

Data notes:

- The `mass_flame` column is not a FLAME mass.
  It is computed from GSP-Phot log g and radius as
  M = 10^(log g - 4.438) x R^2, clipped to 0.5 to 3 Msun.
  The name is historical.
  GSP-Phot parameters are unreliable for giants, so treat the
  column as a rough primary-mass estimate only.
- The WISE columns in `data/final11_deep_vet.csv` are blank.
  A float-ID merge bug misaligned them and no clean local
  source survives.
  They are blanked rather than left wrong.
- Some analysis steps have no committed script.
  The sensitivity test, the deflation check, the ZTF and WISE
  vetting pulls, and the final-11 assembly were run
  interactively.
  Their outputs are in `data/` and `docs/`, but the exact steps
  are not reproducible from this repository alone.

Practical notes: Gaia TAP sync truncates silently at 16,385
rows, so queries are chunked.
Use POST, not GET, for long source_id lists.
Use the CfA VizieR and SIMBAD mirrors when CDS is down.
Gaia@AIP (gaia.aip.de) mirrors the full DR4 with a free
account, though its result downloads are intermittent.
Epoch RVs and epoch photometry are DataLink products, not TAP
tables.

## History

The project started on Gaia DR3 in December 2026, days before
the DR4 rerun.
That work is superseded.
It is summarized in [docs/dr3-history.md](docs/dr3-history.md),
with the full dated log in `VETTING.md`.
The project closed on December 17, 2026 with a null result.
