"""Forward model v1 for giants channel.
For each giant, grid over period P; predict RV mass function f(P) from
K ~ rv_amplitude_robust/2 and astrometric photocenter a0(P) from K,P
(marginalising sin i ~ 0.87 median). Compare predicted a0 with the
astrometric excess implied by RUWE: sigma_excess = sqrt(ruwe^2-1)*sigma_AL,
sigma_AL ~ 0.15 mas at G~12 (rough). Score = max over P of
consistency(a0) among P with f > 3 Msun. Crude, but ranks jointly on
both observables instead of RV amplitude alone."""
import numpy as np, pandas as pd

df = pd.read_csv("candidates_giants.csv")
P = np.geomspace(100, 3000, 60)          # days
K = (df.rv_amplitude_robust.values/2)[:,None]      # km/s
plx = df.parallax.values[:,None]                   # mas
f = 1.036e-7 * P[None,:] * K**3                    # Msun
a1_sini = 9.19e-5 * K * P[None,:]                  # AU
a0_pred = a1_sini * plx / 0.87                     # mas
sigma_al = 0.15 * 10**(0.2*(df.phot_g_mean_mag.values-12))[:,None]
a0_obs = np.sqrt(np.maximum(df.ruwe.values**2-1,0))[:,None] * sigma_al * np.sqrt(2)
# log-consistency of predicted vs observed photocenter (factor-of-2 tolerance)
cons = np.exp(-0.5*(np.log(np.maximum(a0_pred,1e-3)/np.maximum(a0_obs,1e-3))/np.log(2))**2)
score_grid = np.where(f > 3, cons, 0)
best = score_grid.argmax(axis=1)
df["score"] = score_grid[np.arange(len(df)), best]
df["best_period_d"] = P[best]
df["best_f"] = f[np.arange(len(df)), best]
top = df.sort_values("score", ascending=False).head(30)
print(top[["source_id","score","best_period_d","best_f","rv_amplitude_robust","ruwe",
"distance_pc","phot_g_mean_mag","mass_flame","non_single_star"]].round(2).to_string(index=False))
df.to_csv("candidates_giants_scored.csv", index=False)
