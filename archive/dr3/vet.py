"""Stage 2 vetting: SIMBAD identity, Gaia spectroscopic solutions, binary_masses."""
import requests, io, pandas as pd
from tap import adql

cand = pd.read_csv("candidates_stage1.csv")
ids = [int(x) for x in cand.source_id if not str(cand.set_index('source_id').loc[x,'known']).strip() or cand.set_index('source_id').loc[x,'known']!=cand.set_index('source_id').loc[x,'known']]
ids = [6281177228434199296,4056403406274320768,1799040342916892928,6642114563320071552]
idlist = ",".join(str(i) for i in ids)

print("== Gaia nss solutions (all types) ==")
print(adql(f"""SELECT source_id, nss_solution_type, period, eccentricity,
  semi_amplitude_primary, center_of_mass_velocity, significance
FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({idlist})""").to_string(index=False))

print("\n== binary_masses ==")
print(adql(f"""SELECT source_id, m1, m2, m2_lower, fluxratio, flag
FROM gaiadr3.binary_masses WHERE source_id IN ({idlist})""").to_string(index=False))

print("\n== astrophysical parameters ==")
print(adql(f"""SELECT source_id, teff_gspphot, logg_gspphot, mh_gspphot,
  radius_gspphot, mass_flame, lum_flame
FROM gaiadr3.astrophysical_parameters WHERE source_id IN ({idlist})""").to_string(index=False))

print("\n== SIMBAD ==")
for _, r in cand.iterrows():
    if int(r.source_id) not in ids: continue
    q = f"SELECT main_id, otype_txt FROM basic JOIN ident ON oidref=oid WHERE id='Gaia DR3 {int(r.source_id)}'"
    resp = requests.get("https://simbad.cds.unistra.fr/simbad/sim-tap/sync",
        params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q}, timeout=120)
    print(int(r.source_id), resp.text.strip().splitlines()[-1] if resp.ok and len(resp.text.strip().splitlines())>1 else "no SIMBAD match")
