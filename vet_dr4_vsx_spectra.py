import requests, time
import pandas as pd
base="/home/hatch/workspace/projects/dormant-bh/"
cand=pd.read_csv(base+"followup_list_dr4.csv")
vet=pd.read_csv(base+"vetting_dr4_82.csv")
def query(src,ra,dec,rs):
    u=f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source={src}&-c={ra}+{dec}&-c.rs={rs}&-out.max=5&-out.add=_r"
    for attempt in range(3):
        try:
            r=requests.get(u,timeout=60); r.raise_for_status()
            lines=[l for l in r.text.splitlines() if l and not l.startswith("#")]
            if len(lines)<3: return []
            hdr=[h.strip() for h in lines[0].split("\t")]
            rows=[]
            for l in lines[3:]:
                vals=[v.strip() for v in l.split("\t")]
                rows.append(dict(zip(hdr,vals)))
            return rows
        except Exception as e:
            if attempt==2: raise
            time.sleep(2)
rows=[]
for n,(_,row) in enumerate(cand.iterrows()):
    rec={"source_id":int(row.source_id),"p_bh":row.p_bh}
    try:
        vsx=query("B/vsx/vsx",row.ra,row.dec,15)
        rec["vsx_matches"]=len(vsx)
        rec["vsx"]="; ".join(f"{v.get('Name','')} {v.get('Type','')} sep={v.get('_r','')}as P={v.get('Period','')}" for v in vsx)
    except Exception as e: rec["vsx_err"]=str(e)[:80]
    try:
        ap=query("III/286/catalog",row.ra,row.dec,10)
        rec["apogee_matches"]=len(ap)
        rec["apogee"]="; ".join(f"{a.get('APOGEE','')} sep={a.get('_r','')}as Vhelio={a.get('Vhelio','')} Nvis={a.get('Nvis','')}" for a in ap)
    except Exception as e: rec["apogee_err"]=str(e)[:80]
    try:
        la=query("V/162/dr11l",row.ra,row.dec,10)
        rec["lamost_matches"]=len(la)
        rec["lamost"]="; ".join(f"{a.get('LAMOST','')} sep={a.get('_r','')}as RV={a.get('RV','')}" for a in la)
    except Exception as e: rec["lamost_err"]=str(e)[:80]
    rows.append(rec)
    if n%10==0: print(n,rec,flush=True)
out=pd.DataFrame(rows)
out.to_csv(base+"vetting_dr4_vsx_apogee_lamost.csv",index=False)
print(out.to_string(index=False))
for c in ["vsx_matches","apogee_matches","lamost_matches"]:
    print(c,(out[c]>0).sum() if c in out else "err")
