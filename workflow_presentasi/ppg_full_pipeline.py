"""
Analisis PPG lengkap (15 tahap panduan) memakai signal_lib.
Menghasilkan 12 grafik wajib di folder figures/ dan results.json.
Jalankan:  python analysis_ppg.py
"""
import json
import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.fft import rfft, rfftfreq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "signal_lib_v1.1"))
import signal_lib as slib  # noqa: E402

FIG = os.path.join(HERE, "figures_output")
os.makedirs(FIG, exist_ok=True)

LOW, HIGH = 0.5, 4.0          # sesuai panduan (30-240 BPM)
HR_BAND = (0.5, 4.0)
NOISE_LEVELS = [0.02, 0.1, 0.3]
SEED = 42

csv_file = os.path.join(HERE, "raw_ppg_signal_60s_100Hz.csv")
if not os.path.exists(csv_file):
    csv_file = os.path.join(ROOT, "raw_ppg_signal_60s_100Hz.csv")
df = pd.read_csv(csv_file)
t = df["time_s"].values
x = df["ppg_raw"].values
fs = 1.0 / np.median(np.diff(t))
N = len(x)
res = {"N": int(N), "fs": float(fs), "Ts": float(1 / fs), "T": float(N / fs),
       "max": float(x.max()), "min": float(x.min()),
       "mean": float(x.mean()), "std": float(x.std(ddof=1))}


def style(ax, title, xl, yl, legend=False):
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_xlabel(xl)
    ax.set_ylabel(yl)
    ax.grid(True, alpha=0.3)
    if legend:
        ax.legend(loc="upper right", fontsize=8)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, name), dpi=150)
    plt.close(fig)


def spectrum(sig):
    sig = np.asarray(sig, float)
    sig = sig - sig.mean()
    f = rfftfreq(len(sig), 1 / fs)
    a = 2 / len(sig) * np.abs(rfft(sig))
    return f, a


def pipeline(sig, window_type="none", low=LOW, high=HIGH, prom_frac=0.3):
    clean = slib.remove_dc(sig)
    filt = slib.butter_bandpass(clean, low, high, fs)
    bpm_fft, f_peak = slib.estimate_bpm_fft(filt, fs, hr_band=HR_BAND, window_type=window_type)
    bpm_pk, pk, ibi, sdnn = slib.estimate_bpm_peaks(
        filt, fs, prominence=prom_frac * (filt.max() - filt.min()))
    return filt, bpm_fft, f_peak, bpm_pk, pk, ibi, sdnn


rng = np.random.default_rng(SEED)
W = (t >= 0) & (t <= 10)   # jendela 10 detik untuk tampilan

# 1 Raw
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.plot(t, x, lw=0.8, label="PPG raw")
style(ax, "Sinyal PPG Mentah (60 s, 100 Hz)", "Waktu (s)", "Amplitudo (a.u.)", True)
save(fig, "01_raw.png")

# 2-4 Operasi sinyal
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.plot(t[W], x[W], label="Asli")
ax.plot(t[W], 2 * x[W], "--", label="Scaling a=2")
ax.plot(t[W], 0.5 * x[W], ":", label="Scaling a=0.5")
style(ax, "Amplitude Scaling  y(t)=a·x(t)", "Waktu (s)", "Amplitudo (a.u.)", True)
save(fig, "02_scaling.png")

shift = int(1.0 * fs)
xs = np.concatenate([np.full(shift, x[0]), x[:-shift]])
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.plot(t[W], x[W], label="Asli")
ax.plot(t[W], xs[W], "--", label="Delay 1 s  x(t-1)")
style(ax, "Time Shifting  y(t)=x(t−t0)", "Waktu (s)", "Amplitudo (a.u.)", True)
save(fig, "03_shift.png")

fig, ax = plt.subplots(figsize=(9, 3.6))
ax.plot(t[W], x[W], label="Asli x(t)")
ax.plot(t[W], x[::-1][W], "--", label="Reversal x(−t)")
style(ax, "Time Reversal  y(t)=x(−t)", "Waktu (s)", "Amplitudo (a.u.)", True)
save(fig, "04_reversal.png")

# 5-6 noise
noise01 = 0.1 * rng.standard_normal(N)
xn = x + noise01
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.plot(t[W], xn[W], lw=0.8, color="tab:red", label="PPG + noise (σ=0.1)")
style(ax, "PPG + Gaussian Noise", "Waktu (s)", "Amplitudo (a.u.)", True)
save(fig, "05_noisy.png")

fig, ax = plt.subplots(figsize=(9, 3.6))
ax.plot(t[W], x[W], label="Raw")
ax.plot(t[W], xn[W], lw=0.7, alpha=0.7, label="Noisy")
style(ax, "Perbandingan Raw vs Noisy PPG", "Waktu (s)", "Amplitudo (a.u.)", True)
save(fig, "06_raw_vs_noisy.png")

# 7 spektrum raw
f, a_raw = spectrum(x)
fig, ax = plt.subplots(figsize=(9, 3.6))
m = f <= 10
ax.plot(f[m], a_raw[m], label="Raw")
ax.axvspan(*HR_BAND, color="green", alpha=0.1, label="Band HR 0.5–4 Hz")
style(ax, "Spektrum Frekuensi PPG Raw (DC dihilangkan)", "Frekuensi (Hz)", "Magnitude", True)
save(fig, "07_spec_raw.png")

# 8-11 filtering + deteksi pada sinyal asli
filt, bpm_fft, f_peak, bpm_pk, pk, ibi, sdnn = pipeline(x)
clean = slib.remove_dc(x)
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.plot(t[W], filt[W], color="tab:green", label="Filtered 0.5–4 Hz")
style(ax, "PPG Setelah Bandpass Butterworth (orde 4, filtfilt)", "Waktu (s)", "Amplitudo (a.u.)", True)
save(fig, "08_filtered.png")

fig, ax = plt.subplots(figsize=(9, 3.6))
ax.plot(t[W], clean[W], alpha=0.7, label="Raw (DC removed)")
ax.plot(t[W], filt[W], label="Filtered")
style(ax, "Perbandingan Raw vs Filtered PPG", "Waktu (s)", "Amplitudo (a.u.)", True)
save(fig, "09_raw_vs_filtered.png")

f2, a_f = spectrum(filt)
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.plot(f2[m], a_raw[m], alpha=0.5, label="Raw")
ax.plot(f2[m], a_f[m], label="Filtered")
ax.axvline(f_peak, color="r", ls="--", label=f"f_peak={f_peak:.3f} Hz")
style(ax, "Spektrum Frekuensi Filtered vs Raw", "Frekuensi (Hz)", "Magnitude", True)
save(fig, "10_spec_filtered.png")

fig, ax = plt.subplots(figsize=(9, 3.6))
ax.plot(t[W], filt[W], label="Filtered")
pw = pk[(t[pk] >= 0) & (t[pk] <= 10)]
ax.plot(t[pw], filt[pw], "rv", label=f"Peak ({len(pk)} total)")
style(ax, "Hasil Peak Detection", "Waktu (s)", "Amplitudo (a.u.)", True)
save(fig, "11_peaks.png")

res["main"] = {"bpm_fft": float(bpm_fft), "f_peak": float(f_peak),
               "bpm_peak": float(bpm_pk), "n_peaks": int(len(pk)),
               "mean_ibi_s": float(np.mean(ibi) / 1000), "sdnn_ms": float(sdnn),
               "ibi_min_ms": float(ibi.min()), "ibi_max_ms": float(ibi.max()),
               "diff_bpm": float(abs(bpm_fft - bpm_pk))}

# Dampak window & parameter prominence (temuan penting)
bh, _ = slib.estimate_bpm_fft(filt, fs, hr_band=HR_BAND, window_type="hann")
res["fft_hann"] = float(bh)
bd, pkd, ibid, sdd = slib.estimate_bpm_peaks(filt, fs)   # default library prominence 10%
res["peak_default_prom0.1"] = {"bpm": float(bd), "n_peaks": int(len(pkd)), "sdnn_ms": float(sdd),
                               "ibi_min_ms": float(ibid.min())}
fig, axs = plt.subplots(2, 1, figsize=(9, 5), sharex=True)
MA = (t >= 20) & (t <= 40)
axs[0].plot(t[MA], x[MA], lw=0.8, label="Raw")
style(axs[0], "Motion Artifact pada Rekaman Asli (±25–30 s)", "", "Amplitudo (a.u.)", True)
axs[1].plot(t[MA], filt[MA], label="Filtered")
q1 = pkd[(t[pkd] >= 20) & (t[pkd] <= 40)]
q2 = pk[(t[pk] >= 20) & (t[pk] <= 40)]
axs[1].plot(t[q1], filt[q1], "o", mfc="none", ms=11, color="orange", label="Prominence 10% (ada puncak palsu)")
axs[1].plot(t[q2], filt[q2], "rv", label="Prominence 30% (final)")
style(axs[1], "", "Waktu (s)", "Amplitudo (a.u.)", True)
save(fig, "15_artifact.png")

# Sebelum vs sesudah filter (pada sinyal noisy sedang)
raw_bpm_fft, raw_f = slib.estimate_bpm_fft(slib.remove_dc(xn), fs, hr_band=HR_BAND, window_type="none")
raw_bpm_pk, raw_pk, _, _ = slib.estimate_bpm_peaks(slib.remove_dc(xn), fs)
fl_n, fb_fft, _, fb_pk, fpk, _, _ = pipeline(xn)
res["filter_effect_noise0.1"] = {
    "before": {"bpm_fft": float(raw_bpm_fft), "bpm_peak": float(raw_bpm_pk), "n_peaks": int(len(raw_pk))},
    "after": {"bpm_fft": float(fb_fft), "bpm_peak": float(fb_pk), "n_peaks": int(len(fpk))}}

# 12 + eksperimen noise
rows = []
fig, axs = plt.subplots(len(NOISE_LEVELS) + 1, 1, figsize=(9, 8), sharex=True)
axs[0].plot(t[W], filt[W], label="Tanpa noise")
axs[0].legend(loc="upper right", fontsize=8)
axs[0].set_ylabel("Amp.")
axs[0].grid(alpha=0.3)
axs[0].set_title("Perbandingan Hasil pada Beberapa Level Noise (filtered + peak)", fontweight="bold")
for i, s in enumerate(NOISE_LEVELS, start=1):
    errs_fft, errs_pk = [], []
    for rep in range(30):                      # 30 realisasi acak -> rata-rata stabil
        r = np.random.default_rng(1000 + rep)
        xr = x + s * r.standard_normal(N)
        _, b1, _, b2, p2, _, _ = pipeline(xr)
        errs_fft.append(b1)
        errs_pk.append((b2, len(p2)))
    r0 = np.random.default_rng(SEED)
    xr = x + s * r0.standard_normal(N)
    fr, b1, fp, b2, p2, ibi2, sd2 = pipeline(xr)
    ub, upk, _, _ = slib.estimate_bpm_peaks(slib.remove_dc(xr), fs)   # TANPA filter
    rows.append({"sigma": s, "bpm_fft": float(b1), "bpm_peak": float(b2), "n_peaks": int(len(p2)),
                 "sdnn_ms": float(sd2),
                 "unfiltered_bpm_peak": float(ub), "unfiltered_n_peaks": int(len(upk)),
                 "peak_bpm_mean30": float(np.mean([e[0] for e in errs_pk])),
                 "peak_bpm_std30": float(np.std([e[0] for e in errs_pk])),
                 "peak_n_mean30": float(np.mean([e[1] for e in errs_pk])),
                 "fft_bpm_mean30": float(np.mean(errs_fft)),
                 "fft_bpm_std30": float(np.std(errs_fft))})
    axs[i].plot(t[W], fr[W], color="tab:orange", label=f"σ={s}")
    pp = p2[(t[p2] >= 0) & (t[p2] <= 10)]
    axs[i].plot(t[pp], fr[pp], "rv", ms=4)
    axs[i].legend(loc="upper right", fontsize=8)
    axs[i].set_ylabel("Amp.")
    axs[i].grid(alpha=0.3)
axs[-1].set_xlabel("Waktu (s)")
save(fig, "12_noise_levels.png")
res["noise_experiment"] = rows

# Perbandingan dengan band library default (0.7-3.0) -> tunjukkan sensitivitas parameter
alt = pipeline(x, low=0.7, high=3.0)
res["band_0.7_3.0"] = {"bpm_fft": float(alt[1]), "bpm_peak": float(alt[3]), "n_peaks": int(len(alt[4]))}

# Sensitivitas HR dari moving window 10 s (opsional)
win = int(10 * fs)
step = int(5 * fs)
mw = []
for s0 in range(0, N - win + 1, step):
    seg = filt[s0:s0 + win]
    b, _ = slib.estimate_bpm_fft(seg, fs, hr_band=HR_BAND)
    mw.append((float(t[s0]), float(b)))
res["moving_window"] = mw
fig, ax = plt.subplots(figsize=(9, 3.2))
ax.plot([a for a, _ in mw], [b for _, b in mw], "o-", label="BPM FFT (window 10 s)")
style(ax, "Moving-window Heart Rate", "Waktu awal window (s)", "BPM", True)
save(fig, "13_moving_hr.png")

# Diagram blok
fig, ax = plt.subplots(figsize=(11, 2.2))
ax.axis("off")
steps = ["PPG\nInput", "Pre-\nprocessing", "Bandpass\n0.5–4 Hz", "Peak\nDetection", "FFT\nAnalysis", "HR\nEstimation", "BPM\nOutput"]
for i, s in enumerate(steps):
    ax.text(i, 0, s, ha="center", va="center", fontsize=10, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.5", fc="#dbeafe", ec="#1d4ed8"))
    if i < len(steps) - 1:
        ax.annotate("", xy=(i + 0.62, 0), xytext=(i + 0.38, 0), arrowprops=dict(arrowstyle="->", lw=1.6))
ax.set_xlim(-0.6, len(steps) - 0.4)
ax.set_ylim(-0.6, 0.6)
save(fig, "14_block_diagram.png")

with open(os.path.join(HERE, "results.json"), "w") as fh:
    json.dump(res, fh, indent=2)
print(json.dumps(res, indent=2))
