import numpy as np
from scipy.signal import find_peaks


def estimate_bpm_peaks(signal, fs, min_bpm=40, max_bpm=220, prominence=None):
    """
    Estimasi BPM dari domain waktu dengan mendeteksi puncak (systolic peak)
    pada sinyal PPG yang sudah difilter. Berguna sebagai pembanding hasil FFT
    dan untuk menghitung variabilitas denyut (HRV) per-beat.

    Return:
        bpm         : rata-rata BPM dari inter-beat interval (IBI)
        peaks_idx   : indeks sampel tiap puncak yang terdeteksi
        ibi_ms      : list interval antar-denyut dalam milidetik
        hrv_sdnn_ms : standar deviasi IBI (metrik HRV sederhana), dalam ms
    """
    sig = np.asarray(signal, dtype=float).flatten()
    if sig.size == 0:
        return 0.0, np.array([]), np.array([]), 0.0

    # Jarak minimum antar-puncak berdasarkan batas BPM maksimum yang wajar,
    # supaya tidak mendeteksi puncak ganda pada satu denyut.
    min_distance_samples = max(1, int(fs * 60.0 / max_bpm))

    if prominence is None:
        prominence = 0.1 * (np.max(sig) - np.min(sig)) if sig.size > 1 else None

    peaks_idx, _ = find_peaks(sig, distance=min_distance_samples, prominence=prominence)

    if len(peaks_idx) < 2:
        return 0.0, peaks_idx, np.array([]), 0.0

    ibi_samples = np.diff(peaks_idx)
    ibi_ms = ibi_samples / fs * 1000.0

    # Buang IBI di luar rentang fisiologis wajar (artefak deteksi)
    min_ibi = 60000.0 / max_bpm
    max_ibi = 60000.0 / min_bpm
    valid = (ibi_ms >= min_ibi) & (ibi_ms <= max_ibi)
    ibi_valid = ibi_ms[valid]

    if ibi_valid.size == 0:
        return 0.0, peaks_idx, ibi_ms, 0.0

    bpm = 60000.0 / np.mean(ibi_valid)
    hrv_sdnn_ms = float(np.std(ibi_valid, ddof=1)) if ibi_valid.size > 1 else 0.0

    return bpm, peaks_idx, ibi_valid, hrv_sdnn_ms
