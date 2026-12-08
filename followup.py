"""Clean follow-up list: p_bh>0.5, ipd_frac_multi_peak<=10, no NSS SB1."""
import pandas as pd
from tap import adql
df = pd.read_csv("candidates_giants_posterior.csv")
cand = df[df.p_bh > 0.5].sort_values("p_bh", ascending=False)
print("p_bh>0.5:", len(cand))
ids = ",".join(str(int(x)) for x in cand.source_id)
ipd = adql(f"""SELECT source_id, ipd_frac_multi_peak FROM gaiadr3.gaia_source
WHERE source_id IN ({ids})""")
nss = adql(f"""SELECT source_id, nss_solution_type FROM gaiadr3.nss_two_body_orbit
WHERE source_id IN ({ids})""")
cand = cand.drop(columns=[c for c in cand.columns if c=="ipd_frac_multi_peak"]).merge(ipd, on="source_id", how="left")
cand["has_nss"] = cand.source_id.isin(nss.source_id)
clean = cand[(cand.ipd_frac_multi_peak <= 10) & (~cand.has_nss)]
print("after double-star + NSS cuts:", len(clean))
print(clean[["source_id","p_bh","m2_med","p_med_d","distance_pc","phot_g_mean_mag",
"ruwe","rv_amplitude_robust","ipd_frac_multi_peak"]].round(2).to_string(index=False))
clean.to_csv("followup_list.csv", index=False)
