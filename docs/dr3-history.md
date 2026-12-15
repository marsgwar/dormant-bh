# DR3 era — superseded

This is a short record of the project's first days on Gaia DR3
(December 2026). The DR4 rerun replaced all of it. Nothing here is
a current candidate list. The full dated log is in `../VETTING.md`.

## Three channels

**Astrometric orbits.** Gaia DR3 `nss_two_body_orbit` Orbital
solutions were ranked by mass function. Gaia BH1 came out on top
(f = 11.51 Msun, P = 185.8 d), which validated the approach. The
best unknown, 6281177228434199296, was already refuted by
spectroscopic follow-up. The lesson matches Simon et al. 2026.
Apart from BH1, BH2, and NS1, every DR3 candidate above 2 Msun
that received follow-up had an incorrect Gaia orbit. DR3
astrometric orbits are mined out.

**Spectroscopic binaries.** 42 SB1s had mass function above
3 Msun. Most have hot, massive primaries where a luminous
companion is expected. The best cases were already in Simon
et al.'s refuted sample.

**RUWE plus RV-scatter giants.** 9,407 giants within 1 kpc had
RUWE > 2 and `rv_amplitude_robust` > 10 km/s. A forward model
scored them by comparing dark and luminous companion branches.
After vetting, 28 candidates remained (`../archive/dr3/followup_list.csv`).
None is in Gaia DR4's black-hole table. Four appear in DR4
`nss_masses` with lower limits of 0.26 to 0.96 Msun and were
demoted. The list is superseded.

## Lessons carried into DR4

- Source IDs are not stable between releases. Some DR3 candidates
  have different DR4 IDs. Cross-matching must be positional.
- Measured astrometric excess noise beats a guessed noise scale.
  That fix cut the clean list from 76 to 28.
- Validation on known systems: Gaia BH2 scored 0.54 and BH1
  scored 0.36. BH1 has a main-sequence primary, outside the
  giants design. Refuted candidates scored about 0.000 to 0.005.
  The direction is right. The absolute values are not calibrated.
- Injection-recovery (600 simulations) looked clean. Scores above
  0.5 were 100% true black holes in simulation. The simulation
  shares the model's assumptions, so that is self-consistency
  only.
- Mueller-Horn et al. 2026 (A&A 709, A62) ran an independent
  red-giant search. Only 2 of our 76 follow-up candidates appear
  in their table. Both agree on black-hole mass. Low overlap
  reflects different selection. Most of our candidates were never
  in their parent sample. Scoring their 1,088 candidates with our
  model gave a median of 0.31. On their high-significance subset,
  63% scored above 0.5.

## One survivor of interest

2174128495546481408 was the DR3-era favorite. Its epoch RVs swing
coherently from about -50 to -140 km/s. Its photometry is flat.
It rescores 0.79 in DR4. It falls outside the DR4 giant cuts at
log g = 3.64, so it is not in the final 11. It remains of interest
for spectroscopy.

Archived scripts in `../archive/dr3/` are historical. Some import
`tap` from the current `scripts/` directory, so they no longer run
standalone from the archive folder.
