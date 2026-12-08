# Dormant black-hole candidate search

Four Gaia DR3 channels, built 2026-12-08. All candidates are follow-up
targets, not detections. Details and vetting log in `VETTING.md`.

## Channels

1. **Astrometric orbits** (`pipeline.py`) — nss_two_body_orbit Orbital
   solutions, mass function from Thiele-Innes photocenter. 109,975
   solutions -> 26 with f > 3 Msun -> 5 survivors. Gaia BH1 recovered
   top (validation). Best unknown was already refuted in the literature
   (El-Badry et al. 2022; Simon et al. 2026); rest are luminous-companion
   consistent. DR3 astrometric orbits are mined out.
2. **Spectroscopic SB1s** (`sb1.py`) — 42 with f > 3 Msun; best cases
   already in Simon et al. 2026's refuted sample.
3. **RUWE + RV-scatter giants** (`giants.py`, `forward2.py`) — 9,407
   giants < 1 kpc; grid-integrated posterior P(m2 > 3 Msun) with
   dark-vs-luminous branches, flux dilution, and measured astrometric
   excess noise. Clean follow-up list (`followup_list.csv`): **28
   candidates**, top Gaia DR3 504349247836603648 (score 0.97,
   m2 ~ 17 Msun, P ~ 1,700 d, 771 pc, G = 12.7).

## Validation

- Gaia BH1/BH2 score 0.36/0.54; refuted candidates ~0.000-0.005.
- Injection-recovery: score > 0.5 -> 100% true BH in simulation
  (self-consistency only).
- Mueller-Horn et al. 2026 (A&A 709, A62) overlap: 2 of our candidates
  in their table, both agree BH-mass; reverse scoring agrees 63% on
  their high-significance subset.
- No SIMBAD, GALAH, or APOGEE coverage of top candidates.

## Caveats

Scores are rankings, not probabilities. Huge-RUWE sources may be
resolved doubles (ipd cut applied). Priors flat in log m2 / log P.
Confirmation requires new spectroscopy or Gaia DR4 epoch astrometry.

## Running

`.venv/bin/python pipeline.py` / `sb1.py` / `giants.py` then
`forward2.py`, `followup.py`. Note: Gaia TAP sync truncates at 16,385
rows silently; queries are chunked. VizieR via CfA mirror
(vizier.cfa.harvard.edu) when CDS is down.
