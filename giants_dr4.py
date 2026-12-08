"""DR4 giants channel (simplified: color cut instead of ap_xp join)."""
from tap_async import adql_async as adql
import pandas as pd
frames=[]
for lo,hi in [(1,2),(2,3),(3,5),(5,20)]:
    q=f"""
    SELECT g.source_id, g.ra, g.dec, g.parallax, g.phot_g_mean_mag, g.bp_rp,
           g.ruwe, g.astrometric_excess_noise, g.ipd_frac_multi_peak,
           r.rv_amplitude_robust, r.rv_nb_transits
    FROM gaiadr4.gaia_source AS g
    JOIN gaiadr4.all_source_rvs AS r ON g.source_id=r.source_id
    WHERE g.bp_rp > 1.0 AND g.phot_g_mean_mag < 13
      AND g.ruwe > 3 AND r.rv_amplitude_robust > 20
      AND g.parallax >= {lo} AND g.parallax < {hi}
    """
    part=adql(q); print(f"parallax {lo}-{hi}: {len(part)}",flush=True)
    frames.append(part)
df=pd.concat(frames,ignore_index=True)
df["distance_pc"]=1000/df.parallax
df["mass_flame"]=1.3; df["teff_gspphot"]=5000; df["radius_gspphot"]=10
df["non_single_star"]=0
print("DR4 giants:",len(df))
df.to_csv("candidates_giants_dr4.csv",index=False)
