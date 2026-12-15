import requests, io, time
import pandas as pd
cand=pd.read_csv("data/followup_list_dr4.csv")
print("vetting",len(cand),flush=True)
def esa(q):
    r=requests.post("https://gea.esac.esa.int/tap-server/tap/sync",data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q},timeout=300)
    r.raise_for_status(); return pd.read_csv(io.StringIO(r.text))
def tap_get(url,q,timeout=120):
    r=requests.get(url,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q},timeout=timeout)
    if not r.ok: raise RuntimeError(f"{r.status_code} {r.text[:120]}")
    return pd.read_csv(io.StringIO(r.text))
rows=[]
for n,(_,row) in enumerate(cand.iterrows()):
    sid=int(row.source_id); rec={"source_id":sid,"p_bh":row.p_bh}
    # neighbor check 11 arcsec, brighter than G+3
    try:
        nb=esa(f"""SELECT source_id, phot_g_mean_mag,
        DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{row.ra},{row.dec}))*3600 AS sep_arcsec
        FROM gaiadr4.gaia_source
        WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{row.ra},{row.dec},0.00306))
        AND source_id <> {sid} AND phot_g_mean_mag < {row.phot_g_mean_mag+3}""")
        rec["n_bright_neighbors_11as"]=len(nb)
        rec["nearest_neighbor_sep_as"]=nb.sep_arcsec.min() if len(nb) else None
        rec["nearest_neighbor_G"]=nb.loc[nb.sep_arcsec.idxmin(),"phot_g_mean_mag"] if len(nb) else None
    except Exception as e: rec["neighbor_err"]=str(e)[:100]
    # SIMBAD cone 5 arcsec via CfA mirror
    try:
        sb=tap_get("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync",
            f"""SELECT main_id, otype_txt FROM basic
            WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{row.ra},{row.dec},0.00139))""")
        rec["simbad"]="; ".join(f"{a} ({b})" for a,b in zip(sb.main_id,sb.otype_txt)) if len(sb) else ""
    except Exception as e: rec["simbad_err"]=str(e)[:100]
    # VSX via VizieR CfA mirror, 30 arcsec
    try:
        vsx=tap_get("https://vizier.cfa.harvard.edu/viz-bin/votable?-source=B/vsx/vsx&-c={}+{}&-c.rs=30&-out.max=5".format(row.ra,row.dec),"",timeout=60) if False else None
    except Exception: pass
    # GALAH DR3 cone
    try:
        g=tap_get("https://datacentral.org.au/vo/tap/sync",
            f"""SELECT sobject_id, rv_galah FROM galah_dr3.main_star
            WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{row.ra},{row.dec},0.005))""")
        rec["galah_matches"]=len(g); rec["galah_rv"]=g.rv_galah.tolist() if len(g) else ""
    except Exception as e: rec["galah_err"]=str(e)[:100]
    rows.append(rec)
    if n%10==0: print(n,sid,rec,flush=True)
out=pd.DataFrame(rows)
out.to_csv("data/vetting_dr4_82.csv",index=False)
print(out.to_string(index=False))
print("with bright neighbor:",(out.n_bright_neighbors_11as>0).sum())
print("with SIMBAD:",(out.simbad.fillna("")!="").sum())
print("with GALAH:",(out.galah_matches>0).sum() if "galah_matches" in out else "err")
