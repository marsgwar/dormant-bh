"""Forward model v2: grid-integrated posterior P(m2 > 3 Msun) per giant.
Parameters: companion mass m2, period P (log-uniform priors).
Predictions include luminous-companion flux dilution of the photocenter:
a0 = a_rel * |m2/(m1+m2) - L2/(L1+L2)|, L2 = m2^3.5 (MS), L1 from
radius/teff. K from a1 with median sin i / eccentricity factors.
Likelihood: lognormal scatter 0.3 dex on RV amplitude and on
RUWE-implied astrometric excess. Integrates over grid (no max)."""
import numpy as np, pandas as pd

df = pd.read_csv("candidates_giants.csv")
m1 = df.mass_flame.fillna(1.3).values
L1 = (df.radius_gspphot.fillna(10).values**2) * (df.teff_gspphot.values/5778)**4
plx = df.parallax.values
amp_obs = df.rv_amplitude_robust.values
# measured astrometric excess noise (mas) instead of RUWE-derived guess;
# rms photocenter displacement ~ a0/sqrt(2) for a circular orbit
a0_obs = df.astrometric_excess_noise.fillna(0.1).values * np.sqrt(2)

m2g = np.geomspace(0.1, 30, 45)
Pg = np.geomspace(50, 5000, 45)          # days
M2, P = np.meshgrid(m2g, Pg, indexing="ij")   # (45,45)
L2 = np.where(M2 < 3, M2**3.5, 0.0)     # BH-mass companion assumed dark in BH branch;
# luminous branch handled by allowing L2 for all m2 in alt calc below
results = []
for i in range(len(df)):
    a_rel = ((P/365.25)**2 * (m1[i]+M2))**(1/3)          # AU
    a1 = a_rel * M2/(m1[i]+M2)
    K = 2*np.pi*a1*1.496e8/(P*86400) * 0.87              # km/s, median sin i
    amp_pred = 2*K*0.8                                    # robust amp < 2K
    # two branches per (m2,P): dark companion vs luminous MS companion
    ll_rv = -0.5*(np.log10(amp_pred/amp_obs[i])/0.3)**2
    a0_dark = a_rel*(M2/(m1[i]+M2))*plx[i]
    L2full = M2**3.5
    a0_lum = a_rel*np.abs(M2/(m1[i]+M2) - L2full/(L1[i]+L2full))*plx[i]
    ll_dark = ll_rv -0.5*(np.log10(np.maximum(a0_dark,1e-3)/a0_obs[i])/0.3)**2
    ll_lum = ll_rv -0.5*(np.log10(np.maximum(a0_lum,1e-3)/a0_obs[i])/0.3)**2
    mx = max(ll_dark.max(), ll_lum.max())
    w_dark = np.exp(ll_dark-mx); w_lum = np.exp(ll_lum-mx)
    w = w_dark  # for BH-branch medians
    post_bh = w_dark[M2 > 3].sum()/(w_dark.sum()+w_lum.sum())
    # posterior median m2, P under BH branch
    wb = np.where(M2 > 3, w, 0)
    if wb.sum() > 0:
        m2_med = np.average(M2, weights=wb); p_med = np.average(P, weights=wb)
    else:
        m2_med = p_med = np.nan
    results.append((post_bh, m2_med, p_med))
res = pd.DataFrame(results, columns=["p_bh","m2_med","p_med_d"])
out = pd.concat([df.reset_index(drop=True), res], axis=1)
top = out.sort_values("p_bh", ascending=False).head(30)
print(top[["source_id","p_bh","m2_med","p_med_d","rv_amplitude_robust","ruwe",
"distance_pc","phot_g_mean_mag","mass_flame","non_single_star"]].round(2).to_string(index=False))
print("\nP(m2>3) > 0.5:", (out.p_bh > 0.5).sum(), " >0.9:", (out.p_bh > 0.9).sum())
out.to_csv("candidates_giants_posterior.csv", index=False)
