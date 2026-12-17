# RV deflation check

Dec 17, 2026.

Two of the final 11 targets have no epoch RV statistics in DR4.
They are 6280469001210450816 and 3399225070121831424.
Their scores rest on `rv_amplitude_robust`.
That statistic is known to inflate for some stars.
The rescoring of the other candidates used the trimmed epoch RV
range instead.
These two could not be rescored that way.
This check bounds how much that matters.

## Method

Both targets were rescored with the exact forward model in
`scripts/rescore_dr4.py`.
Baseline scores were reproduced first.
They are 0.818 and 0.674.
Then only the RV amplitude input was deflated.
Each assumed inflation factor divides the reported amplitude.
Everything else stayed fixed.

The other nine final-11 targets give the context.
Their `rv_amplitude_robust` to trimmed-range ratios run from
1.00 to 1.30.
The median is 1.09.

## Results

6280469001210450816 scores 0.82 at its reported amplitude of
70.2 km/s.
At 1.09x inflation the score is 0.80.
At 1.30x, the worst ratio among the other nine, it is 0.75.
At 2x it is 0.61.
It stays above 0.5 until inflation reaches about 2.58x.
That corresponds to a true amplitude of about 27 km/s.

3399225070121831424 scores 0.67 at its reported amplitude of
47.9 km/s.
At 1.09x inflation the score is 0.65.
At 1.30x it is 0.58.
At 1.5x it is 0.53.
At 2x it is 0.41.
It drops below 0.5 if inflation exceeds about 1.59x.
That corresponds to a true amplitude below about 30 km/s.

Full numbers are in `data/rv_deflation_check.csv`.

## Reading

At the inflation levels the other nine actually showed, both
targets stay in.
6280469001210450816 is sturdy.
3399225070121831424 is the fragile one.
A 1.6x inflation would knock it out.
That level is well inside the tail seen in the wider giants
sample.
It is also a winter target, at RA 05 42.
One ground spectrum could check it soonest.
