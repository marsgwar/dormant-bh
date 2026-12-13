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
11 candidates remain, none in Gaia's DR4 black-hole table. The
cleanest show flat photometry at the 0.02 mag level over thousands
of ZTF epochs. These are follow-up targets, not detections;
spectroscopy will decide.

## Sections
1. Introduction: dormant BH census (Gaia BH1-BH27), why giants
2. Selection and scoring: cuts, forward model, validation
   (BH1/BH2 recovery, refuted candidates score low,
   Mueller-Horn et al. 2026 comparison)
3. The rv_amplitude_robust problem: evidence and correction
4. Vetting funnel: 60,323 -> 25,059 -> 1,335 -> 82 -> 49 -> 40 -> 11
5. The 11 candidates: table and per-star notes; the DR3-era
   candidate 2174128495546481408 as a worked example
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
