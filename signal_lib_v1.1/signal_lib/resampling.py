import numpy as np
from scipy.signal import resample_poly
from math import gcd


def resample_signal(signal, fs_original, fs_target):
    """
    Downsample/upsample sinyal dengan benar menggunakan filter anti-aliasing
    (polyphase filtering), bukan slicing langsung yang berisiko aliasing.
    """
    sig = np.asarray(signal, dtype=float).flatten()
    if sig.size == 0 or fs_original == fs_target:
        return sig

    g = gcd(int(fs_original), int(fs_target))
    up = int(fs_target) // g
    down = int(fs_original) // g
    return resample_poly(sig, up, down)
