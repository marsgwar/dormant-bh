# Dormant black-hole candidate search

Stage 1 pipeline following El-Badry et al. 2022 (Gaia BH1,
doi:10.1093/mnras/stac3140): Gaia DR3 `nss_two_body_orbit` Orbital solutions,
photocenter semi-major axis from Thiele-Innes elements, astrometric mass
function f = a1^3/P^2. Candidates have f > 3 Msun (above the neutron-star
ceiling) plus orbit/parallax quality cuts.

Run: `.venv/bin/python pipeline.py` -> `candidates_stage1.csv`.
Note: Gaia TAP sync truncates at 16385 rows silently; queries are chunked
by period. Gaia BH1 is recovered as the top candidate (validation).

Stage 2 (TODO): archival RV vetting (APOGEE/GALAH/LAMOST cross-match,
triple rejection). Stage 3: targeted RV follow-up proposals.
