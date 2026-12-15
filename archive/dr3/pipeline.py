"""Dormant black-hole candidates, stage 1: Gaia DR3 astrometric binaries.

Method of El-Badry et al. 2022 (Gaia BH1): from nss_two_body_orbit 'Orbital'
solutions compute the photocenter semi-major axis a0 from Thiele-Innes
elements, convert to AU with the parallax, and form the astrometric mass
function f = a1^3 / P^2 (Msun, a1 in AU, P in yr), a lower bound on the
companion mass (for a dark companion, a0 = a1). f > 3 Msun cannot be a
neutron star. Survivors need archival-RV vetting (stage 2).
"""
from tap import adql
import numpy as np, pandas as pd

KNOWN = {4373465352415301632: "Gaia BH1", 5870569352741639680: "Gaia BH2"}

# TAP sync truncates silently; chunk by period to stay under the row cap
frames = []
for lo, hi in [(0,100),(100,150),(150,200),(200,250),(250,300),(300,400),(400,500),(500,650),(650,800),(800,1000),(1000,1300),(1300,1600),(1600,10000)]:
    q = f"""
    SELECT o.source_id, o.period, o.eccentricity, o.inclination, o.significance,
           o.goodness_of_fit, o.efficiency,
           o.a_thiele_innes, o.b_thiele_innes, o.f_thiele_innes, o.g_thiele_innes,
           g.ra, g.dec, g.parallax, g.parallax_error, g.phot_g_mean_mag,
           g.bp_rp, g.ruwe, g.phot_bp_rp_excess_factor, g.radial_velocity,
           g.radial_velocity_error, g.rv_nb_transits, g.non_single_star
    FROM gaiadr3.nss_two_body_orbit AS o
    JOIN gaiadr3.gaia_source AS g ON o.source_id = g.source_id
    WHERE o.nss_solution_type = 'Orbital'
      AND g.parallax > 0.5 AND g.phot_g_mean_mag < 16
      AND o.period >= {lo} AND o.period < {hi}
    """
    part = adql(q)
    print(f"  period {lo}-{hi} d: {len(part)} rows")
    frames.append(part)
df = pd.concat(frames, ignore_index=True)
print(f"Orbital solutions (parallax>0.5mas, G<16): {len(df)}")

A,B,F,G = df.a_thiele_innes, df.b_thiele_innes, df.f_thiele_innes, df.g_thiele_innes
# a0 from Thiele-Innes: a0^2 = (u+v)/2, u=A^2+B^2+F^2+G^2, v=2(AG-BF)... sign-safe form
X, Y = A**2 + B**2, F**2 + G**2
df["a0_mas"] = np.sqrt((X + Y)/2 + np.sqrt(((X - Y)/2)**2 + (A*F + B*G)**2))
df["a1_au"] = df.a0_mas / df.parallax
df["mass_function"] = df.a1_au**3 / (df.period/365.25)**2
df["parallax_snr"] = df.parallax / df.parallax_error
df["distance_pc"] = 1000.0 / df.parallax
df["known"] = df.source_id.map(KNOWN).fillna("")

bh1 = df[df.known == "Gaia BH1"]
if len(bh1):
    r = bh1.iloc[0]
    print(f"check Gaia BH1: f={r.mass_function:.2f} Msun, P={r.period:.1f} d, "
          f"e={r.eccentricity:.3f}, d={r.distance_pc:.0f} pc, sig={r.significance:.0f}")

cand = df[df.mass_function > 3].copy()
print(f"\nmass function > 3 Msun: {len(cand)}")
cuts = {
    "period 50-2000 d": cand.period.between(50, 2000),
    "eccentricity < 0.9": cand.eccentricity < 0.9,
    "significance > 10": cand.significance > 10,
    "parallax SNR > 10": cand.parallax_snr > 10,
    "goodness_of_fit < 10": cand.goodness_of_fit < 10,
}
keep = pd.Series(True, index=cand.index)
for name, mask in cuts.items():
    print(f"  {name}: {mask.sum()}/{len(cand)} pass")
    keep &= mask
surv = cand[keep].sort_values("mass_function", ascending=False)
print(f"\nsurvivors: {len(surv)}")
cols = ["source_id","known","mass_function","period","eccentricity","inclination",
        "distance_pc","phot_g_mean_mag","bp_rp","ruwe","radial_velocity","rv_nb_transits"]
print(surv[cols].round(2).to_string(index=False))
surv.to_csv("candidates_stage1.csv", index=False)
cand.to_csv("candidates_raw.csv", index=False)
