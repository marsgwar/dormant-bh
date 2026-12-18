# Gaia DR4 NSS solutions for the final 11 (2026-12-17)

## Question

Three of the 11 candidates are in `gaiadr4.nss_masses`.
What are the full NSS solutions?
Do they already constrain the companion mass below 3 Msun?
Does Gaia's own solution explain the astrometric wobble?

## Method

Queried `gaiadr4.nss_two_body_orbit`, `gaiadr4.nss_masses`,
and `gaiadr4.bh_two_body_orbit` for all 11 source_ids.
Also pulled RUWE and astrometric excess noise from
`gaiadr4.gaia_source`.
Data: `data/nss_solutions_final11.csv`.
Our comparison fits: `data/epoch_rv_fits_final11.csv`.

## Results

Only 3 of the 11 have any NSS entry.
All 3 are SB1 solutions in `nss_two_body_orbit`.
All 3 are the same 3 stars in `nss_masses`.
None of the 11 is in `bh_two_body_orbit`.
The other 8 have no NSS solution of any kind.

| source_id | type | P (d) | e | K (km/s) | mass function | m2_lower | significance |
|---|---|---|---|---|---|---|---|
| 4471086694883222400 | SB1 | 6.429 | 0.026 | 51.6 | 0.091 | 0.57 | 21.8 |
| 4517581502584265088 | SB1 | 6.775 | 0.311 | 31.1 | 0.018 | 0.30 | 18.0 |
| 149587255586055168 | SB1 | 5.351 | 0.069 | 36.5 | 0.027 | 0.36 | 15.2 |

The NSS periods, K values, and mass functions match our
epoch-RV fits closely.
Periods agree to better than 0.001 d.
K agrees within 1 km/s.
Mass functions agree to about 0.002 Msun or better.

## Does NSS constrain the mass below 3 Msun?

No, not formally.
`nss_masses` gives only a lower limit on m2 for these stars.
The `m2` and `m2_upper` fields are empty.
The combination method is `SB1_M1`.
That means the lower limit comes from the SB1 mass function
plus a primary mass estimate.
There is no inclination measurement.
An SB1 solution cannot give one.
A 3 Msun companion is not ruled out by the NSS entry alone.
It would need a nearly face-on orbit.
The required sin i values are 0.36, 0.21, and 0.25.
That is possible for one star.
It is not a good bet for all three.
The small mass functions are the real constraint.
They say the RV companion is most likely a low-mass star.

## Does the NSS solution explain the wobble?

No.
These are spectroscopic solutions only.
The `semi_major_axis` and `inclination` fields are empty.
Gaia fitted the RVs and not the astrometry.
The RUWE values stay high: 41.3, 24.3, and 6.7.
The excess noise stays high: 4.5, 2.8, and 5.1 mas.
The SB1 companion cannot cause that wobble.
At minimum mass its predicted photocenter orbit is
0.02 to 0.05 mas.
That is about 100 times too small.
Something else moves the photocenter.
A third body, a blend, or a resolved double are the options.

## Why is there no BH-table entry?

The BH table needs an astrometric orbit.
None of the 11 has one.
Gaia's orbit fitting did not accept an astrometric solution
for any of them.
The wobble is large, 1.8 to 7.2 mas of excess noise.
But excess noise is not an orbit.
A clean Keplerian photocenter orbit at a period under the
DR4 baseline should be fittable.
These wobbles apparently are not clean Keplerian orbits.
Blends and triples produce photocenter motion that does not
fit a single Keplerian well.
Long periods beyond the baseline also fail.
Either way, Gaia found no astrometric orbit to put in the
BH table.
That absence is itself evidence against a simple
dark-companion reading of the wobble.
