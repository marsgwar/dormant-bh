"""Cross-match top-30 giants vs SIMBAD and Gaia NSS solutions.
(VizieR A&A 709/A62 catalog unreachable 2026-12-08: CDS page unavailable.)"""
import requests, pandas as pd
from tap import adql
top = pd.read_csv("candidates_giants_top200.csv").head(30)
ids = ",".join(str(int(x)) for x in top.source_id)
nss = adql(f"""SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit
WHERE source_id IN ({ids})""")
print("Gaia NSS solutions among top 30:")
print(nss.to_string(index=False) if len(nss) else "  none")
print("\nSIMBAD:")
for sid in top.source_id:
    q = f"SELECT main_id, otype_txt FROM basic JOIN ident ON oidref=oid WHERE id='Gaia DR3 {int(sid)}'"
    r = requests.get("https://simbad.cds.unistra.fr/simbad/sim-tap/sync",
        params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q}, timeout=120)
    lines = r.text.strip().splitlines()
    print(int(sid), lines[-1] if r.ok and len(lines) > 1 else "no match")
