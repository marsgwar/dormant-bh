"""Matched control sample for the dormant-BH scoring.

The original 36 negatives (nss_masses stellar companions) are not
matched to the candidates: median RUWE 4.85 and excess noise
0.77 mas against candidate medians of 24 and 3.66 mas. They also
mostly used rv_amplitude_robust while candidates used the trimmed
epoch-RV range. This script builds controls that fix both problems.

Controls: giants from the scored 1,335 with a Gaia DR4 NSS SB1
solution and mass function below 0.1 Msun, excluding the final 11.
A small mass function means the spectroscopic companion is
low mass unless the orbit is nearly face-on. These are known
spectroscopic binaries drawn from the same parent sample.

Amplitude consistency: epoch RVs are fetched for every control
(DataLink EPOCH_PARAMETERS_RVS_SINGLE) and the amplitude is the
range excluding the minimum and maximum epoch, the same statistic
as trimmed_range_rv in vari_rad_vel_statistics. The final 11 are
rescored with the identical statistic from their cached epochs.

Also reported: the 8 final-11 stars now known to be short-period
SB1s from epoch-RV fits. They are proven contaminants with
candidate-like observables, but they were selected by the pipeline,
so they measure contamination of the candidate list, not a
false-positive rate.

Run from repo root: .venv/bin/python scripts/matched_controls.py [--fetch]
Without --fetch, cached NSS and epoch-RV tables in data/ are used.
The 1,335-giant input table is a local intermediate
(candidates_giants_dr4_rescored.csv, gitignored for size).
"""
import argparse
import io
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from forward2 import score_star

TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
DATA_URL = "https://gea.esac.esa.int/data-server/data"
GIANTS_CSV = "candidates_giants_dr4_rescored.csv"
NSS_CACHE = "data/matched_controls_nss.csv"
EPOCH_CACHE = "data/matched_controls_epoch_rv.csv"
OUT_CSV = "data/matched_controls.csv"
MF_MAX = 0.1  # Msun; small mass function = low-mass companion


def esa(query):
    r = requests.post(TAP, data={"REQUEST": "doQuery", "LANG": "ADQL",
                                 "FORMAT": "csv", "QUERY": query},
                      timeout=600)
    r.raise_for_status()
    return pd.read_csv(io.StringIO(r.text), dtype={"source_id": str})


def fetch_nss(ids):
    frames = []
    for i in range(0, len(ids), 500):
        batch = ",".join(ids[i:i + 500])
        frames.append(esa(
            "SELECT source_id,solution_type,period,eccentricity,"
            "semi_amplitude_primary,mass_function,significance "
            f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({batch})"))
    nss = pd.concat(frames, ignore_index=True)
    nss.to_csv(NSS_CACHE, index=False)
    return nss


def fetch_one(sid):
    try:
        r = requests.get(DATA_URL, params={
            "ID": f"Gaia DR4 {sid}",
            "RETRIEVAL_TYPE": "EPOCH_PARAMETERS_RVS_SINGLE",
            "RELEASE": "Gaia DR4", "FORMAT": "csv"}, timeout=180)
        r.raise_for_status()
        if len(r.text) < 10:
            return None
        df = pd.read_csv(io.StringIO(r.text), dtype={"source_id": str})
        keep = ["source_id", "obs_time_rv", "radial_velocity",
                "radial_velocity_error", "rv_validity_flag"]
        return df[keep]
    except Exception as exc:  # keep going; coverage is reported
        print("fetch failed", sid, exc, flush=True)
        return None


def fetch_epochs(ids):
    with ThreadPoolExecutor(max_workers=16) as ex:
        frames = list(ex.map(fetch_one, ids))
    frames = [f for f in frames if f is not None and len(f)]
    df = pd.concat(frames, ignore_index=True)
    df = df.sort_values(["source_id", "obs_time_rv"])
    df.to_csv(EPOCH_CACHE, index=False)
    return df


def trimmed_range(epochs):
    """Range excluding min and max epoch, per source_id."""
    valid = epochs[epochs.rv_validity_flag == True]  # noqa: E712
    out = {}
    for sid, sub in valid.groupby("source_id"):
        v = np.sort(sub.radial_velocity.values)
        if len(v) >= 5:
            out[sid] = (len(v), v[-2] - v[1], v[-1] - v[0])
    return out


def galactic_b(ra_deg, dec_deg):
    # J2000 north galactic pole and position angle
    ra, dec = np.radians(ra_deg), np.radians(dec_deg)
    ra_ngp, dec_ngp, l_omega = np.radians([192.859508, 27.128336, 32.932])
    sin_b = (np.sin(dec) * np.sin(dec_ngp)
             + np.cos(dec) * np.cos(dec_ngp) * np.cos(ra - ra_ngp))
    return np.degrees(np.arcsin(np.clip(sin_b, -1, 1)))


def score_rows(df, amps):
    rows = []
    for _, r in df.iterrows():
        sid = r.source_id
        if sid not in amps:
            continue
        n_ep, amp, full = amps[sid]
        m1 = r.mass_flame if pd.notna(r.mass_flame) else 1.3
        teff = r.teff_gspphot if pd.notna(r.teff_gspphot) else 5000
        radius = r.radius_gspphot if pd.notna(r.radius_gspphot) else 10
        L1 = radius**2 * (teff / 5778) ** 4
        a0 = (r.astrometric_excess_noise
              if pd.notna(r.astrometric_excess_noise) else 0.1) * np.sqrt(2)
        s = score_star(m1, L1, r.parallax, amp, a0)
        rows.append({
            "source_id": sid, "score": s["p_bh"],
            "amp_trimmed_epoch": amp, "amp_full_range": full,
            "n_epochs_valid": n_ep, "a0_obs": a0,
            "best_chi2": s["best_chi2"], "fit_quality": s["fit_quality"],
            "edge_m2": s["edge_m2"], "edge_p": s["edge_p"],
        })
    return pd.DataFrame(rows)


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    den = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def fpr_line(label, scores):
    n = len(scores)
    for thr in (0.5, 0.634):
        k = int((scores > thr).sum())
        lo, hi = wilson(k, n)
        print(f"{label}: n={n} >{thr}: {k} ({k/n:.1%}, "
              f"95% CI {lo:.1%}-{hi:.1%})", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    args = ap.parse_args()

    giants = pd.read_csv(GIANTS_CSV, dtype={"source_id": str})
    final11 = pd.read_csv("data/final11_deep_vet.csv",
                          dtype={"source_id": str})
    final_ids = set(final11.source_id)
    giants["gal_b"] = galactic_b(giants.ra.values, giants.dec.values)

    if args.fetch or not os.path.exists(NSS_CACHE):
        nss = fetch_nss(giants.source_id.tolist())
    else:
        nss = pd.read_csv(NSS_CACHE, dtype={"source_id": str})
    nss["mass_function_msun"] = (nss.mass_function.astype(str)
                                 .str.strip("()").str.split(",").str[0]
                                 .astype(float))
    # one solution per star: prefer SB1, then highest significance
    nss["sb1"] = (nss.solution_type == "SB1").astype(int)
    nss = (nss.sort_values(["source_id", "sb1", "significance"],
                           ascending=[True, False, False])
              .drop_duplicates("source_id"))

    controls = giants.merge(nss, on="source_id", how="inner")
    controls = controls[(controls.solution_type == "SB1")
                        & (controls.mass_function_msun < MF_MAX)
                        & (~controls.source_id.isin(final_ids))].copy()
    print(f"SB1 controls with mass function < {MF_MAX}: {len(controls)}",
          flush=True)

    if args.fetch or not os.path.exists(EPOCH_CACHE):
        epochs = fetch_epochs(controls.source_id.tolist())
    else:
        epochs = pd.read_csv(EPOCH_CACHE, dtype={"source_id": str})
    amps = trimmed_range(epochs)
    print(f"epoch RVs usable for {len(amps)} of {len(controls)} controls",
          flush=True)

    scored = score_rows(controls, amps)
    out = controls.merge(scored, on="source_id", how="inner")
    cols = ["source_id", "score", "ruwe", "astrometric_excess_noise",
            "phot_g_mean_mag", "gal_b", "parallax", "mass_flame",
            "period", "eccentricity", "semi_amplitude_primary",
            "mass_function_msun", "amp_trimmed_epoch", "amp_full_range",
            "rv_amplitude_robust", "n_epochs_valid", "best_chi2",
            "fit_quality", "edge_m2", "edge_p"]
    out[cols].sort_values("score", ascending=False).to_csv(
        OUT_CSV, index=False)

    # final 11 rescored with the identical amplitude statistic
    ep11 = pd.read_csv("data/epoch_rv_final11.csv",
                       dtype={"source_id": str})
    amps11 = trimmed_range(ep11)
    g11 = giants[giants.source_id.isin(final_ids)]
    s11 = score_rows(g11, amps11).set_index("source_id")
    print("\nfinal 11 rescored, epoch trimmed amplitude:")
    print(s11[["score", "amp_trimmed_epoch"]].round(3).to_string())

    # proven contaminants among the final 11 (epoch-RV fits)
    fits = pd.read_csv("data/epoch_rv_fits_final11.csv",
                       dtype={"source_id": str})
    contam = fits[(fits.period_d < 10) & (fits.mass_function_msun < 0.1)
                  & (fits.second_peak_delta_chi2_circ >= 5)]
    print(f"\nproven short-period SB1 contaminants in final 11: "
          f"{len(contam)}")
    print(contam[["source_id", "period_d", "mass_function_msun"]]
          .to_string(index=False))

    print("\nmedians (controls / final 11):")
    f11 = giants[giants.source_id.isin(final_ids)]
    for c in ["ruwe", "astrometric_excess_noise", "phot_g_mean_mag"]:
        print(f"  {c}: {out[c].median():.2f} / {f11[c].median():.2f}")
    print(f"  |gal_b|: {out.gal_b.abs().median():.1f} / "
          f"{f11.gal_b.abs().median():.1f}")
    print(f"controls score median {out.score.median():.3f}, "
          f"max {out.score.max():.3f}")

    print("\nfalse-positive rates, all controls:")
    fpr_line("  all", out.score)
    print("by RUWE stratum:")
    for lo, hi in [(3, 5), (5, 10), (10, 20), (20, 1e9)]:
        sub = out[(out.ruwe >= lo) & (out.ruwe < hi)]
        if len(sub):
            fpr_line(f"  RUWE {lo}-{hi if hi < 1e8 else 'inf'}", sub.score)
    matched = out[out.ruwe >= 10]
    print(f"\nmatched subset RUWE>=10: n={len(matched)}, median RUWE "
          f"{matched.ruwe.median():.1f}, median excess noise "
          f"{matched.astrometric_excess_noise.median():.2f}, median G "
          f"{matched.phot_g_mean_mag.median():.1f}, median score "
          f"{matched.score.median():.3f}")
    fpr_line("  RUWE>=10", matched.score)

    # nearest-neighbour matching to the final 11
    feats = ["ruwe", "astrometric_excess_noise", "phot_g_mean_mag"]
    pool = out.copy()
    for c in feats[:2]:
        pool[c + "_log"] = np.log10(pool[c])
        f11 = f11.assign(**{c + "_log": np.log10(f11[c])})
    keys = ["ruwe_log", "astrometric_excess_noise_log", "phot_g_mean_mag"]
    scale = pool[keys].std()
    chosen = []
    for _, cand in f11.iterrows():
        d = (((pool[keys].astype(float) - cand[keys].astype(float)) / scale) ** 2).sum(axis=1).astype(float)
        chosen.extend(pool.loc[d.nsmallest(3).index, "source_id"])
    nn = pool[pool.source_id.isin(set(chosen))]
    print(f"\nnearest-neighbour matched (3 per candidate, unique "
          f"n={len(nn)}): median RUWE {nn.ruwe.median():.1f}, median "
          f"excess noise {nn.astrometric_excess_noise.median():.2f}, "
          f"median G {nn.phot_g_mean_mag.median():.1f}, median score "
          f"{nn.score.median():.3f}, max {nn.score.max():.3f}")
    fpr_line("  NN matched", nn.score)

    # original 36 negatives for comparison
    kb = pd.read_csv("data/known_binary_test_dr4.csv",
                     dtype={"source_id": str})
    neg = kb[kb.group == "negative"]
    print(f"\noriginal negatives: n={len(neg)}, median score "
          f"{neg.score.median():.3f}, max {neg.score.max():.3f}")
    fpr_line("  original 36", neg.score)

    print("\nscore vs RUWE correlation (controls): "
          f"{out.score.corr(np.log10(out.ruwe)):.2f}; vs excess noise: "
          f"{out.score.corr(np.log10(out.astrometric_excess_noise)):.2f}")


if __name__ == "__main__":
    main()
