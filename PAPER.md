# Draft note: Dormant black-hole candidates from Gaia DR4 RUWE+RV giants

## Working title
Eleven dormant black-hole candidates from a Gaia DR4 red-giant search

## Abstract (draft)
We search Gaia DR4 for dormant stellar-mass black holes using red
giants that show both astrometric excess (RUWE) and radial-velocity
scatter. A forward model scores 1,335 giants by the posterior
weight for a companion above 3 Msun, comparing dark and luminous
companion branches with photocenter flux dilution. We show that
DR4's rv_amplitude_robust is inflated for a subset of stars (up to
11x the epoch-RV range) and rescore using trimmed epoch-RV ranges.
After vetting against bright neighbors, SIMBAD, the VSX variable
catalog, archival spectra, Gaia/ZTF photometry, and WISE colors,
11 candidates remain, none in Gaia's DR4 black-hole table. Three
of the 11 appear in gaiadr4.nss_masses with companion mass lower
bounds of 0.30 to 0.57 Msun, which deprioritizes them without
ruling out a black hole. Five of the 11 have ZTF coverage, 501 to
1,726 epochs each (data/ztf_summary_final11.csv). The other six
have none. As a control, 36 systems from the same giants
sample with known stellar-mass companions score a median of 0.090,
none above 0.5, against 0.63 to 0.93 for the candidates. These
are follow-up targets, not detections. Spectroscopy will decide.

## Sections
1. Introduction: dormant BH census (Gaia BH1-BH27), why giants
2. Selection and scoring: cuts, forward model, validation
   (known-binary test in DR4 with 36 stellar-companion systems
   at median score 0.090 and none above 0.5, known-BH sensitivity
   scoring caveat, Mueller-Horn et al. 2026 comparison)
3. The rv_amplitude_robust problem: evidence and correction
4. Vetting funnel: 60,323 -> 25,059 -> 1,335 -> 82 -> 49 -> 40 -> 11
5. The 11 candidates: table and per-star notes.
   2174128495546481408 as a worked example (rescores 0.79 in DR4,
   outside the giant cuts at log g = 3.64)
6. Discussion: false-positive channels, what one spectrum decides,
   observing windows
7. Acknowledgments: Gaia, Gaia@AIP, ASAS-SN, ZTF, PanSTARRS, WISE,
   LAMOST

## TODO before submission
- [x] Native DR4 rerun and rescoring (2026-12-12)
- [ ] Ground-based spectrum of at least one candidate (strengthens)
- [ ] Formal mass-function posteriors, eccentricity marginalised
- [ ] Digitize/fit epoch RVs where archive data allow
- [ ] Figures: vetting funnel, score distribution, field images,
      ZTF light curves, RV-range vs amplitude_robust scatter
