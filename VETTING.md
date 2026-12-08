# Stage 2 vetting — 2026-12-08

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
