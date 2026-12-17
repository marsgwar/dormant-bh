# Scoring sensitivity test

Dec 16, 2026.

Question: does the ranking survive changing the judgment calls in the
forward score?

Method: rescored all 1,335 DR4 giants and the 36 known
stellar-companion negatives from the Dec 15 known-binary test. One
knob changed at a time. The knobs were the likelihood scatter sigma,
the period grid upper limit, and the luminous-branch mass-luminosity
exponent. Baseline reproduction matched the stored final-11 scores
exactly.

## Results

| Config | Giants >0.5 | Final 11 range | Final 11 >0.5 | Negatives median | Negatives max | Negatives >0.5 |
|---|---|---|---|---|---|---|
| sigma 0.20 dex | 185 | 0.74–1.00 | 11/11 | 0.039 | 0.462 | 0/36 |
| sigma 0.30 (baseline) | 149 | 0.63–0.93 | 11/11 | 0.090 | 0.419 | 0/36 |
| sigma 0.40 dex | 103 | 0.54–0.81 | 11/11 | 0.129 | 0.377 | 0/36 |
| sigma 0.50 dex | 60 | 0.47–0.68 | 6/11 | 0.153 | 0.343 | 0/36 |
| Period grid to 2,000 d | 195 | 0.73–0.95 | 11/11 | 0.105 | 0.487 | 0/36 |
| Period grid to 10,000 d | 122 | 0.54–0.92 | 11/11 | 0.083 | 0.400 | 0/36 |
| L = m^3.0 | 148 | 0.62–0.92 | 11/11 | 0.090 | 0.436 | 0/36 |
| L = m^4.0 | 150 | 0.62–0.94 | 11/11 | 0.089 | 0.408 | 0/36 |

## Reading

The absolute scores move a lot with sigma. That confirms the score
is a ranking, not a calibrated probability.

The separation does not move. The known stellar binaries stay below
0.5 under every setting tried. The final 11 stay above 0.5 except at
the widest scatter, sigma 0.5, where 6 of 11 remain above and the
median is 0.50. Their median rank among the 1,335 giants stays
between 60 and 73 in every version. Relative order is stable even
when values compress.

Data: `data/scoring_sensitivity.csv`,
`data/scoring_sensitivity_final11.csv`.
