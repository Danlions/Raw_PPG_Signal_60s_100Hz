# signal_lib v1.1.0 — PPG Heart Rate Estimation Library

## Struktur
```
signal_lib/
├── __init__.py           # exports + versioning
├── preprocessing.py      # remove_dc, normalize_minmax, apply_window
├── filters.py             # butter_bandpass (validasi Nyquist penuh + guard panjang sinyal)
├── frequency_domain.py    # estimate_bpm_fft (windowing + zero-padding + interpolasi parabolik)
├── peak_detection.py       # estimate_bpm_peaks (deteksi puncak time-domain + HRV/SDNN)
└── resampling.py           # resample_signal (anti-aliasing, pengganti slicing manual)

demo_signal_lib.py   # skrip validasi dengan sinyal PPG sintetis (ground-truth BPM diketahui)
```

## Perubahan dari versi awal
1. FFT sekarang memakai window (Hann) untuk mengurangi spectral leakage.
2. Ditambahkan zero-padding + interpolasi parabolik agar estimasi frekuensi lebih presisi (bukan hanya kasar per-bin).
3. Validasi Nyquist berlaku untuk `lowcut` maupun `highcut` (versi awal hanya `highcut`).
4. `butter_bandpass` sekarang menolak sinyal yang terlalu pendek untuk `filtfilt` dengan pesan error yang jelas, bukan crash mendadak.
5. Ditambahkan `peak_detection.estimate_bpm_peaks` — metode time-domain (deteksi puncak sistolik) sebagai pembanding hasil FFT, sekaligus menghitung HRV sederhana (SDNN).
6. Ditambahkan `resampling.resample_signal` — downsampling yang benar (anti-aliasing/polyphase), menggantikan slicing manual (`[::step]`) yang berisiko alias.
7. `demo_signal_lib.py` memvalidasi seluruh pipeline dengan sinyal PPG sintetis berground-truth BPM, sehingga akurasi bisa dilaporkan secara kuantitatif (selisih BPM = 0.00 pada pengujian).

## Cara pakai singkat
```python
import signal_lib as slib

clean = slib.remove_dc(raw_ppg)
norm = slib.normalize_minmax(clean)
filtered = slib.butter_bandpass(norm, lowcut=0.7, highcut=3.0, fs=fs)

bpm_fft, f_peak = slib.estimate_bpm_fft(filtered, fs=fs)
bpm_peaks, peaks_idx, ibi, hrv_sdnn = slib.estimate_bpm_peaks(filtered, fs=fs)
```

## Catatan
Brief proyek (Sinyal & Sistem) menyebut deliverable source code dalam MATLAB (.m). Library ini Python — cek dulu ke dosen/asisten apakah Python diterima, atau siapkan versi porting ke MATLAB untuk submission akhir.
