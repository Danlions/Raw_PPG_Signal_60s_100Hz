import numpy as np


def remove_dc(signal):
    """Menghilangkan komponen DC (detrending) dengan mengurangi rata-rata."""
    sig = np.asarray(signal, dtype=float).flatten()
    if sig.size == 0:
        return sig
    return sig - np.mean(sig)


def normalize_minmax(signal):
    """Normalisasi sinyal ke rentang [0, 1]."""
    sig = np.asarray(signal, dtype=float).flatten()
    if sig.size == 0:
        return sig
    s_min, s_max = np.min(sig), np.max(sig)
    if s_max == s_min:
        return sig - s_min
    return (sig - s_min) / (s_max - s_min)


def apply_window(signal, window_type="hann"):
    """
    Menerapkan window function sebelum FFT untuk mengurangi spectral leakage.

    window_type: 'hann' (default), 'hamming', atau 'none'
    """
    sig = np.asarray(signal, dtype=float).flatten()
    n = sig.size
    if n == 0 or window_type == "none":
        return sig

    if window_type == "hann":
        win = np.hanning(n)
    elif window_type == "hamming":
        win = np.hamming(n)
    else:
        raise ValueError(f"window_type tidak dikenal: {window_type}")

    return sig * win
