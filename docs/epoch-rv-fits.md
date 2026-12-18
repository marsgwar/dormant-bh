# Keplerian fits to epoch RVs (2026-12-17)

## Question

The scoring used only the RV range. It assumed periods of 50 to
5,000 days. What periods do the epoch RVs actually show, and what
mass functions follow?

## Method

Epoch RVs come from the DR4 DataLink product
`EPOCH_PARAMETERS_RVS_SINGLE`. Only epochs with
`rv_validity_flag` true are fitted. No target has double-lined
epoch parameters. All 11 candidates have epoch RVs. Two of them,
6280469001210450816 and 3399225070121831424, lack
`vari_rad_vel_statistics` rows, which is why they were skipped in
the first run of this analysis. That skip was wrong. DataLink
returns 24 and 22 epochs for them.

Each star gets a weighted circular-orbit periodogram over periods
of 2 to 5,000 days. The top peaks seed Keplerian fits
(P, K, e, omega, phase, gamma) by Nelder-Mead. The mass function
is f = P K^3 (1-e^2)^1.5 / (2 pi G). Minimum companion mass
solves (m2 sin i)^3 / (m1+m2)^2 = f at sin i = 1, with m1 from
`data/final11_deep_vet.csv`. It is a lower bound, not a mass.
Script: `scripts/fit_epoch_rv.py`. Data:
`data/epoch_rv_final11.csv`, `data/epoch_rv_fits_final11.csv`.

## Results

| source_id | N | P (d) | K (km/s) | e | f (Msun) | min m2 (Msun) | red. chi2 | rms (km/s) |
|---|---|---|---|---|---|---|---|---|
| 4471086694883222400 | 34 | 6.429 | 51.5 | 0.02 | 0.091 | 0.54 | 2.7 | 12.2 |
| 6280469001210450816 | 24 | 3.787 | 27.4 | 0.34 | 0.007 | 0.32 | 7.1 | 10.0 |
| 1978830628881236608 | 46 | 3.31 | 40.0 | 0.73 | 0.007 | 0.18 | 7.6 | 16.2 |
| 4517581502584265088 | 34 | 6.776 | 31.1 | 0.31 | 0.018 | 0.27 | 1.5 | 6.1 |
| 149587255586055168 | 19 | 5.351 | 37.4 | 0.09 | 0.029 | 0.32 | 4.6 | 3.9 |
| 1924615939585270784 | 33 | 9.466 | 31.0 | 0.12 | 0.029 | 0.54 | 12.1 | 14.3 |
| 4202559665880913024 | 23 | 5.552 | 34.6 | 0.42 | 0.018 | 0.26 | 7.4 | 13.7 |
| 3399225070121831424 | 21 | 37.5 | 28.8 | 0.89 | 0.009 | 0.37 | 1.3 | 3.3 |
| 6639689379969442176 | 30 | 120.4 | 26.9 | 0.92 | 0.015 | 0.43 | 1.0 | 3.1 |
| 5984199172160085504 | 10 | 8.0 | 9.5 | 0.92 | 0.000 | 0.03 | 0.3 | 2.3 |
| 4314199815963422848 | 16 | 5.550 | 18.3 | 0.15 | 0.003 | 0.26 | 4.4 | 5.3 |

Eight stars have clear short periods, 3.3 to 9.5 days. That is far
below the scoring grid, which started at 50 days. Their mass
functions are 0.003 to 0.091 Msun. Minimum companion masses are
0.18 to 0.54 Msun. These are close stellar binaries unless the
orbits are near face-on. A 3 Msun companion would need
sin i of 0.15 to 0.36.

Three fits match Gaia's own NSS SB1 solutions closely.
4471086694883222400: P 6.429 d, K 51.5 against NSS 6.429 d,
51.6 km/s. 4517581502584265088: 6.776 d, 31.1 against 6.775 d,
31.1. 149587255586055168: 5.351 d, 37.4 against 5.351 d, 36.5.
Mass functions agree to the third decimal. The fitting works.

## The astrometry does not match these orbits

A 6-day orbit is tiny on the sky. The predicted photocenter
semimajor axis at minimum companion mass is 0.01 to 0.05 mas for
the seven short-period stars. The observed astrometric excess
noise, times sqrt(2), is 2.5 to 7.3 mas. That is about 100 times
larger. The RV companion cannot be causing the astrometric
wobble. The wobble needs another cause: a wider third body, a
blend, or a resolved double. The scoring assumed one companion
causes both signals. For these seven stars that assumption fails.

## Caveats

Fit quality is poor against the reported RV errors. Reduced
chi2 runs 1.5 to 12 for the short-period stars. Residual rms is
4 to 16 km/s against median errors of 2 to 6 km/s. Extra jitter
of 3 to 15 km/s is needed. Periods are still sharply peaked for
five stars. The second periodogram peak is worse by delta chi2
of 90 or more. Two are alias-prone: 1978830628881236608
(2.36 d and 3.31 d peaks within delta chi2 5) and
4202559665880913024 (delta chi2 12). Their K and e are not
reliable. Bootstrap period spreads are tiny because refits start
at the best period. They do not test aliasing.

Three stars have no clear period. 6639689379969442176 and
5984199172160085504 fit only with eccentricity at the 0.92 cap.
Their periodograms are nearly flat. Those rows are degenerate
fits, not detections. 5984199172160085504 has only 10 epochs.
3399225070121831424 fits at 37.5 days with e = 0.89, but the fit
rests on one extreme epoch at -46.2 km/s. The other 20 epochs span
only -14.6 to +1.7 km/s. Its second periodogram peak is worse by
delta chi2 of only 1.1. That row is also degenerate.

For the two late-fetched stars, `rv_amplitude_robust` equals the
full epoch range exactly: 70.2 and 47.9 km/s. There was no
inflation against the full range. Against a 5 to 95 percentile
trimmed range the ratios are 1.08 for 6280469001210450816 and
3.47 for 3399225070121831424. The second ratio is large because
one epoch carries the whole range. It passes the 1.59 deflation
threshold in `docs/rv-deflation-check.md`, so that candidate was
fragile exactly as flagged. 6280469001210450816 stays under its
2.58 threshold, but its 3.787-day period weakens it anyway.

K agrees with half the trimmed RV range to about 20 percent for
the seven short-period stars. The scoring median periods,
650 to 1,250 days, are wrong by two orders of magnitude.

## Reading

This weakens eight of the 11 candidates badly. They are
close binaries with small mass functions, and their astrometric
wobble is unexplained by the RV orbit. They look like triples or
blends, which is the contaminant class the controls did not
cover. The three degenerate fits, 6639689379969442176,
5984199172160085504, and 3399225070121831424, are neither
confirmed nor killed. No candidate is strengthened.
Spectroscopy is still the deciding test, but the target list
needs rethinking first.
