"""Improvements: (3) double-star rejection via ipd_frac_multi_peak for top
candidates; (1) injection-recovery calibration of forward2 score."""
import numpy as np, pandas as pd
from tap import adql

top = pd.read_csv("candidates_giants_top200.csv")
ids = ",".join(str(int(x)) for x in top.source_id.head(50))
ipd = adql(f"""SELECT source_id, ipd_frac_multi_peak, ipd_frac_odd_win,
  phot_bp_rp_excess_factor FROM gaiadr3.gaia_source WHERE source_id IN ({ids})""")
merged = top.head(50).merge(ipd, on="source_id", how="left")
print("top-50 ipd_frac_multi_peak > 10 (likely doubles):",
      (merged.ipd_frac_multi_peak > 10).sum(), "/", len(merged))
print(merged[["source_id","p_bh","ruwe","ipd_frac_multi_peak"]].head(15).round(2).to_string(index=False))

# --- injection-recovery ---
rng = np.random.default_rng(7)
m2g = np.geomspace(0.1,30,45); Pg = np.geomspace(50,5000,45)
M2,P = np.meshgrid(m2g,Pg,indexing="ij")
def score(m1,L1,plx,amp_obs,a0_obs):
    a_rel=((P/365.25)**2*(m1+M2))**(1/3); a1=a_rel*M2/(m1+M2)
    K=2*np.pi*a1*1.496e8/(P*86400)*0.87; amp_pred=2*K*0.8
    ll_rv=-0.5*(np.log10(amp_pred/amp_obs)/0.3)**2
    a0_dark=a_rel*(M2/(m1+M2))*plx
    L2=M2**3.5; a0_lum=a_rel*np.abs(M2/(m1+M2)-L2/(L1+L2))*plx
    ll_d=ll_rv-0.5*(np.log10(np.maximum(a0_dark,1e-3)/a0_obs)/0.3)**2
    ll_l=ll_rv-0.5*(np.log10(np.maximum(a0_lum,1e-3)/a0_obs)/0.3)**2
    mx=max(ll_d.max(),ll_l.max()); wd,wl=np.exp(ll_d-mx),np.exp(ll_l-mx)
    return wd[M2>3].sum()/(wd.sum()+wl.sum())

rows=[]
for trial in range(600):
    is_bh = trial % 2 == 0
    m1 = rng.uniform(0.9,2.0); L1 = rng.uniform(50,500); plx = rng.uniform(1,3)
    m2 = rng.uniform(4,15) if is_bh else rng.uniform(0.3,2.5)
    Ptrue = 10**rng.uniform(np.log10(100),np.log10(3000))
    a_rel=((Ptrue/365.25)**2*(m1+m2))**(1/3); a1=a_rel*m2/(m1+m2)
    sini=np.sqrt(1-rng.uniform(0,1)**2)
    K=2*np.pi*a1*1.496e8/(Ptrue*86400)*sini
    amp=2*K*0.8*10**rng.normal(0,0.15)
    if amp < 10: continue
    L2 = 0 if is_bh else m2**3.5
    a0=a_rel*abs(m2/(m1+m2)-L2/(L1+L2))*plx*10**rng.normal(0,0.15)
    rows.append((is_bh, score(m1,L1,plx,amp,a0)))
sim=pd.DataFrame(rows,columns=["is_bh","score"])
for lo,hi in [(0,0.1),(0.1,0.5),(0.5,0.9),(0.9,1.01)]:
    s=sim[sim.score.between(lo,hi)]
    print(f"score {lo}-{hi}: n={len(s)}, true BH fraction={s.is_bh.mean():.2f}" if len(s) else f"score {lo}-{hi}: n=0")
sim.to_csv("archive/dr3/injection_recovery.csv",index=False)
