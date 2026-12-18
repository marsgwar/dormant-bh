"""Keplerian fits to Gaia DR4 epoch RVs for the final 11 candidates.

Epoch RVs are DataLink-only in DR4 (rvs_epoch_parameters_single,
RETRIEVAL_TYPE=EPOCH_PARAMETERS_RVS_SINGLE). All 11 candidates
have epoch RVs, including the two without vari_rad_vel_statistics
rows.

Method per star: weighted circular-orbit periodogram on a uniform
frequency grid (periods 2-5000 d), then Keplerian refinement by
Nelder-Mead from the top periodogram peaks. Mass function and minimum
companion mass (sin i = 1) follow from P, K, e. Parametric bootstrap
(reported errors plus fitted jitter) gives period/K spread.

Run from repo root: .venv/bin/python scripts/fit_epoch_rv.py [--fetch]
Without --fetch, cached data/epoch_rv_final11.csv is used if present.
"""
import argparse
import io
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests

TARGETS = [
    "4471086694883222400", "6280469001210450816", "1978830628881236608",
    "4517581502584265088", "149587255586055168", "1924615939585270784",
    "4202559665880913024", "3399225070121831424", "6639689379969442176",
    "5984199172160085504", "4314199815963422848",
]
EPOCH_CSV = "data/epoch_rv_final11.csv"
FITS_CSV = "data/epoch_rv_fits_final11.csv"
DATA_URL = "https://gea.esac.esa.int/data-server/data"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
RNG = np.random.default_rng(20261217)


def fetch_one(sid):
    r = requests.get(DATA_URL, params={
        "ID": f"Gaia DR4 {sid}",
        "RETRIEVAL_TYPE": "EPOCH_PARAMETERS_RVS_SINGLE",
        "RELEASE": "Gaia DR4", "FORMAT": "csv"}, timeout=180)
    r.raise_for_status()
    if len(r.text) < 10:
        return None
    return pd.read_csv(io.StringIO(r.text), dtype={"source_id": str})


def fetch_epoch_rvs():
    ids = TARGETS
    with ThreadPoolExecutor(max_workers=11) as ex:
        frames = list(ex.map(fetch_one, ids))
    keep = ["source_id", "obs_time_rv", "radial_velocity",
            "radial_velocity_error", "rv_validity_flag",
            "rv_outlier_probability", "outlier_status"]
    df = pd.concat([f[keep] for f in frames if f is not None],
                   ignore_index=True)
    df = df.sort_values(["source_id", "obs_time_rv"])
    df.to_csv(EPOCH_CSV, index=False)
    return df


def fetch_nss():
    ids = ",".join(TARGETS)
    q = ("SELECT source_id,solution_type,period,eccentricity,"
         "center_of_mass_velocity,semi_amplitude_primary,mass_function "
         f"FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})")
    r = requests.post(TAP, data={"REQUEST": "doQuery", "LANG": "ADQL",
                                 "FORMAT": "csv", "QUERY": q}, timeout=180)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text), dtype={"source_id": str})
    # mass_function arrives as "(value, NaN)"
    df["nss_mass_function"] = (df["mass_function"].astype(str)
                               .str.strip("()").str.split(",").str[0]
                               .astype(float))
    return df.set_index("source_id")


def kepler_E(M, e):
    M = np.mod(M, 2 * np.pi)
    E = M + e * np.sin(M)
    for _ in range(15):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def model(t, p):
    logP, logK, h, k, M0, gamma = p
    P, K = np.exp(logP), np.exp(logK)
    e = h * h + k * k
    if e >= 0.92:
        return np.full_like(t, 1e5)
    w = np.arctan2(k, h) if e > 1e-10 else 0.0
    M = M0 + 2 * np.pi * (t - t[0]) / P
    E = kepler_E(M, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2),
                        np.sqrt(1 - e) * np.cos(E / 2))
    return gamma + K * (np.cos(nu + w) + e * np.cos(w))


def chi2(t, y, err, p):
    r = (y - model(t, p)) / err
    return float(np.sum(r * r))


def nelder(f, x0, step, iters=900):
    n = len(x0)
    pts = [x0.copy()]
    for i in range(n):
        x = x0.copy()
        x[i] += step[i]
        pts.append(x)
    pts = np.array(pts, float)
    vals = np.array([f(x) for x in pts])
    for _ in range(iters):
        o = np.argsort(vals)
        pts, vals = pts[o], vals[o]
        if np.max(np.abs(pts[1:] - pts[0])) < 1e-8:
            break
        cen = pts[:-1].mean(axis=0)
        xr = cen + (cen - pts[-1])
        fr = f(xr)
        if fr < vals[0]:
            xe = cen + 2 * (cen - pts[-1])
            fe = f(xe)
            pts[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = cen + 0.5 * (pts[-1] - cen)
            fc = f(xc)
            if fc < vals[-1]:
                pts[-1], vals[-1] = xc, fc
            else:
                for i in range(1, n + 1):
                    pts[i] = pts[0] + 0.5 * (pts[i] - pts[0])
                    vals[i] = f(pts[i])
    o = np.argsort(vals)
    return pts[o[0]], vals[o[0]]


def periodogram_peaks(t, y, err, n_peaks=6):
    """Weighted circular fits on a uniform frequency grid."""
    baseline = t.max() - t.min()
    freqs = np.arange(1 / 5000, 0.5, 1 / (8 * baseline))
    w = 1 / err**2
    sw, swy = w.sum(), np.sum(w * y)
    chis = np.empty(len(freqs))
    # chunk over frequencies to bound memory
    for lo in range(0, len(freqs), 2000):
        f = freqs[lo:lo + 2000]
        ph = 2 * np.pi * np.outer(f, t - t[0])
        c, s = np.cos(ph), np.sin(ph)
        # normal-equation sums for [1, cos, sin]
        Scc = (c * c) @ w
        Sss = (s * s) @ w
        Scs = (c * s) @ w
        Sc = c @ w
        Ss = s @ w
        Scy = c @ (w * y)
        Ssy = s @ (w * y)
        # solve 3x3 systems vectorised via explicit inverse determinant
        A = np.empty((len(f), 3, 3))
        A[:, 0, 0] = sw
        A[:, 0, 1] = A[:, 1, 0] = Sc
        A[:, 0, 2] = A[:, 2, 0] = Ss
        A[:, 1, 1] = Scc
        A[:, 1, 2] = A[:, 2, 1] = Scs
        A[:, 2, 2] = Sss
        b = np.column_stack([np.full(len(f), swy), Scy, Ssy])
        beta = np.linalg.solve(A, b[..., None])[..., 0]
        # chi2 = sum w y^2 - beta . b
        chis[lo:lo + 2000] = np.sum(w * y * y) - np.sum(beta * b, axis=1)
    periods = 1 / freqs
    idx = [i for i in range(1, len(freqs) - 1)
           if chis[i] < chis[i - 1] and chis[i] < chis[i + 1]]
    idx.sort(key=lambda i: chis[i])
    peaks = []
    for i in idx:
        if all(abs(np.log(periods[i] / p[0])) > 0.12 for p in peaks):
            peaks.append((periods[i], chis[i]))
        if len(peaks) >= n_peaks:
            break
    return peaks


def fit_star(t, y, err):
    peaks = periodogram_peaks(t, y, err)
    w = 1 / err**2
    best = None
    for P, _ in peaks:
        ph = 2 * np.pi * (t - t[0]) / P
        X = np.column_stack([np.ones_like(t), np.cos(ph), np.sin(ph)])
        beta = np.linalg.solve((X.T * w) @ X, (X.T * w) @ y)
        gamma, A, B = beta
        K = max(np.hypot(A, B), 1.0)
        M0 = np.arctan2(B, A)
        for e0, w0 in [(0.0, 0.0), (0.4, 0.0), (0.4, 1.57),
                       (0.4, 3.14), (0.4, 4.71)]:
            h = np.sqrt(e0) * np.cos(w0)
            k = np.sqrt(e0) * np.sin(w0)
            x0 = np.array([np.log(P), np.log(K), h, k, M0, gamma])
            x, v = nelder(lambda p: chi2(t, y, err, p), x0,
                          step=[0.02, 0.08, 0.08, 0.08, 0.3, 1.0])
            if best is None or v < best[1]:
                best = (x, v)
    return best, peaks


def bootstrap(t, y, err, x_best, jitter, n=60):
    resid = y - model(t, x_best)
    sig = np.sqrt(err**2 + jitter**2)
    Ps, Ks = [], []
    for _ in range(n):
        yb = model(t, x_best) + RNG.normal(0, sig)
        x, _ = nelder(lambda p: chi2(t, yb, sig, p), x_best,
                      step=[0.01, 0.05, 0.05, 0.05, 0.2, 0.5], iters=350)
        Ps.append(np.exp(x[0]))
        Ks.append(np.exp(x[1]))
    return np.array(Ps), np.array(Ks)


def min_m2(f_mass, m1):
    lo, hi = 1e-4, 1e3
    for _ in range(200):
        mid = np.sqrt(lo * hi)
        if mid**3 / (m1 + mid)**2 < f_mass:
            lo = mid
        else:
            hi = mid
    return np.sqrt(lo * hi)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true",
                    help="refetch epoch RVs from Gaia DataLink")
    args = ap.parse_args()

    if args.fetch or not os.path.exists(EPOCH_CSV):
        epoch = fetch_epoch_rvs()
    else:
        epoch = pd.read_csv(EPOCH_CSV, dtype={"source_id": str})
    epoch["rv_validity_flag"] = epoch["rv_validity_flag"].astype(str) == "True"

    vet = pd.read_csv("data/final11_deep_vet.csv",
                      dtype={"source_id": str}).set_index("source_id")
    try:
        nss = fetch_nss()
    except Exception as exc:  # NSS cross-check is optional
        print(f"NSS query failed: {exc}", file=sys.stderr)
        nss = pd.DataFrame()

    rows = []
    for sid in TARGETS:
        df = epoch[(epoch.source_id == sid) & epoch.rv_validity_flag]
        df = df.sort_values("obs_time_rv")
        t = df.obs_time_rv.values
        y = df.radial_velocity.values
        err = df.radial_velocity_error.values
        (x, v), peaks = fit_star(t, y, err)
        P, K = np.exp(x[0]), np.exp(x[1])
        e = x[2]**2 + x[3]**2
        omega = np.degrees(np.arctan2(x[3], x[2])) % 360
        resid = y - model(t, x)
        dof = len(t) - 6
        rms = float(np.sqrt(np.mean(resid**2)))
        # jitter that would bring reduced chi2 to 1
        jitter = float(np.sqrt(max(rms**2 - np.median(err)**2, 0.0)))
        Pb, Kb = bootstrap(t, y, err, x, jitter)
        f_mass = 1.0385e-7 * P * K**3 * (1 - e**2)**1.5
        m1 = float(vet.loc[sid, "mass_flame"])
        row = {
            "source_id": sid, "status": "fit",
            "n_epochs_valid": len(t),
            "baseline_d": round(float(t.max() - t.min()), 1),
            "period_d": round(float(P), 3),
            "period_boot_p16": round(float(np.percentile(Pb, 16)), 3),
            "period_boot_p84": round(float(np.percentile(Pb, 84)), 3),
            "period_boot_frac_within_10pct":
                round(float(np.mean(np.abs(Pb / P - 1) < 0.1)), 2),
            "K_km_s": round(float(K), 2),
            "K_boot_p16": round(float(np.percentile(Kb, 16)), 2),
            "K_boot_p84": round(float(np.percentile(Kb, 84)), 2),
            "eccentricity": round(float(e), 3),
            "omega_deg": round(float(omega), 1),
            "gamma_km_s": round(float(x[5]), 2),
            "chi2": round(float(v), 1), "dof": dof,
            "reduced_chi2": round(float(v / dof), 2),
            "rms_resid_km_s": round(rms, 2),
            "median_rv_err_km_s": round(float(np.median(err)), 2),
            "jitter_km_s": round(jitter, 2),
            "mass_function_msun": round(float(f_mass), 4),
            "m1_msun": round(m1, 3),
            "min_m2_msun": round(float(min_m2(f_mass, m1)), 3),
            "trimmed_range_half_km_s": round(float(
                vet.loc[sid, "trimmed_range_rv"]
                if pd.notna(vet.loc[sid, "trimmed_range_rv"])
                else np.percentile(y, 95) - np.percentile(y, 5)) / 2, 2),
            "score_median_period_d": round(float(vet.loc[sid, "p_med2"]), 1),
            "pred_a0_min_m2_mas": round(float(
                ((P / 365.25)**2 * (m1 + min_m2(f_mass, m1)))**(1 / 3)
                * min_m2(f_mass, m1) / (m1 + min_m2(f_mass, m1))
                * float(vet.loc[sid, "parallax"])), 3),
            "obs_a0_mas": round(float(
                vet.loc[sid, "astrometric_excess_noise"]) * np.sqrt(2), 3),
            "sin_i_for_3msun": round(float(
                (f_mass * (m1 + 3)**2 / 27)**(1 / 3)), 3),
            "second_peak_period_d": round(float(peaks[1][0]), 2)
            if len(peaks) > 1 else np.nan,
            "second_peak_delta_chi2_circ":
                round(float(peaks[1][1] - peaks[0][1]), 1)
            if len(peaks) > 1 else np.nan,
        }
        if len(nss) and sid in nss.index:
            n = nss.loc[sid]
            row.update({
                "nss_solution_type": n["solution_type"],
                "nss_period_d": round(float(n["period"]), 3),
                "nss_K_km_s": round(float(n["semi_amplitude_primary"]), 2),
                "nss_eccentricity": round(float(n["eccentricity"]), 3),
                "nss_mass_function_msun":
                    round(float(n["nss_mass_function"]), 4),
            })
        rows.append(row)
        print(sid, row["period_d"], row["K_km_s"], row["eccentricity"],
              row["mass_function_msun"], row["min_m2_msun"],
              "redchi2", row["reduced_chi2"], flush=True)

    out = pd.DataFrame(rows)
    out.to_csv(FITS_CSV, index=False)
    print(f"wrote {FITS_CSV} and {EPOCH_CSV}")


if __name__ == "__main__":
    main()
