import numpy as np
from scipy.signal import butter, filtfilt


def butter_bandpass(data, lowcut, highcut, fs, order=4):
    """
    Penerapan filter Butterworth Band-pass dengan validasi Nyquist penuh
    (lowcut dan highcut) serta validasi panjang sinyal untuk filtfilt.
    """
    data = np.asarray(data, dtype=float).flatten()
    nyq = 0.5 * fs

    if lowcut <= 0:
        raise ValueError("lowcut harus > 0 Hz.")

    # Validasi batas Nyquist untuk highcut DAN lowcut agar robust
    # terhadap fs rendah, bukan cuma highcut seperti versi sebelumnya.
    margin = 0.01 * nyq
    if highcut >= nyq:
        highcut = nyq - margin
        print(f"Warning: highcut disesuaikan menjadi {highcut:.3f} Hz (batas Nyquist).")
    if lowcut >= highcut:
        lowcut = max(highcut - margin, margin)
        print(f"Warning: lowcut disesuaikan menjadi {lowcut:.3f} Hz (bertabrakan dengan highcut).")

    low = lowcut / nyq
    high = highcut / nyq
    b, a = butter(order, [low, high], btype="band")

    # filtfilt butuh panjang sinyal > padlen (default 3 * max(len(a), len(b)))
    min_len = 3 * max(len(a), len(b))
    if data.size <= min_len:
        raise ValueError(
            f"Sinyal terlalu pendek untuk filtfilt (panjang={data.size}, "
            f"minimal diperlukan >{min_len}). Kurangi 'order' atau gunakan sinyal lebih panjang."
        )

    y = filtfilt(b, a, data)
    return y
