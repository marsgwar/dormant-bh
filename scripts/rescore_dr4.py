import requests,io,time
import numpy as np,pandas as pd
def esa(q):
    r=requests.post("https://gea.esac.esa.int/tap-server/tap/sync",data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q},timeout=600)
    r.raise_for_status(); return pd.read_csv(io.StringIO(r.text))
df=pd.read_csv("candidates_giants_dr4_giants_posterior.csv")
print("giants",len(df),flush=True)
frames=[]; ids=df.source_id.tolist()
for i in range(0,len(ids),500):
    batch=",".join(str(int(x)) for x in ids[i:i+500])
    v=esa(f"""SELECT source_id, num_selected_rv, time_duration_rv, range_rv, trimmed_range_rv, std_dev_rv, abbe_rv
    FROM gaiadr4.vari_rad_vel_statistics WHERE source_id IN ({batch})""")
    frames.append(v); print(i//500,len(v),flush=True)
v=pd.concat(frames).drop_duplicates("source_id")
df=df.merge(v,on="source_id",how="left")
print("vari matched",df.range_rv.notna().sum(),flush=True)
df["amp_used"]=df.trimmed_range_rv.fillna(df.range_rv).fillna(df.rv_amplitude_robust)
# rescore
m1=df.mass_flame.fillna(1.3).values; teff=df.teff_gspphot.fillna(5000).values
L1=(df.radius_gspphot.fillna(10).values**2)*(teff/5778)**4
plx=df.parallax.values; amp_obs=df.amp_used.values
a0_obs=df.astrometric_excess_noise.fillna(0.1).values*np.sqrt(2)
m2g=np.geomspace(0.1,30,45); Pg=np.geomspace(50,5000,45)
M2,P=np.meshgrid(m2g,Pg,indexing="ij"); res=[]
for i in range(len(df)):
    a_rel=((P/365.25)**2*(m1[i]+M2))**(1/3); a1=a_rel*M2/(m1[i]+M2)
    K=2*np.pi*a1*1.496e8/(P*86400)*0.87; amp_pred=2*K*0.8
    ll_rv=-0.5*(np.log10(amp_pred/max(amp_obs[i],1.0))/0.3)**2
    a0_dark=a_rel*(M2/(m1[i]+M2))*plx[i]; L2=M2**3.5
    a0_lum=a_rel*np.abs(M2/(m1[i]+M2)-L2/(L1[i]+L2))*plx[i]
    ll_d=ll_rv-0.5*(np.log10(np.maximum(a0_dark,1e-3)/a0_obs[i])/0.3)**2
    ll_l=ll_rv-0.5*(np.log10(np.maximum(a0_lum,1e-3)/a0_obs[i])/0.3)**2
    mx=max(ll_d.max(),ll_l.max()); wd=np.exp(ll_d-mx); wl=np.exp(ll_l-mx)
    post=wd[M2>3].sum()/(wd.sum()+wl.sum()); wb=np.where(M2>3,wd,0)
    res.append((post,np.average(M2,weights=wb) if wb.sum()>0 else np.nan,np.average(P,weights=wb) if wb.sum()>0 else np.nan))
r=pd.DataFrame(res,columns=["p_bh2","m2_med2","p_med2"])
out=pd.concat([df.reset_index(drop=True),r],axis=1).sort_values("p_bh2",ascending=False)
out.to_csv("candidates_giants_dr4_rescored.csv",index=False)
print("p2>0.5",(out.p_bh2>0.5).sum(),"p2>0.9",(out.p_bh2>0.9).sum())
clean=out[(out.p_bh2>0.5)&(out.ipd_frac_multi_peak<=10)]
print("clean ipd<=10",len(clean))
print(clean.head(30)[["source_id","p_bh","p_bh2","m2_med2","p_med2","rv_amplitude_robust","trimmed_range_rv","range_rv","ruwe","distance_pc","phot_g_mean_mag"]].round(2).to_string(index=False))
clean.to_csv("data/followup_list_dr4_rescored.csv",index=False)
for sid in [4197402548347878016,4294533847906020480,4471086694883222400]:
    row=out[out.source_id==sid]
    if len(row): print(sid,"old",round(row.p_bh.iloc[0],3),"new",round(row.p_bh2.iloc[0],3))
