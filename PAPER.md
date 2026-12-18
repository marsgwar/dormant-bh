# Null-result note: a Gaia DR4 RUWE+RV red-giant search for dormant black holes

Status: final draft, December 17, 2026. Project closed.
No surviving candidates.

## Abstract

We searched Gaia DR4 for dormant stellar-mass black holes
using red giants that show both astrometric excess (RUWE) and
radial-velocity scatter.
A forward model scored 1,335 giants by the posterior weight
for a companion above 3 Msun.
It compared dark and luminous companion branches with
photocenter flux dilution.
DR4's `rv_amplitude_robust` is inflated for a subset of stars,
up to 11x the epoch-RV range.
We rescored using trimmed epoch-RV ranges.
After vetting against bright neighbors, SIMBAD, the VSX
variable catalog, archival spectra, Gaia and ZTF photometry,
and WISE colors, 11 candidates remained.
None is in Gaia's DR4 black-hole table.
Scores ran from 0.63 to 0.93.

Archive follow-up then dissolved the list.
Keplerian fits to the DR4 epoch RVs find clear short periods,
3.3 to 9.5 days, for eight of the eleven.
Their mass functions run from 0.003 to 0.091 Msun.
Minimum companion masses run from 0.18 to 0.54 Msun.
The predicted photocenter wobble from these orbits is about
100 times smaller than the observed astrometric excess noise.
The RV companion does not cause the wobble.
These systems look like close binaries in triples or blends.
Two more candidates drop to scores of 0.21 and 0.20 under a
consistent amplitude statistic.
One candidate remains degenerate.
Gaia accepted no astrometric orbit for any of the eleven.

A matched control sample explains the failure.
Controls are 203 giants from the same parent sample with NSS
SB1 solutions and mass functions below 0.1 Msun.
At RUWE 10 or more, 5 of 30 known low-mass binaries score
above 0.5.
A subset matched to the candidates gives 4 of 16 above 0.5.
The score does not separate candidates from matched luminous
binaries.
The clean separation in our original control test was an
artefact of unmatched low-RUWE controls.

The conclusion is a null result.
RUWE plus RV-range scoring of red giants selects close
binaries in triples and blends.
The astrometric wobble and the RV swing usually come from
different companions.
Epoch-RV fitting and NSS checks must come before scoring, not
after.

## Sections

1. Introduction: dormant BH census (Gaia BH1-BH27), why
   giants, Mueller-Horn et al. 2026 as the closest published
   search.
2. Selection and scoring: funnel 60,323 to 25,059 to 1,335,
   forward model, dark versus luminous branches, scores as
   rankings.
3. The `rv_amplitude_robust` problem: inflation up to 11x,
   trimmed-range correction, clean list 82 to 37.
4. Vetting and the 11 candidates: table with scores, RUWE,
   RV ranges. Five with ZTF coverage, six without. Three in
   `gaiadr4.nss_masses` with lower bounds 0.30 to 0.57 Msun.
5. Epoch-RV fits: eight short-period SB1s, mass functions
   0.003 to 0.091 Msun, predicted wobble about 100x too
   small, one-companion assumption fails.
6. NSS solutions: three SB1 entries matching our fits, no
   astrometric orbit for any candidate, no BH-table entry.
7. Matched controls: 203 known SB1s, false-positive rate
   about one in six at RUWE 10 or more, about one in four
   when matched, score tracks wobble size.
8. Discussion: contaminant population, lessons for a
   redesigned search, RUWE selection blind to 25 of 26 known
   systems.
9. Acknowledgments: Gaia, Gaia@AIP, ZTF, WISE, LAMOST,
   PanSTARRS, ASAS-SN.

## Key numbers

- Funnel: 60,323 astrometric, 25,059 with RV scatter, 1,335
  red giants, 11 candidates after vetting.
- Candidate scores: 0.63 to 0.93.
- Original controls: 36 known stellar-companion systems,
  median score 0.090, none above 0.5. Unmatched in RUWE.
- Epoch-RV fits: eight periods 3.3 to 9.5 days, mass
  functions 0.003 to 0.091 Msun, minimum companion masses
  0.18 to 0.54 Msun.
- Deflated under consistent amplitude: two candidates, to
  0.21 and 0.20. Degenerate: one.
- Matched controls: 203 SB1s. Above 0.5: 6 of 203 overall,
  5 of 30 at RUWE 10 or more, 4 of 16 matched. Maximum
  matched-control score 0.81.
- Astrometric orbits accepted by Gaia for candidates: none
  of 11.

## Data and code

All tables and scripts are in this repository.
Epoch RVs: `data/epoch_rv_final11.csv`.
Fits: `data/epoch_rv_fits_final11.csv`,
`scripts/fit_epoch_rv.py`.
Controls: `data/matched_controls.csv`,
`scripts/matched_controls.py`.
Analysis notes are in `docs/`.
The `mass_flame` column is computed from GSP-Phot log g and
radius, clipped to 0.5 to 3 Msun.
It is not a FLAME mass.
