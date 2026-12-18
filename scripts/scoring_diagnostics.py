"""Goodness-of-fit and grid-edge diagnostics for the DR4 scoring.

Reads the rescored giants table (1,335 stars, trimmed-RV-range
amplitudes), recomputes each score with forward2.score_star, and
writes per-star diagnostics. Scores must reproduce the stored
p_bh2 values; the script checks this and fails loudly if not.

Run from repo root: python3 scripts/scoring_diagnostics.py
"""
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, "scripts")
from forward2 import score_star

df = pd.read_csv("candidates_giants_dr4_rescored.csv", dtype={"source_id": str})
assert len(df) == 1335, len(df)

rows = []
for _, r in df.iterrows():
    m1 = r.mass_flame if pd.notna(r.mass_flame) else 1.3
    teff = r.teff_gspphot if pd.notna(r.teff_gspphot) else 5000
    radius = r.radius_gspphot if pd.notna(r.radius_gspphot) else 10
    L1 = radius**2 * (teff / 5778) ** 4
    a0_obs = (r.astrometric_excess_noise if pd.notna(r.astrometric_excess_noise)
              else 0.1) * np.sqrt(2)
    d = score_star(m1, L1, r.parallax, r.amp_used, a0_obs)
    rows.append({"source_id": r.source_id, "score_stored": r.p_bh2,
                 "amp_used": r.amp_used, "a0_obs": a0_obs, **d})

out = pd.DataFrame(rows)
max_diff = (out.p_bh - out.score_stored).abs().max()
print(f"score reproduction max |diff| vs stored p_bh2: {max_diff:.3e}")
assert max_diff < 1e-9, "scores changed"

cols = ["source_id", "p_bh", "amp_used", "a0_obs", "best_chi2",
        "fit_quality", "best_branch", "best_m2", "best_p_d",
        "resid_amp_dex", "resid_a0_dex", "edge_m2", "edge_p",
        "edge_m2_weight_frac", "edge_p_weight_frac", "m2_med", "p_med_d"]
out[cols].to_csv("data/scoring_diagnostics_giants.csv", index=False)

final11 = pd.read_csv("data/final11_deep_vet.csv", dtype={"source_id": str})
f11 = out[out.source_id.isin(final11.source_id)].copy()
f11["order"] = f11.source_id.map({s: i for i, s in enumerate(final11.source_id)})
f11 = f11.sort_values("order")
assert len(f11) == 11
f11[cols].to_csv("data/scoring_diagnostics_final11.csv", index=False)

pd.set_option("display.width", 200)
print("\nFinal 11:")
print(f11[["source_id", "p_bh", "best_chi2", "fit_quality", "best_branch",
           "best_m2", "best_p_d", "edge_m2", "edge_p",
           "edge_m2_weight_frac", "edge_p_weight_frac"]].round(3).to_string(index=False))

for label, sub in [("all 1335", out), ("p>0.5", out[out.p_bh > 0.5]),
                   ("p>0.9", out[out.p_bh > 0.9])]:
    print(f"\n{label}: n={len(sub)}  good={(sub.fit_quality=='good').sum()} "
          f"marginal={(sub.fit_quality=='marginal').sum()} "
          f"poor={(sub.fit_quality=='poor').sum()}  "
          f"edge_m2={sub.edge_m2.sum()} edge_p={sub.edge_p.sum()} "
          f"either_edge={(sub.edge_m2|sub.edge_p).sum()}")

star = out[out.source_id == "4040175782868657152"]
print("\n757 km/s star 4040175782868657152:")
print(star[cols].round(3).to_string(index=False))
print("\nchi2 percentiles all:", out.best_chi2.quantile([0.5, 0.9, 0.99]).round(2).tolist())
print("chi2 percentiles p>0.5:", out[out.p_bh > 0.5].best_chi2.quantile([0.5, 0.9, 0.99]).round(2).tolist())
