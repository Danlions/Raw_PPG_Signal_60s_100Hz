import numpy as np
from scipy.fft import fft, fftfreq

from .preprocessing import apply_window


def _parabolic_interpolation(amp, idx):
    """Interpolasi parabolik di sekitar puncak untuk presisi sub-bin frekuensi."""
    if idx <= 0 or idx >= len(amp) - 1:
        return 0.0
    alpha, beta, gamma = amp[idx - 1], amp[idx], amp[idx + 1]
    denom = alpha - 2 * beta + gamma
    if denom == 0:
        return 0.0
    return 0.5 * (alpha - gamma) / denom


def estimate_bpm_fft(signal, fs, hr_band=(0.7, 3.5), window_type="hann", zero_pad_factor=4):
    """
    Estimasi BPM menggunakan FFT pada rentang fisiologis.

    hr_band: (low_hz, high_hz) default setara 42-210 BPM.
    window_type: window function sebelum FFT ('hann', 'hamming', 'none') untuk
        mengurangi spectral leakage.
    zero_pad_factor: melipatgandakan panjang FFT (zero-padding) untuk memperhalus
        resolusi frekuensi hasil (interpolasi, bukan menambah info baru).

    Catatan: metode ini menghasilkan SATU nilai BPM rata-rata untuk seluruh
    window sinyal. Untuk variabilitas denyut per-beat (HRV), gunakan
    peak_detection.estimate_bpm_peaks sebagai pembanding/validasi.
    """
    sig = np.asarray(signal, dtype=float).flatten()
    n_orig = len(sig)
    if n_orig == 0:
        return 0.0, 0.0

    sig = apply_window(sig, window_type=window_type)

    n_fft = int(n_orig * max(1, zero_pad_factor))
    T = 1.0 / fs

    yf = fft(sig, n=n_fft)
    xf = fftfreq(n_fft, T)[: n_fft // 2]
    amplitude = 2.0 / n_orig * np.abs(yf[: n_fft // 2])

    mask = (xf >= hr_band[0]) & (xf <= hr_band[1])
    if not np.any(mask):
        return 0.0, 0.0

    idx_offset = np.argmax(mask)
    xf_masked = xf[mask]
    amp_masked = amplitude[mask]

    idx_max = int(np.argmax(amp_masked))
    global_idx = idx_offset + idx_max

    # Perhalus estimasi puncak dengan interpolasi parabolik pada spektrum penuh
    delta = _parabolic_interpolation(amplitude, global_idx)
    freq_resolution = fs / n_fft
    f_peak = xf_masked[idx_max] + delta * freq_resolution

    bpm = f_peak * 60.0
    return bpm, f_peak
