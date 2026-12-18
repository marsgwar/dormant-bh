# Vetting log

This is a dated log, kept as written. Sections from
"DR4 rerun and rescoring (2026-12-11/12)" onward are current.
Earlier sections are the DR3-era record and are superseded.
See `docs/dr3-history.md` for a summary of that era.

## Stage 2 vetting — 2026-12-08

| source_id | f (Msun) | P (d) | verdict |
|---|---|---|---|
| 4373465352415301632 | 11.51 | 185.8 | Gaia BH1 (known, validation) |
| 6281177228434199296 | 9.34 | 154.0 | **Refuted.** Shahaf et al. 2023 AMRF class III candidate (m2=11.9); spectroscopic follow-up refuted the Gaia orbit (El-Badry et al. 2022; Simon et al. 2026). |
| 4056403406274320768 | 8.40 | 688.9 | Unpromising: e=0.81, giant primary (log g=3.1, R=4.3 Rsun), no binary_masses entry; long-period eccentric orbits are a known Gaia failure mode. |
| 1799040342916892928 | 5.69 | 952.7 | Unpromising: binary_masses m2_lower=0.96 Msun — companion consistent with a luminous star once flux ratio is modelled. |
| 6642114563320071552 | 4.33 | 581.7 | Unpromising: binary_masses m2=0.86 Msun — luminous companion. |

No SIMBAD matches for the four unknowns; no Gaia spectroscopic (SB1)
solutions for any of them.

Lesson (consistent with Simon et al. 2026): apart from BH1/BH2/NS1, every
DR3 candidate with dark companion > 2 Msun followed up spectroscopically
had an incorrect Gaia orbit. Stage 1 mass function alone is not enough;
significance/goodness-of-fit cuts and the AMRF/flux-ratio test matter, and
the remaining discovery space is likely Gaia DR4 epoch astrometry and
summary-diagnostic (RUWE + RV scatter) searches.

## SB1 channel (2026-12-08)
42 SB1s with spectroscopic mass function > 3 Msun (sb1.py). Most have hot,
massive primaries (B/Be stars) where a luminous companion is expected.
The best solar-type case, 4060365702574410752 (f=9.8, P=518 d, 428 pc),
and the top case 2226444358294583680 (f=41.6) are both in Simon et al.
2026's follow-up sample, whose conclusion covers them: Gaia orbits
incorrect for all candidates above 2 Msun except BH1/BH2/NS1.

## RUWE+RV-scatter giants (2026-12-08)
9,407 giants within 1 kpc with ruwe>2 and rv_amplitude_robust>10 km/s
(giants.py). Raw ranking by RV amplitude is dominated by ordinary
stellar binaries (top amplitudes >100 km/s). Ranking BH candidates here
needs the forward-modelling step of A&A 709, A62 (2026): simulate Gaia
observables over companion mass/period and infer posteriors. That is the
next build if this channel continues.

## Forward model v1 (2026-12-08)
forward.py grids period, predicts RV mass function and photocenter from
K~amp/2, compares with RUWE-implied astrometric excess. Result: score
saturates at 1.0 for hundreds of giants — period freedom makes almost
any (RUWE, RV amp) pair consistent with f>3 at some period. v1 does not
rank. A discriminating model needs: period prior + integration (not
max), luminous-companion alternative (flux dilutes photocenter), and
proper astrometric noise per source. That is the A&A 709 MCMC.

## Forward model v2 (2026-12-08)
forward2.py: grid integration over (m2, P), dark vs luminous companion
branches with flux dilution, lognormal likelihoods on RV amplitude and
RUWE-implied astrometric excess. Of 9,407 giants: 126 with P(m2>3)>0.5,
10 with >0.9. Top: 504349247836603648 (p=0.99, m2~18, P~2300 d, 771 pc).
Caveats: RUWE-to-a0 conversion crude (sigma_AL guess), huge-RUWE sources
may be resolved doubles/triples, no eccentricity/inclination marginalisation
beyond median factors, priors flat in log m2/log P. Candidates are
follow-up targets, not detections.

## Cross-match top 30 giants (2026-12-08)
VizieR A&A 709/A62 unreachable (CDS unavailable). SIMBAD: no matches for
any top-30. Gaia NSS: 2 of 30 have SB1 solutions with short periods
(3034403916576392320 P=150 d; 3016524341376353920 P=21 d) vs model
periods ~1700-2300 d — their RV scatter is explained by the short-period
stellar companion; demote both. Remaining 28 have no NSS solution.

## Archival RV check (2026-12-08)
GALAH DR3 (DataCentral TAP) and APOGEE DR17 (SkyServer) cone searches:
no matches for any top-30 giant. No archival RV epochs available;
confirmation requires new spectroscopy or Gaia DR4.

## Validation (2026-12-08)
forward2 posterior on known systems: Gaia BH2 P(m2>3)=0.54, Gaia BH1
0.36 (no rv_amplitude_robust; main-sequence primary, outside giants
selection), refuted 6281... 0.005, refuted SB1 4060... 0.000.
Directionally correct — true BHs score orders of magnitude above
refuted candidates — but absolute probabilities are not calibrated
(true BHs should be ~1). Treat p_bh as a ranking score, not a probability.

## Model improvements (2026-12-08)
- Double-star check: 17/50 top candidates have ipd_frac_multi_peak>10
  (likely resolved doubles) — apply this cut before follow-up.
- Injection-recovery (600 sims, 50% BH): score<0.1 -> 3% true BH;
  0.1-0.5 -> 43%; >0.5 -> 100%. Caveat: simulation shares the model's
  assumptions, so this tests self-consistency, not real-world calibration.
  Real calibration needs the A&A catalog overlap or spectroscopic truth set.

## Mueller-Horn et al. 2026 overlap (2026-12-08, via CfA VizieR mirror)
J/A+A/709/A62 table1: 21,028 RGB systems, 1,088 with fitcpMass>3.
Only 2 of our 76 follow-up candidates appear in their table
(1914287681406321024: their fitcpMass=10.6, MassSigni=1.0;
3518784414039815680: 5.7, 0.8) — both agree BH-mass. Low overlap
reflects different selection (our <1kpc, G<13, RUWE>2, amp>10 cuts),
not necessarily disagreement; most of our candidates were never in
their parent sample.

## Reverse validation (2026-12-08)
Our model on Mueller-Horn's 1,088 fitcpMass>3 candidates: median score
0.31, 226/1088 (21%) score >0.5. Among their MassSigni>0.9 subset,
114/180 (63%) score >0.5 with us. Agreement is real but modest —
the two models weight RUWE vs RV differently and our crude
RUWE-to-photocenter step likely drives most disagreement.

## RUWE fix (2026-12-08)
Replaced guessed sigma_AL with measured astrometric_excess_noise
(a0_obs = excess_noise*sqrt2). Effect: p_bh>0.5 drops 126 -> 61,
clean follow-up list 76 -> 28 (27 overlap). Top candidate unchanged
(504349247836603648, 0.97). The crude version was inflating scores.

## Gaia DR4 check (2026-12-08; DR4 released 2026-12-02)
DR4 has a dedicated bh_two_body_orbit table: 126 systems, incl. Gaia
BH1 (f_astro_lower=7.4). None of our 28 follow-up candidates is in it.
Four appear in DR4 nss_masses with m2_lower 0.26-0.96 Msun — luminous
companions, demoted (incl. 1914287681406321024, one of the two
Mueller-Horn overlaps). Full DR4 rerun of all channels is the next step;
DR3-based candidate list should be treated as superseded.

## DR4 rerun attempt (2026-12-08)
Sync TAP 408s and async jobs ABORTED on gaia_source x all_source_rvs
joins — archive overloaded in first week after DR4 release.
giants_dr4.py + tap_async.py ready; retry when archive calms down.

## Status 2026-12-08 end of day
DR4 rerun on hold (Marshall's call): ESA archive sync 408s, async jobs
ABORTED, Heidelberg mirror (gaia.ari.uni-heidelberg.de) hangs and
disconnects — post-release saturation. Scripts ready: giants_dr4.py
(gaia_source chunks + RVS id batches), tap_async.py. Retry in a few days.

## Visual / neighbor check (2026-12-09)
Marshall eyeballed PanSTARRS fields in WorldWide Telescope: #1
504349247836603648 isolated; #2 1832947215642101248 isolated in crowded
field; #3 1997327884784635776 is a visual double (G=14.2 companion at
2.9 arcsec, confirmed in image) — demoted. Catalog version for all 28
(dr4_neighbor_check.csv): cone search DR4 for bright (within 3 mag)
neighbors <10.8 arcsec — only #3 has one. DR4 RUWE by rank: #2 holds at
49, #4 rises to 55.6, #7 collapses to 1.0 (dead), several halve.

## Top candidate manual checks (2026-12-09)
New #1 by DR4 RUWE: 2174128495546481408 (RUWE 55.6, score 0.88).
Marshall pulled the Gaia archive single-object view: epoch RVs swing
coherently ~-50 to -140 km/s (dips near days 2250/3350, ~1,100-day
period hint), epoch photometry flat G~12.85 2014-2020 no eclipses,
RVS single Ca II triplet, field visually clean. Dormant-companion
profile; not proof (faint low-mass star could hide). Distance
uncertain 300-600 pc (parallax corrupted by orbit). Shortlist CSV:
dr4_neighbor_check.csv; re-ranked list delivered to Marshall.
DR4 bulk rerun still aborted 2026-12-09 afternoon.

## DR4 rerun and rescoring (2026-12-11/12)
Native DR4 giants rerun via Gaia@AIP mirror (ESA saturated):
stage 1 60,323 rows, stage 2 (RV scatter) 25,059, red giants
(logg<3.5, Teff<5500) 1,335. Initial scoring on
rv_amplitude_robust: 240 above 0.5, clean list 82. Vetting:
17/82 bright neighbors <11 arcsec, 27 SIMBAD entries (top scorer
is an eclipsing binary, V* IR Aps), 9/49 clean survivors have VSX
variable matches (top clean scorer is a rotating variable),
APOGEE covers none, LAMOST 7 survivors with no killing RV.
Epoch-RV statistics then showed rv_amplitude_robust inflated for
some stars (e.g. range 20.4 km/s vs amplitude 136.6; tail to 11x).
Rescoring on trimmed epoch-RV range: 149 above 0.5, clean 37;
intersect with vetting-clean 40 gives 11 final candidates
(final11_deep_vet.csv). Deep vetting: WISE colors ~0 for all;
Gaia+ZTF photometry flat for 4517581502584265088,
1978830628881236608, 4314199815963422848; ZTF strongly variable
for 6280469001210450816 and 3399225070121831424 (filter-mixed,
suspect); 4202559665880913024 has one deep single-night dip in
both ZTF filters; 149587255586055168 saturates ZTF (G=11.35) but
Gaia photometry is quiet. Prior top candidate 2174128495546481408
rescores 0.79, outside giant cuts at logg=3.64.

2026-12-13: The single-night ZTF dip on 4202559665880913024
(MJD 59302, ~1.3-2.4 mag in both filters) is a PSF-fit artifact,
not an eclipse: those two epochs are the extreme chi/sharp
outliers of the 1,045-epoch light curve (chi 8.53/4.27 vs medians
~0.5; next-highest 2.15/1.94), with normal brightness two nights
before and three nights after. The star stays in the
clean-profile group. (Other stars in the same exposures were not
checked, so this is strong evidence, not proof of a field-wide
cause.)

## Known-binary validation in DR4 (2026-12-15)
Design (`scripts/known_binary_test_dr4.py`, output
`data/known_binary_test_dr4.csv`): forward2 scoring identical to
`scripts/rescore_dr4.py` (trimmed RV range where
available, measured astrometric excess noise). Positives: the 26
confidence_level=1 named systems in `gaiadr4.bh_two_body_orbit` (the
other 100 rows are lower-confidence or refuted, so they are not clean
positives). Negatives: our 1,335 scored DR4 giants intersected with
`gaiadr4.nss_masses`, keeping 0.3 < m2_lower and m2_upper < 3.0 Msun
(stellar-mass companion): 36 systems, in-selection by construction;
13 of 36 also have fluxratio_lower > 0.01.

Key structural finding: 25/26 positives have null RUWE and null
astrometric_excess_noise in `gaiadr4.gaia_source` — the NSS orbital
solution absorbs the wobble, so known BHs would not enter our
RUWE-selected pipeline at all, and only 1/26 (Gaia-BH3) is inside the
giants selection (log g<3.5, Teff<5500, G<13, parallax 1-20 mas).
13/26 also lack any RV amplitude (faint / no RVS). Pipeline-input
scoring is therefore possible for only 1 positive (Gaia-BH4, score
~0; 1.9-day period, far outside the model's design regime).

Sensitivity scoring: for the 13 positives with an RV amplitude,
substituting the measured photocenter semi-major axis
(`semi_major_axis`) for a0_obs gives median score 0.944
(IQR 0.906-0.988), 11/13 > 0.5 and > 0.63. The two low scorers are
Gaia-BH4 (~0) and Gaia-BH17 (0.29, 21.6-day period, hot primary).
Negatives score median 0.090 (IQR 0.044-0.153), 0/36 > 0.5,
max 0.419; fluxratio-confirmed subset median 0.119, 0/13 > 0.5.
Our final 11 (0.63-0.93) sit with the sensitivity-scored positives
and clear of every negative.

Caveats: scores are rankings, not calibrated probabilities. The
positive sensitivity score uses a different (better) a0 observable
than the pipeline's excess-noise proxy, and positives are mostly
outside the giants selection, so this tests the dark-vs-luminous
branch, not end-to-end pipeline recall. Negatives are conditioned on
passing our RUWE/RV cuts and on having an NSS mass solution, which
may not represent all luminous binaries. Within those limits, the
branch discriminates: known BHs score high, known stellar companions
in the same giants sample score low, with no overlap above 0.5.

## Scoring sensitivity test (2026-12-16)
Rescored all 1,335 giants and the 36 known stellar-companion
negatives changing one judgment call at a time: likelihood scatter
sigma 0.2/0.4/0.5 dex (baseline 0.3), period grid to 2,000 or
10,000 d (baseline 5,000), luminous-branch exponent L = m^3.0 or
m^4.0 (baseline m^3.5). Baseline reproduction matched stored
final-11 scores exactly. Absolute scores move with sigma (final 11
0.74-1.00 at 0.2, 0.47-0.68 at 0.5, only 6/11 above 0.5 there),
confirming ranking, not probability. Separation holds: negatives
stay below 0.5 in every version (max 0.343-0.487), final 11 above
0.5 in all but sigma 0.5, median rank among the 1,335 stays 60-73.
Full table in `docs/scoring-sensitivity.md`; data in
`data/scoring_sensitivity.csv` and
`data/scoring_sensitivity_final11.csv`.

## RV deflation check (2026-12-17)
Two final-11 targets, 6280469001210450816 and 3399225070121831424,
have no epoch RV statistics, so their scores rest on
`rv_amplitude_robust`, which is known to inflate. Rescored both
with the exact forward model, deflating only the amplitude
(baselines 0.818 and 0.674 reproduced). The other nine targets
show amplitude-to-trimmed-range ratios of 1.00-1.30, median 1.09.
At those levels both stay in. 6280469001210450816 is sturdy,
above 0.5 until about 2.58x inflation. 3399225070121831424 is
fragile, below 0.5 past about 1.59x, a level inside the wider
sample tail. It is a winter target (RA 05 42), so one ground
spectrum could check it soonest. Full note in
`docs/rv-deflation-check.md`; data in `data/rv_deflation_check.csv`.

## Review fixes: NSS flagging and ZTF traceability (2026-12-17)
An external review found two inconsistencies. Both are fixed here.
First, three of the final 11 are in `gaiadr4.nss_masses`, not one:
4471086694883222400 (m2_lower 0.57), 4517581502584265088 (0.30),
149587255586055168 (0.36), verified in
`data/followup_list_dr4.csv`. README and PAPER.md now flag all
three. An nss_masses entry means Gaia has an orbital solution
with a lower mass limit below 3 Msun. That deprioritizes a target
but does not rule out a black hole. A near face-on orbit would
reconcile the two.
Second, the ZTF columns in `data/final11_deep_vet.csv` were
misaligned by a float source_id merge. Only 3 of 11 rows were
populated, and those values belonged to other stars. The columns
are rebuilt by string source_id matching from the ZTF light
curves. Five targets have real coverage: 1978830628881236608
(1,726 epochs), 4517581502584265088 (1,037), 4202559665880913024
(1,045), 4471086694883222400 (1,013), 4314199815963422848 (501).
Six have none, recorded as 0 epochs, including
149587255586055168, whose single stray epoch at mag 19.06 is not
the target and is excluded. Summary in
`data/ztf_summary_final11.csv`. This corrects the 2026-12-12
entry above, which described ZTF variability for two targets
that have no ZTF coverage. The WISE columns in
`final11_deep_vet.csv` were misaligned the same way and no local
source table survives, so they are blanked rather than left
wrong. The earlier WISE-colors check stands as logged, but its
per-target values are not traceable in the tracked data.

## Keplerian epoch-RV fits (2026-12-17)

Fitted Keplerians to DR4 epoch RVs for the nine final-11 targets
that have them (`scripts/fit_epoch_rv.py`,
`docs/epoch-rv-fits.md`). Seven have clear short periods,
3.3 to 9.5 days, far below the 50-day scoring grid floor.
Mass functions are 0.003 to 0.091 Msun. Minimum companion
masses are 0.18 to 0.54 Msun. Three fits match Gaia NSS SB1
solutions closely in period, K, and mass function. The
predicted photocenter orbit at minimum mass is 0.01 to
0.05 mas, about 100 times smaller than the observed
astrometric excess noise. The RV companion cannot cause the
wobble. These seven look like close binaries in triples or
blends. That weakens them badly as black-hole candidates.
6639689379969442176 and 5984199172160085504 have no clear
period. Their fits are degenerate at the eccentricity cap.
6280469001210450816 and 3399225070121831424 have no epoch RVs
and were skipped.

## Epoch-RV fits for the two skipped targets (2026-12-17)

Correction to the entry above. 6280469001210450816 and
3399225070121831424 do have epoch RVs. DataLink returns 24 and
22 epochs. They lack `vari_rad_vel_statistics` rows, which is
why they were skipped. 6280469001210450816 fits at P 3.787 d,
K 27.4 km/s, e 0.34, mass function 0.007 Msun, minimum
companion 0.32 Msun. It joins the short-period group and is
weakened the same way. Its `rv_amplitude_robust` equals the
full epoch range, 70.2 km/s, ratio 1.08 against the trimmed
range. 3399225070121831424 fits at P 37.5 d, K 28.8 km/s,
e 0.89, mass function 0.009 Msun, minimum companion 0.37 Msun,
but one epoch at -46.2 km/s carries the range. The other 20
span -14.6 to +1.7 km/s. The fit is degenerate. Its robust
amplitude also equals the full range, 47.9 km/s, ratio 3.47
against the trimmed range, past the 1.59 deflation threshold.
Updated count: eight weakened, three degenerate, none
strengthened. See `docs/epoch-rv-fits.md`.

## NSS solutions for the final 11 (2026-12-17)

Pulled `nss_two_body_orbit`, `nss_masses`, and
`bh_two_body_orbit` for all 11 (`docs/nss-solutions.md`,
`data/nss_solutions_final11.csv`). Only the 3 flagged stars
have NSS entries, all SB1: 4471086694883222400 (P 6.429 d,
K 51.6 km/s, mass function 0.091, m2_lower 0.57),
4517581502584265088 (P 6.775 d, K 31.1, 0.018, 0.30), and
149587255586055168 (P 5.351 d, K 36.5, 0.027, 0.36). They
match our epoch-RV fits closely. `nss_masses` gives only a
lower limit, method `SB1_M1`, no m2 or m2_upper, so NSS does
not formally rule out 3 Msun. It would need sin i of 0.21 to
0.36. The solutions are spectroscopic only. Semi-major axis
and inclination are empty. RUWE and excess noise stay high.
Gaia's solution does not explain the wobble. None of the 11
is in `bh_two_body_orbit`, and the other 8 have no NSS entry
at all. Gaia accepted no astrometric orbit for any of them.

## Goodness-of-fit and grid-edge flags (2026-12-17)

Added per-star diagnostics to the scoring (`docs/goodness-of-fit.md`,
`data/scoring_diagnostics_final11.csv`,
`data/scoring_diagnostics_giants.csv`,
`scripts/scoring_diagnostics.py`). Scores reproduce exactly, max
difference 1.4e-16. All 11 candidates fit well, chi2 0.001 to
0.066, as expected with two observables and two parameters.
Three best fits sit on grid edges: 4471086694883222400 at
m2 = 30 Msun, and 6639689379969442176 and 5984199172160085504
at P = 5,000 d. Of 149 giants scoring above 0.5, 139 fit well,
9 marginal, 1 poor, and 46 have a best fit on a grid edge. The
review's example 4040175782868657152 (RV range 757 km/s, score
0.93) is marginal, chi2 2.75, at the grid corner. The top
scorer overall, 4060286335988636672, scores 1.00 with a poor
fit, chi2 4.28. Normalisation hides bad fits, as the review
said.

## Matched control sample (2026-12-17)

Built controls matched to the candidates, answering the review's
unmatched-control criticism (`docs/matched-controls.md`,
`data/matched_controls.csv`, `scripts/matched_controls.py`).
Controls: 203 giants from the scored 1,335 with NSS SB1
solutions and mass functions below 0.1 Msun, final 11 excluded.
Epoch RVs fetched for all 203. Controls and candidates scored
with the same amplitude, epoch range excluding min and max.
Rescored that way, 3399225070121831424 drops to 0.21 and
5984199172160085504 to 0.20.

False-positive rate rises steeply with RUWE. All controls: 6 of
203 above 0.5 (3.0%). RUWE 3-5: 0 of 111. RUWE 10 or more: 5 of
30 (16.7%, 95% CI 7.3-33.6%), median score 0.329.
Nearest-neighbour matched subset, 16 stars at median RUWE 17.2:
4 of 16 above 0.5 (25%), median score 0.40, max 0.81. That max
is a known SB1, period 18.8 d, mass function 0.026 Msun. It
would rank second on the candidate list. Control score
correlates with log RUWE at 0.71.

Conclusion: the score does not separate candidates from matched
luminous binaries. The original 36-negative separation was an
artefact of low-RUWE controls. Matched samples are small and
intervals wide. Controls also require clean NSS SB1 solutions,
so the true contaminant rate could be higher.

## Project closed: null result (2026-12-17)

The project is closed. No candidate survives.

Summary of the final state. Epoch-RV Keplerian fits
(`docs/epoch-rv-fits.md`) find eight of the 11 candidates are
short-period SB1s, periods 3.3 to 9.5 days, mass functions
0.003 to 0.091 Msun. Their predicted photocenter wobble is
about 100 times smaller than the observed excess noise, so
the RV companion does not cause the astrometric wobble.
Two more candidates, 3399225070121831424 and
5984199172160085504, drop to 0.21 and 0.20 under a consistent
amplitude statistic. One, 6639689379969442176, is degenerate.
Gaia accepted no astrometric orbit for any of the 11
(`docs/nss-solutions.md`).

Matched controls (`docs/matched-controls.md`) show why the
list formed. At RUWE 10 or more, 5 of 30 known low-mass SB1
binaries score above 0.5. Matched to the candidates, 4 of 16
do. The score does not separate candidates from matched
luminous binaries. The original 36-negative separation was an
artefact of unmatched low-RUWE controls.

README.md is rewritten as a completed search with a null
result. PAPER.md is rewritten as a null-result note. The
`mass_flame` column is documented in both as a computed
estimate from GSP-Phot log g and radius, not a FLAME mass.
Missing scripts are noted in the README repo guide: the
sensitivity test, deflation check, ZTF and WISE pulls, and
final-11 assembly have outputs in `data/` and `docs/` but no
committed script.

No further follow-up is planned. Spectroscopy outreach for
this list is not warranted. A future search would need
epoch-RV fitting and NSS mass-function cuts before scoring,
and controls matched on RUWE.
