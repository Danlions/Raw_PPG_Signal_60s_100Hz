# Folder `workflow_presentasi` — Demo Terpisah (Gaya Google Colab) & Keseluruhan

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Danlions/Raw_PPG_Signal_60s_100Hz/blob/main/workflow_presentasi/PPG_Heart_Rate_Colab.ipynb)

Folder ini dibuat khusus untuk **demo & presentasi** sehingga tim dapat menunjukkan **bagian per bagian** (seperti Google Colab) sekaligus **program keseluruhan** dalam satu tempat.

---

## 1. Struktur Isi Folder (Terpisah vs Keseluruhan)

| File / Folder | Jenis | Kegunaan saat Presentasi |
|---|---|---|
| `PPG_Heart_Rate_Colab.ipynb` | **Terpisah per cell + 1 cell keseluruhan** | Buka langsung di Google Colab / Jupyter / VS Code. Jalankan tahap demi tahap (`Shift+Enter`), atau langsung jalankan Bagian 8 untuk demo 1 klik. Otomatis mengunduh CSV dari GitHub. |
| `matlab_per_bagian/` | **Terpisah per tahap (MATLAB)** | `step00_setup.m` s.d. `step07_compare_noise.m` + `run_all_steps.m`. Cocok untuk menjelaskan tiap blok di MATLAB Online secara bergantian. |
| `ppg_main_keseluruhan.m` | **Keseluruhan (MATLAB)** | 1 script MATLAB terintegrasi penuh (Tahap 2–15, menghasilkan 12 grafik wajib + tabel). |
| `ppg_full_pipeline.py` | **Keseluruhan (Python)** | 1 script Python terintegrasi penuh (menghasilkan semua grafik & `results.json`). |

---

## 2. Panduan Menunjukkan 7 Poin Wajib Saat Demo

### Poin 1 — Menunjukkan Source Code / Workflow
- Tampilkan alur: `Raw PPG -> Preprocessing (DC Removal) -> Bandpass Filter (0.5-4 Hz) -> [Jalur A: FFT] & [Jalur B: Peak Detection] -> Estimasi BPM -> Validasi Noise`.
- Untuk penjelasan bertahap, buka `PPG_Heart_Rate_Colab.ipynb` atau `matlab_per_bagian/step01..step07`.
- Untuk menunjukkan integrasi utuh, buka `ppg_main_keseluruhan.m` atau `ppg_full_pipeline.py`.

### Poin 2 — Menjalankan Program
- **Google Colab:** klik badge *Open in Colab* di atas → `Runtime -> Run all` (atau jalankan per cell).
- **MATLAB Online:** upload `ppg_main_keseluruhan.m` (atau isi `matlab_per_bagian/`) + `raw_ppg_signal_60s_100Hz.csv` ke folder yang sama → klik **Run**.
- **Lokal (Python):** `python workflow_presentasi/ppg_full_pipeline.py`.

### Poin 3 — Menjelaskan Algoritma
1. **DC Removal:** $x_c[n] = x[n] - \bar{x}$ untuk menghilangkan offset rata-rata (komponen 0 Hz).
2. **Bandpass Filtering:** Butterworth orde 4 (`butter`) diterapkan maju-mundur (`filtfilt`) agar fase = 0 (tidak menggeser lokasi puncak).
3. **Domain Frekuensi (FFT):** Hitung magnitudo spektrum satu sisi dengan *zero-padding* 4× + interpolasi parabolik pada rentang $0.5\text{–}4\text{ Hz}$, ambil $f_{\text{peak}}$ terbesar, lalu $\text{BPM} = 60 \times f_{\text{peak}}$.
4. **Domain Waktu (Peak Detection):** Deteksi puncak lokal (`findpeaks` / `find_peaks`) dengan batas jarak minimum dan *prominence*, hitung $\text{IBI}_i = t_{i+1} - t_i$, saring IBI fisiologis ($40\text{–}220\text{ BPM}$), lalu $\text{BPM} = 60 / \text{mean}(\text{IBI})$ dan $\text{SDNN} = \text{std}(\text{IBI})$.

### Poin 4 — Menjelaskan Parameter
| Parameter | Nilai | Arti & Dampak Jika Diubah |
|---|---|---|
| `Fs` | `100 Hz` | Frekuensi sampling (Nyquist = 50 Hz). Salah menuliskan `Fs` membuat BPM ikut terskala proporsional. |
| `fLow` / `fHigh` | `0.5 Hz` / `4.0 Hz` | Batas lolos filter (30–240 BPM). Jika `fLow >= 1.5 Hz`, komponen dasar 1.2 Hz terbuang dan FFT mengunci harmonik ke-2 (~149 BPM). |
| `filtOrder` | `4` | Orde Butterworth. Makin tinggi makin tajam potongannya, tapi lebih sensitif pada sinyal pendek. |
| `MinPeakDistance` | `27 sampel` (`0.27 s`) | Jarak minimum antar puncak (`floor(Fs * 60 / 220)`). Terlalu besar (misal 80–100 sampel) membuat detak asli terlewat. |
| `MinPeakProminence` | `30%` rentang | Seberapa menonjol puncak dibanding lembah sekitarnya. Pada 10%, *motion artifact* (detik 25–30) menimbulkan puncak palsu (75 puncak, SDNN 102 ms); pada 30% bersih (72 puncak, SDNN 32 ms). |
| `sigma` noise | `0.02, 0.1, 0.3` | Standar deviasi Gaussian noise untuk menguji ketahanan pipeline. |

### Poin 5 — Alasan Pemilihan Metode
- **Butterworth Bandpass:** Respons magnitudo datar (*maximally flat*) di passband sehingga bentuk gelombang pulsa PPG tidak rusak oleh riak (*ripple*).
- **`filtfilt` (Zero-Phase):** Filter biasa menggeser waktu (*phase shift*); `filtfilt` memfilter dua arah sehingga posisi puncak sistolik tepat di waktunya.
- **Gabungan FFT + Peak Detection:** FFT sangat stabil untuk estimasi laju rata-rata (tahan noise di luar band), sedangkan Peak Detection memberi informasi tiap detak (IBI & HRV/SDNN). Membandingkan keduanya berfungsi sebagai validasi silang.

### Poin 6 — Input & Output Setiap Proses
| Tahap | Input | Output |
|---|---|---|
| 1. Load Data | `raw_ppg_signal_60s_100Hz.csv` | `t`, `x` ($N=6000$, $F_s=100\text{ Hz}$, $T=60\text{ s}$, mean $1.006$, std $0.421$) |
| 2. Operasi Sinyal | `x(t)` | `x_scaled`, `x_shift`, `x_rev`, `x_noisy` ($\sigma=0.1$) |
| 3. DC Removal | `x(t)` | `x_clean` (mean $\approx 0$, bebas offset DC) |
| 4. Bandpass Filter | `x_clean`, `[0.5, 4.0] Hz` | `x_filt` (bebas baseline drift <0.5 Hz & noise >4 Hz) |
| 5. FFT Analysis | `x_filt`, `Fs` | Spektrum frekuensi, $f_{\text{peak}} = 1.219\text{ Hz}$, $\text{BPM}_{\text{FFT}} = 73.12\text{ BPM}$ (Hann: $70.12\text{ BPM}$) |
| 6. Peak Detection | `x_filt`, `dist=27`, `prom=30%` | 72 puncak, $\text{mean IBI} = 0.831\text{ s}$, $\text{BPM}_{\text{peak}} = 72.24\text{ BPM}$, $\text{SDNN} = 32.0\text{ ms}$ |
| 7. Uji Noise | `x` + noise ($\sigma=0.02, 0.1, 0.3$) | Tanpa filter: melonjak 80–159 BPM; Dengan filter: stabil ~72.2 BPM (peak) & ~73.1 BPM (FFT) |

### Poin 7 — Interpretasi Hasil
- Heart rate subjek berada pada rentang normal dewasa istirahat, sekitar **72–73 BPM** (Peak: `72.24 BPM`, FFT tanpa window: `73.12 BPM`, selisih `0.88 BPM` / `1.2%`).
- Analisis *moving window* 10 detik menunjukkan HR subjek tidak statis melainkan bervariasi wajar antara **68.3–75.1 BPM** selama 60 detik.
- Terdapat *motion artifact* pada detik **25–30** yang langsung memicu puncak palsu bila `prominence` terlalu rendah (10%).
- Filtering terbukti krusial: pada noise $\sigma = 0.1$, peak detection tanpa filter salah total (`122.8 BPM`, 131 puncak), sedangkan setelah bandpass kembali akurat (`72.2 BPM`, 72 puncak).

---

## 3. Jawaban 16 Pertanyaan Wajib Saat Presentasi

1. **Apa karakteristik sinyal PPG?**
   Sinyal optik non-invasif yang bersifat **kuasi-periodik** mengikuti perubahan volume darah tiap detak jantung. Setiap siklus terdiri dari kenaikan tajam menuju **puncak sistolik** (*systolic peak*) diikuti penurunan dengan lekukan kecil (*dicrotic notch*). Sinyal PPG mentah umumnya memiliki offset DC tinggi, *baseline drift* frekuensi rendah, dan sensitif terhadap gerakan.

2. **Berapa sampling frequency dataset?**
   **100 Hz** (100 sampel per detik), sehingga periode sampling $T_s = 1/F_s = 0.01\text{ s}$. Dengan $N = 6000$ sampel, durasi total rekaman adalah $T = N/F_s = 60\text{ detik}$, dan frekuensi Nyquist-nya $F_s/2 = 50\text{ Hz}$ (jauh di atas band jantung $0.5\text{–}4\text{ Hz}$).

3. **Mengapa sinyal perlu diproses?**
   Karena sinyal PPG mentah dari sensor masih mengandung komponen DC (rata-rata $\approx 1.006$), *baseline drift* akibat pernapasan/geseran sensor, serta noise frekuensi tinggi. Tanpa pemrosesan, puncak palsu mudah terdeteksi dan spektrum FFT didominasi komponen 0 Hz.

4. **Mengapa sinyal perlu difilter?**
   Untuk membuang komponen frekuensi di luar rentang fisiologis detak jantung manusia ($0.5\text{–}4\text{ Hz}$ atau $30\text{–}240\text{ BPM}$). Frekuensi $<0.5\text{ Hz}$ adalah *baseline drift*, sedangkan $>4\text{ Hz}$ adalah noise elektronik/gerakan cepat. Buktinya, pada noise $\sigma=0.1$, tanpa filter terdeteksi 131 puncak (`122.8 BPM`), sedangkan setelah filter kembali tepat 72 puncak (`72.2 BPM`).

5. **Filter apa yang digunakan?**
   **Butterworth Bandpass Filter** orde 4 dengan rentang cutoff **0.5–4.0 Hz**, diterapkan secara *zero-phase* menggunakan fungsi **`filtfilt`**.

6. **Mengapa memilih filter tersebut?**
   - **Butterworth** memiliki respons magnitudo paling datar (*maximally flat*) di passband sehingga tidak menimbulkan *ripple* yang merusak bentuk puncak sistolik.
   - **`filtfilt`** memfilter maju lalu mundur sehingga pergeseran fasenya nol (*zero-phase distortion*), menjaga posisi waktu tiap puncak tetap akurat untuk perhitungan IBI.

7. **Apa arti cutoff frequency?**
   Frekuensi batas di mana daya sinyal mulai diredam oleh filter sebesar **-3 dB** (amplitudo turun menjadi $\approx 70.7\%$). Pada bandpass $0.5\text{–}4.0\text{ Hz}$, `0.5 Hz` adalah *lower cutoff* (batas bawah) dan `4.0 Hz` adalah *upper cutoff* (batas atas).

8. **Bagaimana perubahan sinyal sebelum dan setelah filtering?**
   - **Domain waktu:** Garis dasar menjadi rata di sekitar 0 (baseline drift hilang), riak noise halus hilang, dan puncak sistolik terlihat bersih serta seragam.
   - **Domain frekuensi (FFT):** Puncak frekuensi sangat rendah ($\approx 0.03\text{ Hz}$) dan komponen $>4\text{ Hz}$ hilang teredam, sementara puncak utama detak jantung ($\approx 1.2\text{ Hz}$) dan harmonik ke-2 ($\approx 2.4\text{ Hz}$) tetap terjaga.

9. **Bagaimana peak dideteksi?**
   Menggunakan algoritma pencari maksimum lokal (`findpeaks` di MATLAB / `find_peaks` di SciPy) pada sinyal terfilter dengan dua syarat:
   - **`MinPeakDistance` = 27 sampel (0.27 s)** — berasal dari batas fisiologis maks 220 BPM agar satu detak tidak terhitung dua kali.
   - **`MinPeakProminence` = 30% dari rentang amplitudo** — memastikan hanya puncak sistolik yang benar-benar menonjol yang dihitung, bukan gelombang kecil akibat artifact.

10. **Bagaimana BPM dihitung?**
    - **Dari Peak Detection (domain waktu):** Hitung jarak waktu antar puncak berurutan $\text{IBI}_i = t_{i+1} - t_i$, ambil rata-ratanya ($\text{mean IBI} = 0.831\text{ s}$), lalu:
      $$\text{BPM} = \frac{60}{\text{mean}(\text{IBI})} = \frac{60}{0.831} \approx 72.24\text{ BPM}$$
    - **Dari FFT (domain frekuensi):** Ambil frekuensi dominan $f_{\text{peak}} = 1.219\text{ Hz}$ pada band $0.5\text{–}4\text{ Hz}$, lalu:
      $$\text{BPM} = 60 \times f_{\text{peak}} = 60 \times 1.219 \approx 73.12\text{ BPM}$$

11. **Apa fungsi FFT?**
    *Fast Fourier Transform* (FFT) mengubah sinyal dari **domain waktu** (amplitudo vs waktu) ke **domain frekuensi** (magnitudo vs frekuensi) secara cepat, sehingga kita bisa melihat frekuensi apa saja yang terkandung di dalam sinyal PPG beserta kekuatannya.

12. **Apa arti dominant frequency?**
    Frekuensi dengan **magnitudo/energi terbesar** di dalam rentang fisiologis jantung ($0.5\text{–}4\text{ Hz}$) pada spektrum FFT. Karena PPG bersifat kuasi-periodik, frekuensi dominan ini merepresentasikan laju detak jantung rata-rata ($f_{\text{peak}} \approx 1.219\text{ Hz}$).

13. **Bagaimana hubungan Hz dengan BPM?**
    $1\text{ Hz}$ berarti **1 siklus (detak) per detik**. Karena 1 menit = 60 detik, maka:
    $$\text{BPM} = 60 \times f\text{ (Hz)} \quad \Longleftrightarrow \quad f\text{ (Hz)} = \frac{\text{BPM}}{60}$$
    Contoh: $1.2\text{ Hz} = 72\text{ BPM}$, rentang $0.5\text{–}4.0\text{ Hz} = 30\text{–}240\text{ BPM}$.

14. **Apa pengaruh noise?**
    Noise menambah fluktuasi acak pada amplitudo sinyal. Tanpa filter, noise menciptakan banyak puncak palsu (*over-count*) sehingga estimasi BPM melonjak jauh terlalu tinggi (pada $\sigma = 0.02 \rightarrow 79.7\text{ BPM}$, $\sigma = 0.1 \rightarrow 122.8\text{ BPM}$, $\sigma = 0.3 \rightarrow 158.7\text{ BPM}$). Dengan filter bandpass, noise putih Gaussian di luar $0.5\text{–}4\text{ Hz}$ teredam baik sehingga BPM tetap stabil sampai $\sigma \approx 0.3\text{–}0.5$, namun makin tinggi noise, variasi IBI (SDNN) dan ketakpastian tetap meningkat hingga puncak asli tenggelam pada $\sigma \ge 1.0$.

15. **Apa pengaruh motion artifact?**
    *Motion artifact* (gangguan akibat gerakan jari/tangan, terlihat pada rekaman asli di detik **25–30**) merusak bentuk pulsa dan sering memiliki frekuensi **di dalam band HR ($0.5\text{–}4\text{ Hz}$)** sehingga **tidak bisa dibuang seluruhnya oleh bandpass filter**. Dampaknya, muncul puncak palsu jika `prominence` terlalu rendah (pada 10%: terdeteksi 75 puncak, BPM naik ke `74.3`, dan SDNN melonjak tidak wajar ke `102 ms`). Pengaturan `prominence` 30% berhasil menyaring puncak palsu tersebut pada dataset ini.

16. **Mengapa BPM dari peak detection dan FFT dapat berbeda?**
    Pada data ini, FFT (tanpa window) menghasilkan `73.12 BPM`, FFT (Hann) `70.12 BPM`, dan Peak Detection `72.24 BPM`. Penyebab utamanya:
    1. **Heart rate tidak konstan** sepanjang 60 detik (*moving window* 10 s menunjukkan HR berubah antara $68.3\text{–}75.1\text{ BPM}$). Peak detection menghitung rata-rata aritmetika IBI seluruh detak, sedangkan FFT mencari satu frekuensi puncak global yang energinya paling terkonsentrasi.
    2. **Efek windowing pada FFT:** Window Hann memberi bobot lebih besar di tengah rekaman (saat HR sedang lebih rendah ~69–71 BPM), sehingga nilainya bergeser ~3 BPM lebih rendah.
    3. **Resolusi frekuensi FFT terbatas** ($\Delta f = F_s / N = 1/60\text{ Hz} \approx 1\text{ BPM}$ sebelum interpolasi) dan sensitivitas puncak terhadap artifact lokal.
