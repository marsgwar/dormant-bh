"""Known-binary validation of forward2 model in DR4 (2026-12-15).
Positives: gaiadr4.bh_two_body_orbit confidence_level=1 (26 named BHs).
Negatives: our 1,335 scored DR4 giants that are in gaiadr4.nss_masses with
0.3<m2_lower and m2_upper<3.0 (stellar-mass companion; fluxratio noted).
Scoring identical to rescore_dr4.py.
"""
import requests, io, time
import numpy as np, pandas as pd

def esa(q, tries=5):
    for i in range(tries):
        try:
            r = requests.post("https://gea.esac.esa.int/tap-server/tap/sync",
                data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q}, timeout=300)
            if r.status_code == 200:
                return pd.read_csv(io.StringIO(r.text))
            print("status", r.status_code, flush=True)
        except Exception as e:
            print(type(e).__name__, flush=True)
        time.sleep(20)
    raise RuntimeError("ESA query failed")

def batched(ids, template, n=500):
    frames = []
    ids = [int(x) for x in ids]
    for i in range(0, len(ids), n):
        batch = ",".join(str(x) for x in ids[i:i+n])
        frames.append(esa(template.format(batch=batch)))
        print(template.split("FROM")[1].split()[0], i//n, len(frames[-1]), flush=True)
    return pd.concat(frames, ignore_index=True).drop_duplicates("source_id")

def score(df):
    m1 = df.mass_flame.fillna(1.3).values
    teff = df.teff_gspphot.fillna(5000).values
    L1 = (df.radius_gspphot.fillna(10).values**2) * (teff/5778)**4
    plx = df.parallax.values; amp_obs = df.amp_used.values
    a0_obs = df.astrometric_excess_noise.fillna(0.1).values * np.sqrt(2)
    m2g = np.geomspace(0.1, 30, 45); Pg = np.geomspace(50, 5000, 45)
    M2, P = np.meshgrid(m2g, Pg, indexing="ij"); res = []
    for i in range(len(df)):
        a_rel = ((P/365.25)**2 * (m1[i]+M2))**(1/3); a1 = a_rel*M2/(m1[i]+M2)
        K = 2*np.pi*a1*1.496e8/(P*86400)*0.87; amp_pred = 2*K*0.8
        ll_rv = -0.5*(np.log10(amp_pred/max(amp_obs[i], 1.0))/0.3)**2
        a0_dark = a_rel*(M2/(m1[i]+M2))*plx[i]; L2 = M2**3.5
        a0_lum = a_rel*np.abs(M2/(m1[i]+M2) - L2/(L1[i]+L2))*plx[i]
        ll_d = ll_rv - 0.5*(np.log10(np.maximum(a0_dark,1e-3)/a0_obs[i])/0.3)**2
        ll_l = ll_rv - 0.5*(np.log10(np.maximum(a0_lum,1e-3)/a0_obs[i])/0.3)**2
        mx = max(ll_d.max(), ll_l.max())
        wd = np.exp(ll_d-mx); wl = np.exp(ll_l-mx)
        res.append(wd[M2>3].sum()/(wd.sum()+wl.sum()))
    return np.array(res)

# --- positives ---
bh = esa("SELECT source_id, gaia_black_hole_name, confidence_level, m2, m2_lower, fluxratio, period, semi_major_axis, semi_amplitude_primary "
         "FROM gaiadr4.bh_two_body_orbit WHERE confidence_level=1")
print("positives", len(bh), flush=True)
ids = bh.source_id.tolist()
gs = batched(ids, "SELECT source_id, parallax, phot_g_mean_mag, ruwe, astrometric_excess_noise, ipd_frac_multi_peak "
                  "FROM gaiadr4.gaia_source WHERE source_id IN ({batch})")
ap = batched(ids, "SELECT source_id, teff_gspphot, logg_gspphot, radius_gspphot "
                  "FROM gaiadr4.ap_xp WHERE source_id IN ({batch})")
rv = batched(ids, "SELECT source_id, rv_amplitude_robust FROM gaiadr4.all_source_rvs WHERE source_id IN ({batch})")
vari = batched(ids, "SELECT source_id, num_selected_rv, range_rv, trimmed_range_rv "
                    "FROM gaiadr4.vari_rad_vel_statistics WHERE source_id IN ({batch})")
pos = bh.merge(gs, on="source_id", how="left").merge(ap, on="source_id", how="left") \
        .merge(rv, on="source_id", how="left").merge(vari, on="source_id", how="left")
pos["mass_flame"] = (10**(pos.logg_gspphot-4.438) * pos.radius_gspphot**2).clip(0.5, 3.0)
pos["amp_used"] = pos.trimmed_range_rv.fillna(pos.range_rv).fillna(pos.rv_amplitude_robust)
pos["amp_source"] = np.where(pos.trimmed_range_rv.notna(), "trimmed_range",
                      np.where(pos.range_rv.notna(), "range", "rv_amplitude_robust"))
pos["in_selection"] = ((pos.logg_gspphot<3.5) & (pos.teff_gspphot<5500) &
                       (pos.phot_g_mean_mag<13) & (pos.parallax>1) & (pos.parallax<20))
scorable = pos.parallax.notna() & pos.amp_used.notna() & (pos.amp_used>0) & pos.astrometric_excess_noise.notna()
pos["score"] = np.nan
pos.loc[scorable, "score"] = score(pos[scorable])
# sensitivity: NSS orbital solution absorbs wobble, so ruwe/excess_noise are null
# for 25/26 positives. Substitute measured photocenter semi-major axis for a0_obs.
sens = pos.parallax.notna() & pos.amp_used.notna() & (pos.amp_used>0) & pos.semi_major_axis.notna()
tmp = pos[sens].copy(); tmp["astrometric_excess_noise"] = tmp.semi_major_axis/np.sqrt(2)
pos["score_a0semi"] = np.nan; pos.loc[sens, "score_a0semi"] = score(tmp)
pos["group"] = "positive"
print(pos[["gaia_black_hole_name","in_selection","score","amp_used","amp_source","ruwe"]].to_string(), flush=True)

# --- negatives: scored giants in nss_masses, stellar companion ---
giants = pd.read_csv("candidates_giants_dr4_rescored.csv")
print("giants", len(giants), flush=True)
nm = batched(giants.source_id.tolist(),
    "SELECT source_id, m1, m2, m2_lower, m2_upper, fluxratio, fluxratio_lower, fluxratio_upper "
    "FROM gaiadr4.nss_masses WHERE source_id IN ({batch})")
print("giants in nss_masses", len(nm), flush=True)
neg = giants.merge(nm, on="source_id", how="inner", suffixes=("","_nss"))
neg = neg[(neg.m2_lower>0.3) & (neg.m2_upper<3.0)].copy()
print("negatives stellar cut", len(neg), flush=True)
neg["score"] = neg.p_bh2  # identical rescore_dr4 scoring, amp_used already trimmed-based
neg["amp_source"] = np.where(neg.trimmed_range_rv.notna(), "trimmed_range",
                      np.where(neg.range_rv.notna(), "range", "rv_amplitude_robust"))
neg["in_selection"] = True
neg["group"] = "negative"
neg["gaia_black_hole_name"] = ""

cols = ["source_id","group","gaia_black_hole_name","in_selection","score","parallax",
        "phot_g_mean_mag","ruwe","astrometric_excess_noise","teff_gspphot","logg_gspphot",
        "radius_gspphot","mass_flame","amp_used","amp_source","m2","m2_lower","fluxratio","score_a0semi","semi_major_axis"]
for c in cols:
    if c not in pos: pos[c] = np.nan
    if c not in neg: neg[c] = np.nan
out = pd.concat([pos[cols], neg[cols]], ignore_index=True)
out.to_csv("data/known_binary_test_dr4.csv", index=False)

def summ(df, label):
    s = df.score.dropna()
    if len(s)==0: print(label, "n=0"); return
    print(f"{label}: n={len(s)} median={s.median():.3f} q1={s.quantile(.25):.3f} q3={s.quantile(.75):.3f} "
          f">0.5: {(s>0.5).mean():.2%} ({(s>0.5).sum()}) >0.63: {(s>0.63).mean():.2%} ({(s>0.63).sum()}) max={s.max():.3f}")

pos_sens = pos.rename(columns={"score":"score_pipeline","score_a0semi":"score"})
summ(pos_sens, "positive sensitivity a0=semi_major_axis")
summ(pos, "positive pipeline-inputs only")
summ(pos[pos.in_selection], "positive in-selection")
summ(pos[~pos.in_selection], "positive out-selection")
summ(neg, "negative (in-selection by construction)")
summ(neg[neg.fluxratio_lower>0.01], "negative fluxratio_lower>0.01")
print("negatives fluxratio_lower>0.01 count", (neg.fluxratio_lower>0.01).sum(), "of", len(neg))
print("positives unscorable", (~scorable).sum())
print("final11 scores 0.63-0.93")
