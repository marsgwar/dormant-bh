"""Reverse validation: score Mueller-Horn fitcpMass>3 candidates with forward2."""
import numpy as np, pandas as pd
mh = pd.read_csv('mueller_horn_table1.csv', low_memory=False)
mh = mh[pd.to_numeric(mh.GaiaDR3, errors='coerce').notna()].copy()
for c in ['GaiaDR3','fitcpMass','fitPer','MassSigni','RUWE','RVamp','plx','Gmag','Mass','Radius']:
    mh[c] = pd.to_numeric(mh[c], errors='coerce')
cand = mh[mh.fitcpMass > 3].copy()
print("MH candidates fitcpMass>3:", len(cand))

m2g=np.geomspace(0.1,30,45); Pg=np.geomspace(50,5000,45)
M2,P=np.meshgrid(m2g,Pg,indexing="ij")
def score(m1,L1,plx,amp,ruwe,gmag):
    if not np.isfinite(amp) or amp<=0: return np.nan
    sigma_al=0.15*10**(0.2*(gmag-12))
    a0_obs=np.sqrt(max(ruwe**2-1,0.01))*sigma_al*np.sqrt(2)
    a_rel=((P/365.25)**2*(m1+M2))**(1/3); a1=a_rel*M2/(m1+M2)
    K=2*np.pi*a1*1.496e8/(P*86400)*0.87; amp_pred=2*K*0.8
    ll_rv=-0.5*(np.log10(amp_pred/amp)/0.3)**2
    a0_dark=a_rel*(M2/(m1+M2))*plx
    L2=M2**3.5; a0_lum=a_rel*np.abs(M2/(m1+M2)-L2/(L1+L2))*plx
    ll_d=ll_rv-0.5*(np.log10(np.maximum(a0_dark,1e-3)/a0_obs)/0.3)**2
    ll_l=ll_rv-0.5*(np.log10(np.maximum(a0_lum,1e-3)/a0_obs)/0.3)**2
    mx=max(ll_d.max(),ll_l.max()); wd,wl=np.exp(ll_d-mx),np.exp(ll_l-mx)
    return wd[M2>3].sum()/(wd.sum()+wl.sum())

cand['our_score']=[score(r.Mass if np.isfinite(r.Mass) else 1.3,
    (r.Radius if np.isfinite(r.Radius) else 10)**2*0.5,
    r.plx, r.RVamp, r.RUWE, r.Gmag) for r in cand.itertuples()]
print(cand.our_score.describe().round(3).to_string())
print("our score >0.5:", (cand.our_score>0.5).sum(), "/", cand.our_score.notna().sum())
print("their MassSigni>0.9 & our>0.5:", ((cand.MassSigni>0.9)&(cand.our_score>0.5)).sum(),
      "/", (cand.MassSigni>0.9).sum())
cand.to_csv('mh_candidates_scored.csv',index=False)
