"""Validation: run forward2 posterior on known/refuted systems."""
import numpy as np, pandas as pd
from tap import adql

systems = {
 4373465352415301632: "Gaia BH1 (true BH)",
 5870569352746779008: "Gaia BH2 (true BH)",
 6281177228434199296: "6281... (refuted)",
 4060365702574410752: "4060... SB1 (refuted)",
 2226444358294583680: "2226... SB1 (refuted)",
}
ids = ",".join(str(i) for i in systems)
df = adql(f"""SELECT g.source_id, g.parallax, g.phot_g_mean_mag, g.ruwe,
  g.rv_amplitude_robust, a.teff_gspphot, a.logg_gspphot, a.mass_flame, a.radius_gspphot
FROM gaiadr3.gaia_source AS g
LEFT JOIN gaiadr3.astrophysical_parameters AS a ON g.source_id=a.source_id
WHERE g.source_id IN ({ids})""")
print(df.to_string(index=False))

m2g = np.geomspace(0.1, 30, 45); Pg = np.geomspace(50, 5000, 45)
M2, P = np.meshgrid(m2g, Pg, indexing="ij")
for _, r in df.iterrows():
    m1 = r.mass_flame if pd.notna(r.mass_flame) else 1.0
    L1 = (r.radius_gspphot if pd.notna(r.radius_gspphot) else 1.0)**2 * ((r.teff_gspphot or 5778)/5778)**4
    sigma_al = 0.15*10**(0.2*(r.phot_g_mean_mag-12))
    a0_obs = np.sqrt(max(r.ruwe**2-1, 0.01))*sigma_al*np.sqrt(2)
    a_rel = ((P/365.25)**2*(m1+M2))**(1/3); a1 = a_rel*M2/(m1+M2)
    K = 2*np.pi*a1*1.496e8/(P*86400)*0.87; amp_pred = 2*K*0.8
    ll_rv = -0.5*(np.log10(amp_pred/r.rv_amplitude_robust)/0.3)**2 if pd.notna(r.rv_amplitude_robust) else 0
    a0_dark = a_rel*(M2/(m1+M2))*r.parallax
    L2 = M2**3.5
    a0_lum = a_rel*np.abs(M2/(m1+M2)-L2/(L1+L2))*r.parallax
    ll_d = ll_rv-0.5*(np.log10(np.maximum(a0_dark,1e-3)/a0_obs)/0.3)**2
    ll_l = ll_rv-0.5*(np.log10(np.maximum(a0_lum,1e-3)/a0_obs)/0.3)**2
    mx = max(ll_d.max(), ll_l.max())
    wd, wl = np.exp(ll_d-mx), np.exp(ll_l-mx)
    p = wd[M2>3].sum()/(wd.sum()+wl.sum())
    print(f"{systems[min(systems,key=lambda k:abs(k-r.source_id))]}: P(m2>3) = {p:.3f}  (ruwe={r.ruwe:.2f}, amp={r.rv_amplitude_robust})")
