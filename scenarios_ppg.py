"""Skenario ubah parameter: Fs, cutoff, sigma noise, distance, prominence, window.
Menghasilkan scenarios.json + cetak tabel. Jalankan: python scenarios_ppg.py"""
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy.signal import find_peaks

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "signal_lib_v1.1"))
import signal_lib as slib  # noqa: E402

df = pd.read_csv(os.path.join(HERE, "raw_ppg_signal_60s_100Hz.csv"))
x = df["ppg_raw"].values
FS = 100.0
BAND = (0.5, 4.0)
out = {}


def peaks(sig, fs, prom_frac=0.3, dist=None):
    rng_amp = sig.max() - sig.min()
    if dist is None:
        dist = max(1, int(fs * 60 / 220))
    p, _ = find_peaks(sig, distance=dist, prominence=prom_frac * rng_amp)
    if len(p) < 2:
        return float("nan"), len(p), float("nan")
    ibi = np.diff(p) / fs
    ibi = ibi[(ibi >= 60 / 220) & (ibi <= 60 / 40)]
    if ibi.size == 0:
        return float("nan"), len(p), float("nan")
    return 60 / ibi.mean(), len(p), ibi.std(ddof=1) * 1000


def filt(sig, fs, lo=0.5, hi=4.0):
    return slib.butter_bandpass(slib.remove_dc(sig), lo, hi, fs)


def fft_bpm(sig, fs, band=BAND, win="none"):
    return slib.estimate_bpm_fft(sig, fs, hr_band=band, window_type=win)[0]


# ---- baseline ----
xf = filt(x, FS)
out["baseline"] = {"fft": float(fft_bpm(xf, FS)), "peak": float(peaks(xf, FS)[0]), "n": peaks(xf, FS)[1]}

# ---- 1. Fs: downsampling benar ----
rows = []
for fs2 in [100, 50, 25, 10, 5]:
    xs = slib.resample_signal(x, 100, fs2) if fs2 != 100 else x
    hi = min(4.0, 0.495 * fs2)
    f = filt(xs, fs2, 0.5, hi)
    b = fft_bpm(f, fs2, (0.5, hi))
    pb, n, sd = peaks(f, fs2)
    rows.append({"fs": fs2, "nyq": fs2 / 2, "hi_used": round(hi, 3), "fft": float(b), "peak": float(pb), "n": n,
                 "min_dist_samples": max(1, int(fs2 * 60 / 220))})
out["fs_downsample"] = rows

# ---- 1b. Fs: salah mendeklarasikan Fs (data 100 Hz, ditulis 50 Hz / 200 Hz) ----
rows = []
for fs_wrong in [50, 100, 200]:
    f = filt(x, fs_wrong, 0.5, min(4.0, 0.495 * fs_wrong))
    b = fft_bpm(f, fs_wrong, BAND)
    pb, n, sd = peaks(f, fs_wrong)
    rows.append({"fs_declared": fs_wrong, "fft": float(b), "peak": float(pb), "n": n})
out["fs_wrong"] = rows

# ---- 2. cutoff ----
rows = []
for lo, hi in [(0.5, 4.0), (0.7, 3.0), (0.8, 1.6), (0.1, 10.0), (0.05, 20.0), (1.5, 4.0), (0.5, 1.0), (2.0, 4.0)]:
    f = filt(x, FS, lo, hi)
    b = fft_bpm(f, FS, BAND)
    pb, n, sd = peaks(f, FS)
    rows.append({"lo": lo, "hi": hi, "fft": float(b), "peak": float(pb), "n": n,
                 "range": float(f.max() - f.min())})
out["cutoff"] = rows

# ---- 3. sigma noise (30 realisasi) ----
rows = []
for s in [0.02, 0.1, 0.3, 0.5, 1.0, 2.0]:
    pf, ff, pu, nu, npf = [], [], [], [], []
    for rep in range(30):
        r = np.random.default_rng(2000 + rep)
        xr = x + s * r.standard_normal(len(x))
        f = filt(xr, FS)
        ff.append(fft_bpm(f, FS))
        b, n, _ = peaks(f, FS)
        pf.append(b)
        npf.append(n)
        bu, nn, _ = peaks(slib.remove_dc(xr), FS, 0.1)
        pu.append(bu)
        nu.append(nn)
    rows.append({"sigma": s, "fft_mean": float(np.nanmean(ff)), "fft_std": float(np.nanstd(ff)),
                 "peak_mean": float(np.nanmean(pf)), "peak_std": float(np.nanstd(pf)), "n_mean": float(np.mean(npf)),
                 "unf_peak_mean": float(np.nanmean(pu)), "unf_n_mean": float(np.mean(nu))})
out["noise"] = rows

# ---- 4. distance (MinPeakDistance, sampel) ----
rows = []
for d in [1, 10, 27, 60, 80, 100]:
    b3, n3, s3 = peaks(xf, FS, 0.3, d)
    b1, n1, s1 = peaks(xf, FS, 0.1, d)
    b0, n0, s0 = peaks(xf, FS, 0.02, d)
    rows.append({"dist": d, "dist_s": d / FS, "peak_p30": float(b3), "n_p30": n3, "peak_p10": float(b1), "n_p10": n1,
                 "peak_p02": float(b0), "n_p02": n0})
out["distance"] = rows

# ---- 5. prominence ----
rows = []
for p in [0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9]:
    b, n, sd = peaks(xf, FS, p, 27)
    rows.append({"prom": p, "peak": float(b), "n": n, "sdnn": float(sd)})
out["prominence"] = rows

# ---- 6. window FFT ----
out["window"] = {w: float(fft_bpm(xf, FS, BAND, w)) for w in ["none", "hann", "hamming"]}

json.dump(out, open(os.path.join(HERE, "scenarios.json"), "w"), indent=1)
for k, v in out.items():
    print("==", k)
    if isinstance(v, list):
        for r in v:
            print(" ", {a: (round(b, 2) if isinstance(b, float) else b) for a, b in r.items()})
    else:
        print(" ", v)
