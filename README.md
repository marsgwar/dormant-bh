# Dormant black-hole candidate search

A search for dormant (non-accreting) stellar-mass black holes in Gaia
data, built 2026-12-08. Everything here produces *follow-up targets*,
not detections: a candidate is a star whose motion implies a massive,
dark companion, and confirmation requires new spectroscopy.

## What we did

We ran three independent channels over Gaia DR3:

1. **Astrometric orbits** (`pipeline.py`). From the non-single-star
   Orbital solutions we computed each photocenter semi-major axis
   (Thiele–Innes) and mass function. Of 109,975 solutions, 26 had
   f > 3 M☉ and 5 survived quality cuts. Gaia BH1 — the nearest known
   dormant black hole — came out on top, which validates the method.
   The best *unknown* candidate turned out to have been refuted
   already by spectroscopic follow-up (El-Badry et al. 2022; Simon
   et al. 2026), and the rest are consistent with luminous companions.
   Conclusion: DR3 astrometric orbits are mined out.

2. **Spectroscopic SB1s** (`sb1.py`). 42 single-lined spectroscopic
   binaries have mass functions above 3 M☉, but the best cases are
   already in Simon et al. 2026's refuted sample, and most primaries
   are hot B/Be stars where the mass function misleads.

3. **RUWE + RV-scatter giants** (`giants.py`, `forward2.py`). This is
   the productive channel. For 9,407 red giants within 1 kpc showing
   both astrometric excess (RUWE) and radial-velocity scatter, we
   computed a grid-integrated posterior P(companion > 3 M☉) from a
   forward model with dark-vs-luminous companion branches, flux
   dilution, and the measured astrometric excess noise. After cutting
   likely resolved doubles (image-parameter diagnostics) and sources
   with existing orbit solutions, the clean list had **28 candidates**
   (`followup_list.csv`), headed by Gaia DR3 504349247836603648
   (score 0.97, companion ~17 M☉, period ~1,700 d, 771 pc).

## How much to trust it

- The scorer ranks known systems sensibly: Gaia BH2 scores 0.54,
  BH1 0.36 (it falls outside the giants design), and refuted
  candidates score ~0.000–0.005.
- Injection–recovery in simulation: candidates scoring above 0.5 were
  always true black holes — but the simulation shares the model's
  assumptions, so this is self-consistency, not calibration. Scores
  are rankings, not probabilities.
- Cross-check against Mueller-Horn et al. 2026 (A&A 709, A62), an
  independent red-giant search: only 2 of our 76 pre-cut candidates
  appear in their table (different selection), but both agree on a
  black-hole-mass companion; scoring their high-significance subset
  with our model agrees 63% of the time.
- No archival spectra exist for the top candidates (SIMBAD, GALAH,
  APOGEE all empty), so nothing further could be vetted from archives.

## Where it stands: Gaia DR4

Gaia DR4 was released 2026-12-02, with 66 months of data (vs DR3's 34)
and a dedicated `bh_two_body_orbit` table of 126 systems. Checking our
28 candidates against it: **none is in the DR4 black-hole table**, and
four appear in DR4 `nss_masses` with companion lower bounds of
0.26–0.96 M☉ — luminous companions, demoted. The DR3 candidate list
should therefore be treated as superseded.

## Next steps

1. **Rerun all channels natively on DR4** once the archives recover
   from post-release load (as of 2026-12-08, ESA TAP sync queries time
   out, async jobs abort, and the Heidelberg mirror disconnects).
   Scripts are ready: `giants_dr4.py` (chunked `gaia_source` queries
   plus RVS lookups by source_id) and `tap_async.py`. DR4's longer
   baseline should shrink the false-positive rate that killed the DR3
   astrometric candidates.
2. **Score the DR4 `bh_two_body_orbit` table** with our forward model
   as an additional validation set, and check which of the 126 systems
   are new versus already known.
3. **Model improvements** if the rerun warrants them: marginalise over
   eccentricity and inclination, and replace the flat log priors with
   physical ones.
4. **Spectroscopic follow-up** of whatever survives — the only route
   from candidate to confirmation.

## Running

`.venv/bin/python pipeline.py` / `sb1.py` / `giants.py`, then
`forward2.py`, `followup.py`. Practical notes: Gaia TAP sync truncates
silently at 16,385 rows, so queries are chunked; use the CfA VizieR
mirror (vizier.cfa.harvard.edu) when CDS is down. The full dated
vetting log is in `VETTING.md`.
