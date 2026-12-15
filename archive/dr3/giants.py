"""Stage 1c: RUWE + RV-scatter search among red giants (cf. 2026 A&A 709, A62).
Giants: reliable RV scatter, light centroid dominated by primary, fewer
triple contaminants. Score = rv_amplitude_robust (km/s) with ruwe > 1.4,
excluding known NSS orbital solutions."""
from tap import adql
import pandas as pd

frames=[]
for lo,hi in [(1,1.5),(1.5,2),(2,3),(3,5),(5,20)]:
    q=f"""
    SELECT g.source_id, g.ra, g.dec, g.parallax, g.phot_g_mean_mag, g.bp_rp,
           g.ruwe, g.radial_velocity, g.radial_velocity_error,
           g.rv_amplitude_robust, g.rv_nb_transits, g.non_single_star, g.astrometric_excess_noise, g.ipd_frac_multi_peak,
           a.teff_gspphot, a.logg_gspphot, a.mass_flame, a.radius_gspphot
    FROM gaiadr3.gaia_source AS g
    JOIN gaiadr3.astrophysical_parameters AS a ON g.source_id=a.source_id
    WHERE a.logg_gspphot < 3.5 AND a.teff_gspphot < 5500
      AND g.phot_g_mean_mag < 13 AND g.parallax > 0.5
      AND g.ruwe > 2 AND g.rv_amplitude_robust > 10
      AND g.parallax >= {lo} AND g.parallax < {hi}
    """
    part=adql(q); print(f"parallax {lo}-{hi} mas: {len(part)}")
    frames.append(part)
df=pd.concat(frames,ignore_index=True)
df["distance_pc"]=1000/df.parallax
print(f"\ngiants ruwe>2, RV amp>10, <1kpc km/s: {len(df)}")
top=df.sort_values("rv_amplitude_robust",ascending=False).head(40)
print(top[["source_id","rv_amplitude_robust","ruwe","non_single_star","distance_pc",
"phot_g_mean_mag","teff_gspphot","logg_gspphot","mass_flame","rv_nb_transits"]].round(2).to_string(index=False))
df.to_csv("candidates_giants.csv",index=False)
