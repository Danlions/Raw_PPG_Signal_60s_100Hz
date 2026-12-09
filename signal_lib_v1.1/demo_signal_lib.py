"""
Demo & validasi signal_lib menggunakan sinyal PPG sintetis.
Sinyal sintetis dipakai agar BPM "ground truth" diketahui pasti,
sehingga akurasi pipeline bisa diverifikasi secara kuantitatif
(baik untuk laporan maupun demo).
"""

import numpy as np
import signal_lib as slib


def generate_synthetic_ppg(fs, duration_sec, true_bpm, noise_level=0.05):
    """Membuat sinyal PPG sintetis: gelombang dasar + harmonik ke-2 + noise."""
    t = np.arange(0, duration_sec, 1.0 / fs)
    f_true = true_bpm / 60.0
    sig = (
        1.0 * np.sin(2 * np.pi * f_true * t)
        + 0.3 * np.sin(2 * np.pi * 2 * f_true * t)  # harmonik dikrotik
        + 0.5  # offset DC
    )
    sig += noise_level * np.random.randn(len(t))
    return sig, t


def run_pipeline(raw_signal, fs, label):
    clean = slib.remove_dc(raw_signal)
    norm = slib.normalize_minmax(clean)
    filtered = slib.butter_bandpass(norm, lowcut=0.7, highcut=3.0, fs=fs)

    bpm_fft, f_peak = slib.estimate_bpm_fft(filtered, fs=fs)
    bpm_peaks, peaks_idx, ibi, hrv_sdnn = slib.estimate_bpm_peaks(filtered, fs=fs)

    print(f"--- {label} (fs={fs} Hz) ---")
    print(f"  BPM (FFT)         : {bpm_fft:.2f}  (f_peak={f_peak:.3f} Hz)")
    print(f"  BPM (Peak-detect) : {bpm_peaks:.2f}  ({len(peaks_idx)} puncak terdeteksi)")
    print(f"  HRV (SDNN)        : {hrv_sdnn:.2f} ms")
    return bpm_fft, bpm_peaks


if __name__ == "__main__":
    print(f"=== Validasi signal_lib v{slib.__version__} ===\n")

    TRUE_BPM = 75.0
    FS_ORIGINAL = 100
    DURATION = 30  # detik

    np.random.seed(42)
    raw, t = generate_synthetic_ppg(FS_ORIGINAL, DURATION, TRUE_BPM)

    print(f"Ground truth BPM: {TRUE_BPM}\n")
    bpm_fft, bpm_peaks = run_pipeline(raw, FS_ORIGINAL, "Sinyal asli")

    print(f"\nSelisih FFT terhadap ground truth   : {abs(bpm_fft - TRUE_BPM):.2f} BPM")
    print(f"Selisih Peak-detect terhadap ground truth: {abs(bpm_peaks - TRUE_BPM):.2f} BPM")

    print("\n--- PENGUJIAN ROBUSTNESS (resampling yang benar, anti-aliasing) ---")
    for test_fs in [100, 50, 25]:
        resampled = slib.resample_signal(raw, FS_ORIGINAL, test_fs)
        try:
            run_pipeline(resampled, test_fs, f"Resampled ke {test_fs} Hz")
        except Exception as e:
            print(f"Pengujian FS {test_fs} Hz: Gagal - {e}")
        print()
