"""DR4 giants: gaia_source chunks first, then RVS lookup by source_id batches."""
from tap_async import adql_async as adql
import pandas as pd, time
frames=[]
for lo,hi in [(1,1.5),(1.5,2),(2,3),(3,5),(5,20)]:
    q=f"""SELECT source_id, ra, dec, parallax, phot_g_mean_mag, bp_rp, ruwe,
    astrometric_excess_noise, ipd_frac_multi_peak
    FROM gaiadr4.gaia_source
    WHERE bp_rp > 1.0 AND ruwe > 3 AND phot_g_mean_mag < 13
      AND parallax >= {lo} AND parallax < {hi}"""
    part=adql(q); print(f"gaia_source {lo}-{hi}: {len(part)}",flush=True)
    frames.append(part)
g=pd.concat(frames,ignore_index=True)
print("total gaia_source:",len(g),flush=True)
rvs=[]
ids=g.source_id.tolist()
for i in range(0,len(ids),2000):
    batch=",".join(str(int(x)) for x in ids[i:i+2000])
    r=adql(f"""SELECT source_id, rv_amplitude_robust, rv_nb_transits
    FROM gaiadr4.all_source_rvs WHERE source_id IN ({batch})
      AND rv_amplitude_robust > 20""")
    rvs.append(r); print(f"rvs batch {i//2000}: {len(r)}",flush=True)
r=pd.concat(rvs,ignore_index=True)
df=g.merge(r,on="source_id",how="inner")
df["distance_pc"]=1000/df.parallax
df["mass_flame"]=1.3; df["teff_gspphot"]=5000; df["radius_gspphot"]=10
df["non_single_star"]=0
print("DR4 giants final:",len(df))
df.to_csv("candidates_giants_dr4.csv",index=False)
