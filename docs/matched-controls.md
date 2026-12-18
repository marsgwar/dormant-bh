# Matched control sample

2026-12-17. Script: `scripts/matched_controls.py`. Output:
`data/matched_controls.csv`, with cached NSS solutions in
`data/matched_controls_nss.csv` and epoch RVs in
`data/matched_controls_epoch_rv.csv`.

## Why

The original negative control was 36 giants with known stellar
companions from `gaiadr4.nss_masses`. Their median score was
0.090 and none scored above 0.5. But they are not matched to the
candidates. Their median RUWE is 4.85 and median excess noise is
0.77 mas. The candidate medians are RUWE 24 and 3.66 mas. Most
controls also used `rv_amplitude_robust`, while candidates used
the trimmed epoch-RV range. A clean separation from unmatched
controls does not show the score works at candidate-like RUWE.

## Design

Controls are giants from the scored 1,335 with a Gaia DR4 NSS SB1
solution and a mass function below 0.1 Msun. The final 11 are
excluded. That gives 203 known spectroscopic binaries from the
same parent sample. A mass function below 0.1 Msun means a
low-mass companion, unless the orbit is nearly face-on. That
caveat applies to any single star. It cannot hold for the sample
as a whole.

Epoch RVs were fetched for all 203 controls. Coverage is
complete. Every control and every candidate is scored with the
same amplitude: the epoch-RV range excluding the minimum and
maximum epoch. This is close to Gaia's trimmed range but not
identical. It trims harder when a star has few epochs. Rescored
this way, two candidates drop sharply: 3399225070121831424 to
0.21 and 5984199172160085504 to 0.20. Both were already
degenerate in the epoch-RV fits. The other nine score 0.57 to
0.93.

The full control set is still not matched. Median RUWE is 4.8,
median excess noise 0.78 mas, median G 11.8, median |b| 15
degrees. Candidate medians are 24, 3.66 mas, G 12.6, |b| 7
degrees. Known SB1s with candidate-like RUWE are rare, because
Gaia usually fits an orbit or the wobble is small. So the
comparison is done by RUWE stratum, plus a nearest-neighbour
matched subset.

## Results

False-positive rates use Wilson 95% intervals. The 0.634
threshold is the lowest original candidate score.

| Sample | n | Median score | Above 0.5 | Above 0.634 |
|---|---|---|---|---|
| Original 36 negatives | 36 | 0.090 | 0 (0-9.6%) | 0 |
| All SB1 controls | 203 | 0.076 | 6, 3.0% (1.4-6.3%) | 2, 1.0% |
| Controls, RUWE 3-5 | 111 | - | 0 (0-3.3%) | 0 |
| Controls, RUWE 5-10 | 62 | - | 1, 1.6% (0.3-8.6%) | 0 |
| Controls, RUWE 10-20 | 22 | - | 2, 9.1% (2.5-27.8%) | 1, 4.5% |
| Controls, RUWE above 20 | 8 | - | 3, 37.5% (13.7-69.4%) | 1, 12.5% |
| Controls, RUWE 10 or more | 30 | 0.329 | 5, 16.7% (7.3-33.6%) | 2, 6.7% |
| Nearest-neighbour matched | 16 | 0.399 | 4, 25% (10-50%) | 2, 12.5% |

The nearest-neighbour subset takes the three closest controls to
each candidate in log RUWE, log excess noise, and G. Sixteen
unique stars result. Their median RUWE is 17.2 and median excess
noise 2.75 mas, close to the candidates. Their median score is
0.40 and the maximum is 0.81. That maximum, 2016104244861155840,
is a known SB1 with period 18.8 d and mass function 0.026 Msun.
It would rank second on the candidate list.

Control score correlates with log RUWE at 0.71 and with log
excess noise at 0.64. The score largely tracks how big the
wobble is. At candidate-like RUWE, known low-mass binaries
score high at a substantial rate.

Eight of the final 11 are themselves proven short-period SB1s
from the epoch-RV fits, with mass functions 0.003 to 0.091
Msun. They are contaminants with candidate-like observables.
They were selected by the pipeline, so they measure
contamination of the list, not a false-positive rate. But they
are the same population the matched controls sample.

## Conclusion

The score does not separate candidates from matched luminous
binaries. It separates them from low-RUWE binaries, which is
what the original control test showed. At RUWE 10 or more, about
one in six known SB1 controls scores above 0.5, and the matched
subset rate is one in four, with wide intervals. High score plus
high RUWE is a common outcome for ordinary binaries, most
likely close binaries in triples or blends where the RV
companion does not cause the wobble.

Limits: the matched samples are small, 30 and 16 stars, so the
intervals are wide. Controls require an NSS SB1 solution, which
selects for cleaner spectroscopic orbits than the candidate
population. The true contaminant rate at candidate-like RUWE
could be higher. The mass-function cut does not formally rule
out a face-on massive companion for any one control.
