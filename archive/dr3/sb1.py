"""Stage 1b: Gaia DR3 spectroscopic binaries (SB1). Mass function
f = P K^3 (1-e^2)^1.5 / (2 pi G); f > 3 Msun => BH-mass companion
(minimum mass, sin i = 1)."""
from tap import adql
import numpy as np, pandas as pd

frames = []
for lo, hi in [(0,10),(10,30),(30,100),(100,300),(300,1000),(1000,10000)]:
    q = f"""
    SELECT o.source_id, o.period, o.eccentricity, o.semi_amplitude_primary,
           o.center_of_mass_velocity, o.significance, o.goodness_of_fit,
           g.ra, g.dec, g.parallax, g.phot_g_mean_mag, g.bp_rp, g.ruwe
    FROM gaiadr3.nss_two_body_orbit AS o
    JOIN gaiadr3.gaia_source AS g ON o.source_id = g.source_id
    WHERE o.nss_solution_type = 'SB1' AND o.semi_amplitude_primary > 30
      AND o.period >= {lo} AND o.period < {hi}
    """
    part = adql(q); print(f"period {lo}-{hi} d, K>30 km/s: {len(part)}")
    frames.append(part)
df = pd.concat(frames, ignore_index=True)
# f/Msun = 1.036e-7 * P(days) * K(km/s)^3 * (1-e^2)^1.5
df["mass_function"] = 1.036e-7 * df.period * df.semi_amplitude_primary**3 * (1-df.eccentricity**2)**1.5
df["distance_pc"] = 1000.0/df.parallax
cand = df[df.mass_function > 3].sort_values("mass_function", ascending=False)
print(f"\nSB1s with f > 3 Msun: {len(cand)}")
print(cand[["source_id","mass_function","period","eccentricity","semi_amplitude_primary",
            "significance","distance_pc","phot_g_mean_mag","bp_rp","ruwe"]].round(2).to_string(index=False))
cand.to_csv("candidates_sb1.csv", index=False)
