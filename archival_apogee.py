"""Archival RV: APOGEE DR17 cone search (SkyServer SQL) per candidate."""
import requests, io, pandas as pd, urllib.parse
top = pd.read_csv("candidates_giants_top200.csv").head(30)
for _, row in top.iterrows():
    sql = f"""SELECT apogee_id, vhelio_avg, vscatter, nvisits FROM apogeeStar
    WHERE ra BETWEEN {row.ra-0.01} AND {row.ra+0.01}
      AND dec BETWEEN {row.dec-0.01} AND {row.dec+0.01}"""
    r = requests.get("https://skyserver.sdss.org/dr17/SkyServerWS/SearchTools/SqlSearch",
        params={"cmd": sql, "format": "csv"}, timeout=120)
    lines = [l for l in r.text.strip().splitlines() if not l.startswith("#")]
    print(int(row.source_id), lines[1:] if len(lines) > 1 else "no APOGEE match")
