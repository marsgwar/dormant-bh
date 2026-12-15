import os, time
import numpy as np, pandas as pd
import requests, io
def adql(query):
    r=requests.post("https://gea.esac.esa.int/tap-server/tap/sync",data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":query},timeout=600)
    r.raise_for_status()
    return pd.read_csv(io.StringIO(r.text))
df=pd.read_csv("candidates_giants_dr4.csv")
print("stage2",len(df),flush=True)
os.makedirs("apxp_batches",exist_ok=True)
frames=[]
ids=df.source_id.tolist()
for i in range(0,len(ids),1000):
    out=f"apxp_batches/batch_{i//1000:02d}.csv"
    if os.path.exists(out):
        frames.append(pd.read_csv(out)); continue
    batch=",".join(str(int(x)) for x in ids[i:i+1000])
    for attempt in range(6):
        try:
            r=adql(f"""SELECT source_id, teff_gspphot, logg_gspphot, mh_gspphot, radius_gspphot, distance_gspphot
            FROM gaiadr4.ap_xp WHERE source_id IN ({batch})""")
            break
        except Exception as e:
            print("batch",i//1000,"attempt",attempt,type(e).__name__,str(e)[:120],flush=True); time.sleep(15)
    else:
        raise RuntimeError(f"batch {i//1000} failed")
    r.to_csv(out,index=False); frames.append(r)
    print("batch",i//1000,len(r),flush=True)
ap=pd.concat(frames,ignore_index=True).drop_duplicates("source_id")
print("ap_xp matched",len(ap),"of",len(df),flush=True)
df=df.drop(columns=[c for c in ["mass_flame","teff_gspphot","radius_gspphot","non_single_star"] if c in df]).merge(ap,on="source_id",how="left")
df["mass_flame"]=(10**(df.logg_gspphot-4.438)*df.radius_gspphot**2).clip(0.5,3.0)
print(df[["teff_gspphot","logg_gspphot","radius_gspphot","mass_flame"]].describe().round(2).to_string(),flush=True)
df.to_csv("candidates_giants_dr4_params.csv",index=False)
# forward model v2 scoring
m1=df.mass_flame.fillna(1.3).values
teff=df.teff_gspphot.fillna(5000).values
L1=(df.radius_gspphot.fillna(10).values**2)*(teff/5778)**4
plx=df.parallax.values; amp_obs=df.rv_amplitude_robust.values
a0_obs=df.astrometric_excess_noise.fillna(0.1).values*np.sqrt(2)
m2g=np.geomspace(0.1,30,45); Pg=np.geomspace(50,5000,45)
M2,P=np.meshgrid(m2g,Pg,indexing="ij")
results=[]
for i in range(len(df)):
    a_rel=((P/365.25)**2*(m1[i]+M2))**(1/3); a1=a_rel*M2/(m1[i]+M2)
    K=2*np.pi*a1*1.496e8/(P*86400)*0.87; amp_pred=2*K*0.8
    ll_rv=-0.5*(np.log10(amp_pred/amp_obs[i])/0.3)**2
    a0_dark=a_rel*(M2/(m1[i]+M2))*plx[i]
    L2full=M2**3.5
    a0_lum=a_rel*np.abs(M2/(m1[i]+M2)-L2full/(L1[i]+L2full))*plx[i]
    ll_dark=ll_rv-0.5*(np.log10(np.maximum(a0_dark,1e-3)/a0_obs[i])/0.3)**2
    ll_lum=ll_rv-0.5*(np.log10(np.maximum(a0_lum,1e-3)/a0_obs[i])/0.3)**2
    mx=max(ll_dark.max(),ll_lum.max())
    w_dark=np.exp(ll_dark-mx); w_lum=np.exp(ll_lum-mx)
    post_bh=w_dark[M2>3].sum()/(w_dark.sum()+w_lum.sum())
    wb=np.where(M2>3,w_dark,0)
    m2_med=np.average(M2,weights=wb) if wb.sum()>0 else np.nan
    p_med=np.average(P,weights=wb) if wb.sum()>0 else np.nan
    results.append((post_bh,m2_med,p_med))
res=pd.DataFrame(results,columns=["p_bh","m2_med","p_med_d"])
out=pd.concat([df.reset_index(drop=True),res],axis=1).sort_values("p_bh",ascending=False)
out.to_csv("candidates_giants_dr4_posterior.csv",index=False)
print("p>0.5",(out.p_bh>0.5).sum(),"p>0.9",(out.p_bh>0.9).sum(),flush=True)
print(out.head(30)[["source_id","p_bh","m2_med","p_med_d","rv_amplitude_robust","ruwe","distance_pc","phot_g_mean_mag","teff_gspphot","logg_gspphot","ipd_frac_multi_peak"]].round(2).to_string(index=False),flush=True)
top_id=2174128495546481408
row=out[out.source_id==top_id]
print("TOP CANDIDATE in stage2:",len(row),flush=True)
if len(row): print(row[["source_id","p_bh","m2_med","p_med_d","rv_amplitude_robust","ruwe","parallax"]].to_string(index=False),flush=True)
clean=out[(out.p_bh>0.5)&(out.ipd_frac_multi_peak<=10)]
print("clean p>0.5 ipd<=10:",len(clean),flush=True)
clean.to_csv("followup_list_dr4_precross.csv",index=False)
