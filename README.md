# Deteksi Heart Rate (BPM) dari Sinyal PPG (60 s @ 100 Hz)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Danlions/Raw_PPG_Signal_60s_100Hz/blob/main/workflow_presentasi/PPG_Heart_Rate_Colab.ipynb)

Proyek Mata Kuliah **Sinyal & Sistem** — Pemrosesan sinyal Photoplethysmography (PPG) mulai dari pembacaan data mentah, operasi dasar sinyal, analisis domain waktu & frekuensi (FFT), perancangan filter *Butterworth Bandpass* (*zero-phase*), deteksi puncak sistolik (*Peak Detection*), estimasi Heart Rate (BPM) & HRV (SDNN), hingga eksperimen pengaruh noise.

---

## Ringkasan Hasil Utama (`raw_ppg_signal_60s_100Hz.csv`)

| Metrik | Nilai |
|---|---|
| Dataset | $N = 6000$ sampel, $F_s = 100\text{ Hz}$, $T_s = 0.01\text{ s}$, Durasi $T = 60\text{ s}$ |
| Filter | Butterworth Bandpass orde 4, cutoff $0.5\text{–}4.0\text{ Hz}$ ($30\text{–}240\text{ BPM}$), `filtfilt` |
| **HR — Peak Detection** (`prominence = 30%`, `distance = 27`) | **72.24 BPM** (72 puncak, mean IBI `0.831 s`, SDNN `32.0 ms`) |
| **HR — FFT (Tanpa Window)** | **73.12 BPM** ($f_{\text{peak}} = 1.219\text{ Hz}$, selisih `0.88 BPM` / `1.2%` vs Peak) |
| **HR — FFT (Window Hann)** | **70.12 BPM** ($f_{\text{peak}} = 1.169\text{ Hz}$) |
| Variasi HR (*Moving Window* 10 s) | `68.3 – 75.1 BPM` |
| Efek Filter pada Noise ($\sigma = 0.1$) | Tanpa filter: `122.8 BPM` (131 puncak) $\rightarrow$ Dengan filter: `72.2 BPM` (72 puncak) |

---

## Struktur Repository

```text
Raw_PPG_Signal_60s_100Hz/
├── raw_ppg_signal_60s_100Hz.csv          # Dataset utama (60 s, 100 Hz)
├── Presentasi_PPG_Heart_Rate.pptx        # Slide presentasi (16 slide, 8 pembicara + speaker notes)
├── Presentasi_PPG_Heart_Rate.pdf         # Versi PDF slide presentasi
├── README_Presentasi.md                  # Skenario ubah parameter (Fs, cutoff, noise, distance, prominence)
├── Panduan_MATLAB_dan_Penjelasan.md      # Panduan MATLAB Online & pembagian 8 pembicara
├── workflow_presentasi/                  # 1 FOLDER LENGKAP: Terpisah (gaya Colab) + Keseluruhan
│   ├── PPG_Heart_Rate_Colab.ipynb        # Notebook Google Colab (per bagian + 1 cell keseluruhan)
│   ├── ppg_main_keseluruhan.m            # Script MATLAB keseluruhan
│   ├── ppg_full_pipeline.py              # Script Python keseluruhan
│   ├── matlab_per_bagian/                # Script MATLAB terpisah per tahap (step00..step07 + run_all)
│   └── README.md                         # Panduan 7 poin demo + Jawaban 16 Pertanyaan Wajib
├── matlab/                               # Script MATLAB terintegrasi (ppg_main.m)
├── signal_lib_v1.1/                      # Pustaka modular Python (preprocessing, filters, fft, peaks, resampling)
├── figures/                              # 12 grafik wajib + grafik pendukung
├── analysis_ppg.py                       # Pipeline analisis Python
├── scenarios_ppg.py                      # Skrip eksperimen skenario parameter
└── results.json / scenarios.json         # Output numerik terverifikasi
```

---

## Panduan Demo & Presentasi (7 Kriteria Wajib)

Panduan lengkap untuk 7 poin presentasi (**1. source code/workflow, 2. menjalankan program, 3. algoritma, 4. parameter, 5. alasan pemilihan metode, 6. input & output tiap proses, 7. interpretasi hasil**) beserta **jawaban lengkap 16 Pertanyaan Wajib Saat Presentasi** tersedia di:

- **[`workflow_presentasi/README.md`](workflow_presentasi/README.md)** — 7 poin demo & 16 Q&A wajib
- **[`README_Presentasi.md`](README_Presentasi.md)** — Skenario ubah parameter saat demo (`Fs`, `cutoff`, `σ noise`, `distance`, `prominence`, `window`)
- **[`Panduan_MATLAB_dan_Penjelasan.md`](Panduan_MATLAB_dan_Penjelasan.md)** — Cara pakai MATLAB Online & pembagian tugas 8 orang

### Cara Cepat Menjalankan
- **Google Colab (paling mudah untuk demo per bagian):** Klik tombol **Open in Colab** di bagian atas README ini.
- **MATLAB Online:** Upload `matlab/ppg_main.m` (atau folder `workflow_presentasi/matlab_per_bagian/`) bersama `raw_ppg_signal_60s_100Hz.csv` ke MATLAB Online lalu klik **Run**.
- **Python Lokal:**
  ```bash
  python analysis_ppg.py
  python scenarios_ppg.py
  ```
