# README Presentasi: Deteksi Heart Rate dari Sinyal PPG

Kelompok 2 · mata kuliah Sinyal & Sistem. Deck: 18 slide, 8 pembicara, ±29 menit + 5 menit demo.

Dokumen ini berisi dua hal:

1. **Cara presentasi** — urutan slide, siapa bicara, dan rumus yang harus hafal.
2. **Skenario "dosen minta ubah parameter"** — apa yang diubah, apa yang terjadi, dan *kenapa*. Tujuannya supaya tim paham, bukan menghafal.

> Semua angka di dokumen ini dihitung dari `raw_ppg_signal_60s_100Hz.csv` dengan versi Python (`scenarios_ppg.py` → `scenarios.json`), dan sudah diuji ulang: menjalankan ulang skrip menghasilkan angka yang identik.
>
> Istilah teknis (Fs, bandpass, prominence, SDNN, ground truth, dll.) dijelaskan dengan analogi di `Panduan_MATLAB_dan_Penjelasan.md` Bagian 1. Baca itu dulu kalau ada kata yang belum jelas.

---

## 1. Isi paket

| File | Fungsi |
|---|---|
| `Presentasi_PPG_Heart_Rate.pptx` | 18 slide + speaker notes di setiap slide |
| `Presentasi_PPG_Heart_Rate.pdf` | Versi cetak, 18 halaman |
| `Panduan_MATLAB_dan_Penjelasan.md` | Cara menjalankan, kamus istilah + analogi, penjelasan tiap tahap, 10 jawaban analisis |
| `README_Presentasi.md` | Dokumen ini (peta slide + skenario parameter) |
| `matlab/ppg_main.m` | Program MATLAB terintegrasi, Tahap 2–15, 14 grafik |
| `matlab/Upload_MATLAB_Online.zip` | Isi: `ppg_main.m` + CSV, untuk diunggah sekaligus |
| `raw_ppg_signal_60s_100Hz.csv` | Data: 6.000 sampel, 100 Hz, 60 detik |
| `figures/` | 15 gambar PNG hasil Python (dipakai di deck) |
| `deck_assets/` | Aset desain (hero pulse, anatomi pulsa) |
| `analysis_ppg.py` | Menghasilkan semua `figures/` + `results.json` |
| `scenarios_ppg.py` | Menghasilkan `scenarios.json` (semua tabel di Bagian 4) |
| `build_ppt_v2.py` | Pembuat deck versi sekarang (18 slide) |
| `build_ppt.py` | Versi lama, disimpan sebagai arsip. Jangan dipakai |
| `results.json`, `scenarios.json` | Angka acuan, dipakai untuk mengecek hasil MATLAB |

Hasil MATLAB dan Python **sudah dibandingkan**: parameter identik (Butterworth bandpass orde 4 + `filtfilt`, `findpeaks`/`find_peaks` dengan prominence 30% dari rentang, `MinPeakDistance` 27 sampel, HR = 60/mean(IBI)). Angka deterministik sama. Karena itu gambar di deck memakai output Python.

---

## 2. Peta 18 slide

| Slide | Isi | Pembicara | Waktu |
|---|---|---|---|
| 1 | Cover + roster Kelompok 2 | Adrian Satria Rahardjo | 0,5 mnt |
| 2 | Latar belakang: pengukuran denyut nadi melalui cahaya yang dipantulkan | Adrian Satria Rahardjo | 2 mnt |
| 3 | Dasar teori: satu siklus jantung menghasilkan satu pulsa | Dwiky Jerryan Koryanto Muhamma | 1,5 mnt |
| 4 | Data penelitian: satu menit rekaman terdiri atas enam ribu sampel | Dwiky Jerryan Koryanto Muhamma | 1,5 mnt |
| 5 | Operasi sinyal: empat operasi dasar tidak mengubah periode | I Gede Dio Devan Satria Prawira | 2 mnt |
| 6 | Domain waktu: periodik, tetapi tidak sepenuhnya teratur | I Gede Dio Devan Satria Prawira | 1,5 mnt |
| 7 | Arsitektur: satu jalur pengolahan, dua pendekatan estimasi | Mochammad Arya Lukmanul Hakim | 1,5 mnt |
| 8 | Penyaringan: puncak palsu turun dari 131 menjadi 72 | Mochammad Arya Lukmanul Hakim | 2 mnt |
| 9 | Fitur sinyal: perubahan sebelum dan sesudah penyaringan | Mochammad Arya Lukmanul Hakim | 1,5 mnt |
| 10 | Domain frekuensi: detak terwakili satu puncak frekuensi | Muhammad Rifa Ardhan | 2 mnt |
| 11 | Estimasi HR dari FFT: laju rata-rata, bukan laju sesaat | Muhammad Rifa Ardhan | 2 mnt |
| 12 | Deteksi puncak: mengenali setiap siklus denyut | Navanza Varel Akbar Mutaqin | 2 mnt |
| 13 | Validasi deteksi: BPM tampak benar meskipun ada detak hilang | Navanza Varel Akbar Mutaqin | 2 mnt |
| 14 | Perbandingan metode: selisih 0,9 BPM | Rafi Ahmad Habibi | 1,5 mnt |
| 15 | Eksperimen noise: batas ketahanan penyaringan | Rafi Ahmad Habibi | 2 mnt |
| 16 | Diskusi: capaian, keterbatasan, rencana pengembangan | Rizqi Abdan | 2 mnt |
| 17 | Kesimpulan: tiga temuan utama + demo | Rizqi Abdan | 1,5 mnt |
| 18 | Terima kasih | Semua | — |

Aturan tim:

- Tiap orang paham **bagian kodenya sendiri** dan punya gambaran kasar bagian orang lain, karena dosen bisa menunjuk siapa saja.
- Saat transisi, sebut satu kalimat penghubung: "setelah sinyal difilter, Arya akan menunjukkan fitur apa yang berubah."
- Jujur soal keterbatasan: dataset tidak punya ground truth, jadi selisih FFT vs peak adalah selisih antar-metode.

Membangun ulang deck: edit `SPEAKERS`/`NIMS` di `build_ppt_v2.py`, lalu `python build_ppt_v2.py`.

---

## 3. Rumus inti (hafal ini, sisanya bisa diturunkan)

| Konsep | Rumus | Nilai di data |
|---|---|---|
| Periode sampling | Ts = 1/Fs | 0,01 s |
| Durasi | T = N/Fs | 6000/100 = 60 s |
| Nyquist | Fs/2 | 50 Hz |
| Resolusi FFT | Δf = Fs/N | 1/60 Hz ≈ 1 BPM |
| HR dari FFT | HR = 60 × f_peak | 60 × 1,219 = 73,1 BPM |
| HR dari puncak | HR = 60 / mean(IBI) | 60 / 0,831 = 72,2 BPM |
| Band HR | 0,5–4 Hz = 30–240 BPM | — |
| MinPeakDistance | floor(Fs·60/BPMmaks) | floor(100·60/220) = 27 sampel |
| SDNN | std(IBI) dalam ms | 32 ms |
| Error | \|HR_est − HR_ref\| / HR_ref × 100% | tidak ada HR_ref |

Hasil acuan: FFT 73,12 BPM (f 1,219 Hz), FFT+Hann 70,12 BPM (f 1,169 Hz), peak 72,24 BPM (72 puncak, IBI 750–890 ms, SDNN 32 ms), moving window 68,3–75,1 BPM.

---

## 4. Skenario parameter

Cara membaca tiap skenario: **(a)** apa yang diubah, **(b)** *tebak dulu* sebelum menjalankan, **(c)** hasil nyata, **(d)** kenapa, **(e)** kalimat jawaban ke dosen.

Semua parameter ada di **bagian 0** `ppg_main.m`. Ubah, lalu Run ulang.

### Skenario 1: Ubah Fs

Ada dua maksud yang berbeda. Kenali bedanya.

**1A. Menurunkan Fs dengan benar (downsample + anti-aliasing)**

(a) `dsFactor = 2` (50 Hz), `4` (25 Hz), `10` (10 Hz), `20` (5 Hz).

(b) Tebak: apakah BPM berubah kalau Fs dikecilkan 20 kali?

(c) Hasil nyata:

| Fs | Nyquist | fHigh dipakai | FFT | Peak | Puncak | MinPeakDistance |
|---|---|---|---|---|---|---|
| 100 Hz | 50 Hz | 4,0 | 73,12 | 72,24 | 72 | 27 sampel |
| 50 Hz | 25 Hz | 4,0 | 73,12 | 72,23 | 72 | 13 |
| 25 Hz | 12,5 Hz | 4,0 | 73,12 | 72,20 | 72 | 6 |
| 10 Hz | 5 Hz | 4,0 | 73,12 | 72,20 | 72 | 2 |
| 5 Hz | 2,5 Hz | **2,48** (otomatis) | 73,12 | 72,20 | 72 | 1 |

(d) Kenapa:

- HR hanya butuh frekuensi sampai ≈ 4 Hz. Syarat Nyquist: **Fs > 2 × frekuensi tertinggi yang dipakai**. Sampai 10 Hz syaratnya masih terpenuhi (10 > 8), jadi BPM tidak berubah.
- Pada 5 Hz, Nyquist 2,5 Hz lebih kecil dari 4 Hz, jadi filter 0,5–4 Hz mustahil. Program menurunkan `fHigh` ke 0,495·Fs = 2,48 Hz. Rata-ratanya masih benar, tapi bentuk pulsa sudah rusak.
- Harga yang dibayar: **presisi posisi puncak = 1/Fs**. Di 100 Hz kesalahannya ±10 ms; di 5 Hz ±200 ms. BPM *rata-rata* masih benar, tapi IBI per-detak dan SDNN/HRV jadi tidak bisa dipercaya.
- Downsample harus lewat `resample` (ada filter anti-aliasing), bukan `x(1:n:end)`. Kalau tidak, frekuensi di atas Nyquist akan melipat (aliasing) ke band jantung.

(e) Jawaban: "BPM tetap karena detak ≈ 1,2 Hz jauh di bawah Nyquist. Yang rusak lebih dulu adalah presisi puncak, sebesar 1/Fs, jadi HRV yang gagal duluan."

**1B. Salah menulis Fs (data tetap 100 Hz, Fs ditulis lain)**

(a) `FsOverride = 50` atau `200`.

(b) Tebak: BPM naik atau turun, berapa kali?

(c) Hasil nyata:

| Fs ditulis | FFT | Peak | Catatan |
|---|---|---|---|
| 50 Hz | **36,56** (tepat ½) | 40,0 | IBI jadi ≈ 1,66 s, di luar batas valid 1,5 s |
| 100 Hz (benar) | 73,12 | 72,24 | — |
| 200 Hz | **146,24** (tepat 2×) | 144,5 | — |

(d) Kenapa: sumbu frekuensi = indeks × Fs/N, dan IBI = selisih sampel / Fs. Jadi seluruh waktu "mengerut" atau "memuai" sebanding Fs yang ditulis: **BPM ∝ Fs**. Pada 50 Hz, IBI hasilnya ≈ 1,66 s sehingga dibuang oleh batas valid; yang lolos hanya IBI yang kebetulan tepat 1,5 s, maka hasil peak jatuh ke 40,0. FFT (36,56) yang lebih bisa dipercaya sebagai bukti skala.

(e) Jawaban: "Fs itu konversi sampel ke detik. Salah Fs menggandakan atau membelah BPM secara proporsional, jadi Fs harus diambil dari kolom waktu, `1/mean(diff(t))`, bukan ditebak."

---

### Skenario 2: Ubah cutoff filter

(a) `fLow`, `fHigh` di bagian 0.

(b) Tebak: apa yang terjadi kalau `fLow = 1,5`? Kalau `fHigh = 1,0`? (HR kita ≈ 1,2 Hz.)

(c) Hasil nyata:

| Band (Hz) | FFT | Peak | Puncak | Rentang amplitudo | Status |
|---|---|---|---|---|---|
| 0,5–4 (acuan) | 73,12 | 72,24 | 72 | 1,65 | ✅ |
| 0,7–3 (saran panduan) | 73,12 | 72,22 | 72 | 1,46 | ✅ identik |
| 0,8–1,6 (sempit) | 73,12 | 72,21 | **71** | 1,30 | ⚠️ satu detak hilang |
| 0,1–10 (lebar) | 73,12 | 72,25 | 72 | 1,92 | ✅ pada data ini |
| 0,05–20 (sangat lebar) | 73,11 | 72,30 | 72 | 2,40 | ✅ pada data ini |
| **1,5–4** | **148,69** | **123,17** | **123** | 0,90 | ❌ |
| **2,0–4** | **148,69** | **142,56** | **140** | 0,88 | ❌ |
| **0,5–1,0** | **54,89** | **62,5** | **3** | 0,32 | ❌ |

(d) Kenapa:

- **fLow di atas frekuensi jantung** (1,5 atau 2,0 Hz): komponen dasar ≈ 1,2 Hz terbuang. Yang tersisa terkuat adalah harmonik ke-2 (≈ 2,4 Hz), maka FFT ≈ dua kali lipat. Peak detection ikut salah (123–140 puncak, bukan 72).
- **fHigh di bawah frekuensi jantung** (1,0 Hz): komponen 1,2 Hz juga terbuang. Tersisa ekor filter, hasil FFT 54,9 dan hanya 3 puncak.
- **Band terlalu sempit** (0,8–1,6): masih benar, tapi harmonik terpotong, pulsa mendekati sinus, amplitudo mengecil, satu puncak hilang.
- **Band sangat lebar**: di data ini masih benar karena noise-nya kecil, tapi rentang amplitudo membesar (1,65 → 2,40) karena drift dan noise ikut lolos. Risiko baru muncul di data yang lebih kotor. Ini terbukti untuk data ini, bukan untuk semua data.
- Band 0,7–3 Hz yang disarankan panduan memberi hasil **identik** (73,12 / 72,22 / 72 puncak). Kami tetap memakai 0,5–4 Hz karena marginnya lebih lebar ke dua arah.

(e) Jawaban: "Cutoff harus mengapit frekuensi jantung. Kalau fLow melewati 1,2 Hz, komponen dasar terbuang dan FFT mengunci ke harmonik ke-2, jadi BPM jadi dua kali lipat."

---

### Skenario 3: Ubah σ noise

(a) `noiseLevels = [0.02 0.1 0.3]` → coba `[0.5 1 2]`. Untuk satu level saja, ubah `sigmaMid`.

(b) Tebak: pada σ berapa filter mulai gagal? Apa yang terjadi tanpa filter?

(c) Hasil nyata (**rata-rata 30 percobaan acak**):

| σ | FFT + filter | Peak + filter | Puncak | Peak TANPA filter | Puncak |
|---|---|---|---|---|---|
| 0,02 | 73,12 ± 0,00 | 72,24 ± 0,01 | 72,0 | 78,7 | 80 |
| 0,1 | 73,12 ± 0,00 | 72,25 ± 0,02 | 72,1 | 115,9 | 121 |
| 0,3 | 73,04 ± 0,44 | 72,26 ± 0,03 | 72,2 | 157,6 | 162 |
| 0,5 | 72,96 ± 0,61 | 72,34 ± 0,27 | 72,1 | 158,4 | 162 |
| 1,0 | 72,46 ± 1,09 | 73,23 ± 1,27 | **70,7** | 158,6 | 162 |
| 2,0 | 72,50 ± 1,28 | **76,48 ± 5,87** | **66,1** | 158,7 | 162 |

**Jangan tertukar:** tabel di atas adalah rata-rata 30 run. Slide 8 memakai **satu** run (seed 42, σ = 0,1) yang kebetulan memberi **131 puncak / 122,8 BPM** tanpa filter. `ppg_main.m` juga menjalankan **satu** run per σ (`rng(42)`), sehingga angka MATLAB tidak akan sama persis dengan tabel ini — itu wajar, bukan kesalahan.

(d) Kenapa:

- **Tanpa filter**, noise menciptakan puncak palsu. Hasil melonjak ke ≈ 158 BPM lalu **jenuh**, karena MinPeakDistance 27 sampel membatasi maksimum ≈ 220 BPM.
- **Dengan filter**, sampai σ = 0,3 hasil nyaris tidak berubah: noise putih Gaussian tersebar di semua frekuensi, sedangkan filter hanya meloloskan 0,5–4 Hz.
- Filter mulai kewalahan di σ ≈ 1 (sebesar amplitudo sinyal): variasi antar-run naik dan puncak asli mulai terlewat (70,7 dari 72). Di σ = 2 puncak hilang makin banyak (66,1) dan hasil tidak stabil (std 5,9).
- Noise yang ditambahkan hanya putih Gaussian. **Motion artifact asli** (25–30 s) jauh lebih sulit karena frekuensinya berada di dalam band HR.

(e) Jawaban: "Filter menurunkan daya noise karena hanya sebagian kecil bandwidth yang lolos. Makin besar σ, SNR makin buruk sampai puncak asli tenggelam."

> Angka "≈ 7% bandwidth" ((4 − 0,5)/50) hanya intuisi kasar, bukan angka eksak. Jangan dipakai sebagai klaim kuantitatif.

---

### Skenario 4: Ubah MinPeakDistance

(a) `minDistSamples = 60` (misal). Kosongkan (`[]`) untuk otomatis 27. Konversi: sampel = detik × Fs.

(b) Tebak: apa yang terjadi kalau jarak minimum 0,8 s (≈ satu IBI) atau 1,0 s?

(c) Hasil nyata (filter normal, tiga nilai prominence):

| Distance (sampel / detik) | Prom 30%: puncak, BPM | Prom 10% | Prom 2% |
|---|---|---|---|
| 1 / 0,01 s | 72, 72,24 | 75, 74,31 | 78, 76,66 |
| 10 / 0,1 s | 72, 72,24 | 75, 74,31 | 78, 76,66 |
| **27 / 0,27 s (default)** | 72, 72,24 | 75, 74,31 | 78, 76,66 |
| 60 / 0,6 s | 72, 72,24 | **73, 72,30** | **73, 72,30** |
| 80 / 0,8 s | **68**, 71,97 | 68, 71,97 | 68, 71,97 |
| 100 / 1,0 s | **31**, NaN | 32, 47,6 | 32, 47,6 |

(d) Kenapa:

- Pada prominence 30%, distance 1–60 memberi hasil sama persis: **prominence sudah menyaring puncak palsu**, distance belum dibutuhkan.
- Pada prominence kecil (10%, 2%), distance 27 tidak cukup, tapi distance 60 (0,6 s) cukup, karena puncak palsu di artifact berjarak < 0,6 s dari puncak asli. Jadi **distance dan prominence saling menutupi**.
- Distance 80 sampel (0,8 s ≈ IBI) membuang puncak asli yang IBI-nya < 0,8 s: 72 → 68. BPM masih tampak "benar" (71,97) padahal 4 detak hilang. **BPM yang tampak benar belum berarti deteksinya benar.**
- Distance 100 sampel (1 s): hampir setiap detak kedua terbuang (31 puncak), jarak antar-puncak jadi ≈ 1,7 s sehingga semua IBI dibuang → NaN, atau ≈ 47,6 BPM (setengah dari yang benar).
- Aturan: distance harus **lebih kecil dari IBI terpendek yang wajar**, dan lebih besar dari jarak puncak ganda dalam satu denyut.

(e) Jawaban: "Distance mencegah dua puncak dihitung untuk satu detak. Terlalu kecil, puncak ganda. Terlalu besar, puncak asli terbuang dan BPM terbelah kira-kira dua."

---

### Skenario 5: Ubah prominence

(a) `promFrac` di bagian 0 (0,3 = 30% dari rentang amplitudo).

(b) Tebak: berapa batas bawah dan batas atas yang masih memberi hasil benar?

(c) Hasil nyata (distance 27 sampel):

| promFrac | Puncak | BPM | SDNN (ms) | Status |
|---|---|---|---|---|
| 0,01 | 80 | 78,68 | 163 | ❌ puncak palsu |
| 0,05 | 76 | 75,31 | 123 | ❌ |
| 0,1 | 75 | 74,31 | 102 | ⚠️ puncak palsu dari artifact |
| **0,2** | **72** | **72,24** | **32** | ✅ |
| **0,3 (dipakai)** | **72** | **72,24** | **32** | ✅ |
| **0,5** | 71 | 72,25 | 32 | ✅ batas atas aman, satu puncak hilang |
| 0,7 | 55 | 72,07 | 35 | ❌ 17 detak hilang |
| 0,9 | 1 | NaN | NaN | ❌ |

(d) Kenapa:

- **Prominence kecil**: gelombang kecil di artifact (dan dicrotic notch) ikut dihitung. BPM naik, **SDNN meledak** (32 → 102–163 ms), dan itu penanda utama ada puncak palsu.
- **Wilayah aman 20–30%**: keduanya memberi 72 puncak dengan SDNN 32 ms. Puncak palsu punya prominence di bawah 0,33 (20% × 1,65), sedangkan puncak asli bertahan sampai 0,5 (0,82) — di titik itu satu puncak mulai hilang. Di 0,7 (1,16) sudah 17 detak yang hilang.
- 0,3 dipilih karena berada di tengah wilayah aman, jadi tahan terhadap variasi data.
- **Prominence relatif terhadap rentang amplitudo**, jadi sinyal harus difilter dulu — kalau tidak, rentangnya ditentukan noise dan ambangnya jadi kacau.

(e) Jawaban: "Prominence adalah ambang 'seberapa menonjol agar dianggap detak'. Terlalu rendah, noise dan artifact lolos. Terlalu tinggi, detak asli hilang. Kami pilih 30% karena 20–30% memberi hasil identik dan 30% ada di tengah."

---

### Skenario 6: Window FFT

(a) Argumen `useHann` di `hr_from_fft` = `false` atau `true`.

(b) Tebak: kenapa window bisa mengubah BPM padahal sinyalnya sama?

(c) Hasil nyata:

| Window | f_peak | BPM |
|---|---|---|
| Tanpa window (rectangular) | 1,219 Hz | 73,12 |
| Hann | 1,169 Hz | 70,12 |
| Hamming | ≈ 1,170 Hz | 70,20 |

(d) Kenapa: window menurunkan kebocoran spektral, tapi memberi bobot besar di tengah rekaman dan kecil di ujung. HR di rekaman ini **tidak konstan** (moving window 10 s: 68,3–75,1 BPM), dan bagian tengah rekaman memang lebih lambat. Dugaan ini konsisten dengan data, tapi belum diuji terpisah. Intinya: **FFT adalah rata-rata terbobot, bukan HR sesaat.** Itu juga alasan peak detection (72,2) lebih dekat ke FFT tanpa window (73,1).

(e) Jawaban: "Window mengubah bobot waktu. Karena HR berubah selama rekaman, bobot yang berbeda menghasilkan rata-rata yang berbeda."

---

## 5. Latihan kelompok (±1 jam)

1. **Tebak dulu:** satu orang membacakan kolom (b), tim menulis prediksi di kertas, baru Run. Skor tiap orang.
2. **Rotasi:** tiap anggota mengubah satu parameter di MATLAB Online, yang lain menjelaskan hasilnya.
3. **Pertanyaan penjepit** (jawab dalam 20 detik):
   - Kenapa BPM tetap padahal Fs diturunkan ke 10 Hz? → Syarat Nyquist masih terpenuhi.
   - Kenapa BPM jadi 148? → fLow melewati 1,2 Hz, FFT mengunci ke harmonik ke-2.
   - BPM kelihatan benar tapi puncaknya cuma 68, apa artinya? → Detak hilang; cek jumlah puncak dan SDNN.
   - Kenapa SDNN meledak? → Ada puncak palsu, jadi ada IBI yang sangat pendek.
   - Kenapa FFT 73,1 padahal peak 72,2? → Resolusi ≈ 1 BPM dan HR tidak konstan.
4. **Dokumentasikan:** isi Bagian 6 dengan hasil MATLAB kalian sendiri.

---

## 6. Tabel isian hasil MATLAB (isi setelah Run)

| Skenario | Setting | FFT (BPM) | Peak (BPM) | Jumlah puncak | Catatan |
|---|---|---|---|---|---|
| Acuan | default | | | | |
| Fs turun | `dsFactor = 4` | | | | |
| Fs salah | `FsOverride = 200` | | | | |
| Cutoff | `fLow = 1.5` | | | | |
| Noise | `sigmaMid = 1.0` | | | | |
| Distance | `minDistSamples = 80` | | | | |
| Prominence | `promFrac = 0.05` | | | | |
| Window | `useHann = true` | | | | |

---

## 7. Checklist sebelum presentasi

- [ ] Roster di slide 1 sudah benar (8 nama + NIM), deck sudah dibangun ulang
- [ ] `ppg_main.m` + CSV (atau zip-nya) sudah diunggah ke folder yang sama di MATLAB Online
- [ ] Sudah Run penuh minimal sekali, 14 grafik muncul, tidak ada error
- [ ] Sudah cek `which butter` dan tim tahu apakah toolbox ada
- [ ] Angka di slide 8, 9, 13, 14, 15 sudah dicocokkan dengan hasil MATLAB
- [ ] Tiap anggota sudah menjelaskan bagiannya tanpa membaca slide
- [ ] Setiap skenario di Bagian 4 sudah dicoba minimal oleh dua orang
- [ ] Sesi MATLAB Online masih punya sisa jam (cadangan: screenshot semua grafik)
- [ ] Bagian "keterbatasan" (slide 16) disepakati: motion artifact, HR tidak konstan, parameter manual, tanpa ground truth

---

## 8. Reset cepat setelah demo

```matlab
fLow = 0.5;  fHigh = 4;  promFrac = 0.3;
noiseLevels = [0.02 0.1 0.3];
dsFactor = 1;  FsOverride = [];  minDistSamples = [];
```
