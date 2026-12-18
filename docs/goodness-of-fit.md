# Goodness of fit and grid-edge flags

Added 2026-12-17 after an external review pointed out that the
scoring had no goodness-of-fit measure. The score normalises by
the best grid point. A star no grid orbit can match can still
score high. This doc adds the missing diagnostics. The scores
themselves do not change.

## Method

`scripts/forward2.py` now has one scoring function, `score_star`.
It returns the score plus diagnostics. `scripts/scoring_diagnostics.py`
runs it over all 1,335 scored giants using the rescored
amplitudes. Recomputed scores match the stored values exactly.
The largest difference is 1.4e-16.

Diagnostics per star:

- Best-fit chi2. This is the minimum over the grid and both
  branches of ((log10 amp_pred/amp_obs)/0.3)^2 plus
  ((log10 a0_pred/a0_obs)/0.3)^2.
- Best-fit residuals in dex for each observable.
- Best-fit companion mass, period, and branch.
- Grid-edge flags. These mark a best fit at m2 = 0.1 or 30 Msun,
  or at P = 50 or 5,000 days.
- Posterior weight on the grid edges. This catches pile-up that
  a single best-fit point can miss.

Fit quality uses chi2 thresholds. Two observables and two
parameters mean chi2 near 0 is expected when a solution exists.
Good is chi2 at most 1. Marginal is chi2 above 1 and at most 4.
Poor is chi2 above 4. At chi2 = 4 the typical residual is about
0.42 dex. That is a factor of about 2.7 in one observable. No
grid orbit matches both observables that badly unless the star
is outside the model.

## Results for the final 11

All 11 fit well. Chi2 runs from 0.001 to 0.066. That confirms
the review's point. With two observables and two parameters, a
good fit is nearly guaranteed. The score is set by the priors
and the 0.3 dex scatter, not by fit quality.

Three best fits sit on grid edges. The top candidate,
4471086694883222400, fits best at m2 = 30 Msun, the grid
maximum. Its edge weight fraction is 0.083. Two candidates,
6639689379969442176 and 5984199172160085504, fit best at
P = 5,000 days, the grid maximum. Their period-edge weight
fractions are 0.105 and 0.099. These match the review's table.
Full values are in `data/scoring_diagnostics_final11.csv`.

An edge solution means the model wants a mass or period outside
the grid. The score for such a star depends on where the grid
stops. Treat those three scores with extra caution.

## Results for all 1,335 giants

Most stars fit well. 1,311 are good, 19 marginal, and 5 poor.
Among the 149 stars scoring above 0.5, 139 are good, 9
marginal, and 1 poor. Among the 14 above 0.9, 10 are good, 3
marginal, and 1 poor.

Edge solutions are common at high scores. Of the 149 above 0.5,
10 fit best at a mass edge and 43 at a period edge. That is 46
stars with either edge. Of the 14 above 0.9, 7 sit on an edge.
Full values are in `data/scoring_diagnostics_giants.csv`.

The review's example checks out. Star 4040175782868657152 has
an RV range of 757 km/s and scores 0.93. Its best fit is
marginal, chi2 = 2.75, at the corner of the grid. Best-fit mass
is 30 Msun and best-fit period is 50 days, both edges. The
amplitude residual is -0.49 dex. Even the most extreme grid
orbit underpredicts the RV range by a factor of about 3. The
score is high anyway because normalisation hides the bad fit.

The single poor fit above 0.5 is worse. Star 4060286335988636672
has an RV range of 783 km/s, scores 1.00, and has chi2 = 4.28
at m2 = 30 Msun. It is the top scorer in the sample and no grid
orbit matches it.

## Reading

Goodness of fit rarely rejects a star here. That is the
structural weakness the review identified. The useful output is
the edge flags. Nearly a third of high scorers want periods or
masses outside the grid. A future scoring run should widen the
grid, penalise poor fits, or cut edge solutions before ranking.
