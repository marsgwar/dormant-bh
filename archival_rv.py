"""Archival RV check: GALAH DR3 (DataCentral TAP) cone search per candidate."""
import requests, io, pandas as pd
top = pd.read_csv("candidates_giants_top200.csv").head(30)
def tap(q):
    r = requests.get("https://datacentral.org.au/vo/tap/sync",
        params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q}, timeout=120)
    return pd.read_csv(io.StringIO(r.text)) if r.ok else None
cols = tap("SELECT column_name FROM TAP_SCHEMA.columns WHERE table_name='galah_dr3.main_star'")
print([c for c in cols.column_name if 'rv' in c.lower() or c in ('ra','dec','sobject_id')])
for _, row in top.iterrows():
    q = f"""SELECT sobject_id, rv_galah FROM galah_dr3.main_star
    WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{row.ra},{row.dec},0.005))"""
    df = tap(q)
    n = 0 if df is None else len(df)
    print(int(row.source_id), "GALAH matches:", n, df.rv_galah.tolist() if n else "")
