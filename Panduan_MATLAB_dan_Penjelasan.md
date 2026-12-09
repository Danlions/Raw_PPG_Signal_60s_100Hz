# Panduan MATLAB + Penjelasan Lengkap

Tim Kelompok 2 · mata kuliah Sinyal & Sistem.
Proyek: menebak **detak jantung per menit (BPM)** dari rekaman PPG selama 60 detik.

Dokumen ini ditulis untuk orang yang **belum pernah** memakai MATLAB dan belum pernah mengolah sinyal. Isinya tiga hal:

1. **Kamus istilah** (Bagian 1) — setiap kata teknis yang muncul di slide, artinya, dan analoginya.
2. **Cara menjalankan** program di MATLAB Online (Bagian 2) dan apa yang harus muncul.
3. **Penjelasan tiap tahap** (Bagian 4) — kode ini sebenarnya sedang berbuat apa, dan kenapa.

Kalau waktunya cuma 15 menit: baca Bagian 0, Bagian 1, lalu Bagian 5.

---

## Bagian 0. Cerita singkat proyek (baca ini dulu)

Taruh ujung jari di atas lampu kilat HP, lalu nyalakan kamera. Kamu akan melihat jari berubah terang-gelap secara berulang.

Kenapa? Karena setiap kali jantung memompa, darah menyembur ke pembuluh di jari. Darah menyerap cahaya. Jadi saat darah lewat, jari sedikit lebih gelap; saat darah pergi, jari kembali terang.

**Analogi:** seperti menembakkan senter ke balik telapak tangan. Kalau di antara senter dan mata ada sesuatu yang bergerak, terang di layar ikut berubah. Di sini "sesuatu yang bergerak" itu adalah darah.

Sensor merekam kecerahan itu **100 kali per detik selama 60 detik** = 6.000 angka. Itulah isi `raw_ppg_signal_60s_100Hz.csv`. Dari 6.000 angka itu kita harus menjawab satu pertanyaan: **berapa detak per menit?**

Jalurnya:

```
6.000 angka mentah
   ↓  buang offset (DC)
   ↓  saring, sisakan 0,5–4 Hz (bandpass)
   ├─ cara 1: FFT          → satu puncak frekuensi → BPM rata-rata
   └─ cara 2: deteksi puncak → jarak antar-puncak  → BPM + variasi detak
   ↓  bandingkan kedua cara
```

Dua cara dipakai supaya bisa saling mengecek. Kalau dua cara yang berbeda memberi angka hampir sama, kita lebih percaya hasilnya.

---

## Bagian 1. Kamus istilah

Semua istilah di bawah ini dipakai di slide atau di kode. Kolom **Analogi** sengaja memakai perbandingan sehari-hari; kolom **Arti** yang dipakai kalau dosen minta definisi.

### 1.1 Data dan waktu

| Istilah | Arti | Analogi |
|---|---|---|
| **Sinyal** | Deretan angka yang berubah terhadap waktu. | Suara yang direkam: satu angka per saat. |
| **Sampel** | Satu angka hasil pengukuran pada satu waktu. | Satu foto dalam film. |
| **Fs** (frekuensi sampling) | Berapa kali per detik sinyal diukur. Di sini **100 Hz** = 100 sampel tiap detik. | Jumlah foto per detik (fps) di kamera. |
| **Ts** (periode sampling) | Jarak waktu antar sampel = 1/Fs = **0,01 s**. | Jeda antar foto: 1/100 detik. |
| **N** | Jumlah sampel = **6.000**. | Panjang film dalam jumlah foto. |
| **T** | Durasi rekaman = N/Fs = **60 s**. | Lama film. |
| **Amplitudo** | Besar sinyal pada satu saat. Satuannya "a.u." (arbitrary unit) karena sensor hanya memberi angka relatif. | Seberapa terang layar saat itu. |
| **Nyquist** | Batas frekuensi tertinggi yang bisa diwakili = Fs/2 = **50 Hz**. | Kamera 30 fps tidak bisa merekam gerakan yang berubah 100 kali per detik. |
| **Aliasing** | Frekuensi yang terlalu tinggi "menyamar" jadi frekuensi rendah saat sampling kurang cepat. | Baling-baling kipas di video tampak berputar mundur. |

### 1.2 Gangguan pada sinyal

| Istilah | Arti | Analogi |
|---|---|---|
| **DC offset** | Nilai rata-rata sinyal yang tidak nol (di data ini **1,01**). Bukan detak, cuma "garis dasar" yang bergeser. | Timbangan yang sudah menunjukkan 1 kg sebelum ada beban. Tombol "tare/nol" menghapusnya. |
| **Noise** | Gangguan acak yang menumpang di sinyal. | Derau "ssshh" saat merekam suara. |
| **Drift** | Garis dasar yang bergeser pelan (frekuensi sangat rendah, < 0,5 Hz). | Kapal yang pelan-pelan naik-turun karena ombak, bukan karena penumpang melompat. |
| **Motion artifact** | Gangguan karena gerakan tubuh/kabel, bentuk pulsanya rusak. Di data ini muncul sekitar **25–30 s**. | Kamu menyenggol meja saat merekam; getarannya ikut terekam. |
| **SNR** (signal-to-noise ratio) | Seberapa kuat sinyal dibanding gangguannya. SNR rendah = gangguannya hampir sebesar sinyalnya. | Suara penyanyi vs suara orang ngobrol di sebelahmu. |

### 1.3 Filter

| Istilah | Arti | Analogi |
|---|---|---|
| **Filter** | Proses membuang sebagian isi sinyal dan menyisakan yang diinginkan. | Saringan kopi: ampas tertahan, cairan lolos. |
| **Bandpass** | Meloloskan hanya rentang frekuensi tertentu. Di sini **0,5–4 Hz**. | Jendela di dinding: hanya yang setinggi jendela yang kelihatan. |
| **Cutoff** | Batas rentang (0,5 Hz dan 4 Hz). | Pagar. Tapi bukan tebing — ada **lereng**, jadi di dekat batas masih ada yang lolos sedikit. |
| **Orde** | Kecuraman lereng filter. Orde 4 = cukup tajam; orde 2 = landai (banyak yang lolos). | Kemiringan tanjakan: orde 1 landai, orde 8 seperti dinding. |
| **Butterworth** | Jenis filter yang responsnya sedatar mungkin di dalam band (tidak bergelombang). | Jalan datar tanpa tanjakan-turunan kecil. |
| **Fase nol / `filtfilt`** | Filter dijalankan maju lalu mundur, sehingga puncak **tidak bergeser waktu**. | Menyusuri jalan ke depan lalu mundur: tikungan tetap di tempat yang sama, tidak ada yang "telat". |
| **Orde total** | `butter(4, ..., 'bandpass')` = orde 8 total, karena bandpass = low-pass + high-pass. | Dua saringan dipasang berturut-turut. |

### 1.4 Frekuensi (FFT)

| Istilah | Arti | Analogi |
|---|---|---|
| **FFT** | Algoritma yang mengubah sinyal waktu menjadi daftar frekuensi penyusunnya. | Prisma: cahaya putih dipecah jadi warna-warna. Atau: resep jus diubah jadi daftar bahan. |
| **Spektrum** | Grafik hasil FFT: sumbu-x frekuensi (Hz), sumbu-y kekuatannya. | Daftar bahan beserta takarannya. |
| **f_peak** | Frekuensi dengan kekuatan terbesar di dalam band jantung. Di sini **1,219 Hz**. | Nada paling keras dalam satu akor. |
| **Resolusi frekuensi** | Jarak terkecil antar titik di spektrum = Fs/N = 1/60 Hz ≈ **1 BPM**. | Penggaris dengan garis tiap 1 cm: kamu tidak bisa bilang 12,4 cm. |
| **Harmonik** | Kelipatan dari frekuensi dasar. Kalau dasar 1,2 Hz, harmonik ke-2 = 2,4 Hz. | Nada gitar: senar bergetar 1,2 Hz juga berbunyi 2,4 Hz (oktaf). |
| **Spectral leakage** | Energi "bocor" ke frekuensi tetangga karena sinyal dipotong mendadak di ujung rekaman. | Bel yang dipukul lalu rekamannya dipotong: terdengar "klik" di ujung. |
| **Window (Hann)** | Pemberat yang mengecilkan ujung sinyal sebelum FFT, supaya tidak ada "klik" tadi. | Fade-in / fade-out di ujung lagu. |
| **Zero-padding** | Menambah nol di ujung sinyal supaya titik frekuensi lebih rapat. **Bukan** menambah informasi, hanya menghaluskan. | Memperbesar foto: terlihat lebih halus, tapi detail baru tidak muncul. |

### 1.5 Deteksi puncak

| Istilah | Arti | Analogi |
|---|---|---|
| **Peak detection** | Mencari titik tertinggi lokal (puncak) di sinyal. | Menandai setiap bukit di grafik. |
| **Prominence** | Seberapa **menonjol** sebuah puncak dibanding lembah di kiri-kanannya. Di sini ambangnya 30% dari rentang amplitudo. | Menara baru dianggap menara kalau lebih tinggi dari bukit sekitarnya, bukan cuma lebih tinggi dari rumput. |
| **MinPeakDistance** | Jarak minimum antar-puncak, supaya satu detak tidak dihitung dua kali. Di sini **27 sampel = 0,27 s**. | Aturan "tidak boleh ada dua orang berdiri lebih dekat dari 0,27 m". |
| **IBI** (inter-beat interval) | Jarak waktu antara dua detak, dalam detik. Rata-rata di sini **0,831 s**. | Jeda antara dua ketukan pintu. |
| **BPM / HR** | Detak per menit = 60 / IBI. | Kalau tiap ketukan berjarak 0,8 s, dalam 60 s ada 75 ketukan. |
| **SDNN** | Simpangan baku IBI dalam milidetik = ukuran **ketidak-teraturan** detak. Di sini **32 ms**. | Metronom = 0 ms. Manusia sehat = puluhan ms. Meledak = ada ketukan palsu. |
| **HRV** | Heart rate variability: variasi antar-detak. Di proyek ini didekati dengan SDNN. | Seberapa "manusiawi" irama detakmu. |

### 1.6 Statistik dan kejujuran ilmiah

| Istilah | Arti | Analogi |
|---|---|---|
| **Mean** | Rata-rata. Setelah DC dibuang, mean jadi ≈ 0. | Titik seimbang jungkat-jungkit. |
| **Std** | Simpangan baku: seberapa lebar nilai tersebar dari rata-rata. | Seberapa "gemuk" sebaran anak panah di target. |
| **RMS** | Akar dari rata-rata kuadrat. Ukuran "tinggi efektif" sinyal; tidak saling menghapus seperti mean karena dikuadratkan dulu. | Kekuatan dorongan ombak, bukan tinggi rata-ratanya. |
| **Peak-to-peak** | Nilai tertinggi dikurangi terendah. | Tinggi total gelombang dari lembah ke puncak. |
| **Ground truth** | Nilai benar yang dijadikan kunci jawaban (misalnya BPM dari alat medis). **Dataset ini tidak punya.** | Kunci jawaban ujian. Tanpa kunci, kita hanya bisa membandingkan jawaban satu siswa dengan siswa lain. |
| **Error** | Selisih terhadap ground truth. Tanpa ground truth, yang bisa dihitung hanya **selisih antar-metode**. | — |

---

## Bagian 2. Menjalankan di MATLAB Online

1. Buka <https://matlab.mathworks.com> dan login (akun MathWorks gratis).
2. Unggah **dua file** ke folder yang sama:
   - `matlab/ppg_main.m`
   - `matlab/raw_ppg_signal_60s_100Hz.csv`

   Cara cepat: unggah `matlab/Upload_MATLAB_Online.zip`, lalu klik kanan → **Extract**.
3. Cek toolbox. Ketik di Command Window:

   ```matlab
   which butter
   ```

   - Muncul path → Signal Processing Toolbox ada, program memakai `butter`, `filtfilt`, `findpeaks`.
   - Muncul "not found" → program otomatis memakai fungsi cadangan (masker frekuensi di domain FFT + pencari puncak sederhana). **Jangan klaim memakai `butter`** kalau yang jalan cadangan. Status ini dicetak di baris pertama output.
4. Buka `ppg_main.m`, klik **Run**. Jalankan sekali dari atas sampai bawah.
5. Yang muncul:
   - **14 gambar**: `G01`–`G12` (12 grafik wajib panduan) + `Extra_artifact` + `Extra_moving_hr`.
   - Semua PNG tersimpan di folder `figures_matlab/`.
   - Angka tercetak di Command Window: profil sinyal (Tahap 2), hasil FFT, hasil peak detection, tabel perbandingan, tabel noise, dan ringkasan akhir.
6. Kalau jatah jam MATLAB Online hampir habis, jalankan per bagian: letakkan kursor di satu section (`%% ...`), tekan **Ctrl+Enter**.

> Program MATLAB ini belum pernah dijalankan di komputer ini (MATLAB tidak terpasang). Logikanya disamakan baris per baris dengan versi Python yang sudah jalan dan sudah diverifikasi. Kalau ada error, kirim pesan error persisnya.

---

## Bagian 3. Peta tahap panduan → bagian kode → output

| Tahap panduan | Bagian di `ppg_main.m` | Output |
|---|---|---|
| 2. Baca & statistik | `TAHAP 2` | N, Fs, Ts, T, max, min, mean, std + **G01** |
| 3. Operasi sinyal | `TAHAP 3` | **G02** scaling, **G03** shift, **G04** reversal |
| 4. Domain waktu | G01, G11, `Extra_artifact` | potongan 10 s dan 20–40 s |
| 5. Noise | `TAHAP 5` | **G05**, **G06** |
| 6. FFT raw | `TAHAP 6` | **G07** |
| 7. HR dari FFT | `TAHAP 7` | BPM FFT (tanpa window dan dengan Hann) |
| 8. Filtering | `TAHAP 8` | **G08**, **G09** |
| 9. FFT sesudah filter | `TAHAP 9` | **G10** |
| 10–11. Peak detection & HR | `TAHAP 10` | **G11** + BPM, IBI, SDNN |
| 12. Bandingkan | `TAHAP 12` | tabel perbandingan di Command Window |
| 13. Eksperimen noise | `TAHAP 13` | **G12** + tabel 3 level noise |
| 14. Diagram blok | slide 7 | gambar di PPT |
| 15. Program terintegrasi | seluruh file | satu klik Run |
| Tambahan | `Extra_moving_hr` | HR per jendela 10 s (HR tidak konstan) |

---

## Bagian 4. Penjelasan tiap tahap

### Tahap 2 — Membaca sinyal

```matlab
T  = readtable(csvFile);
t  = T.time_s;   x = T.ppg_raw;
N  = numel(x);   Fs = 1/mean(diff(t));
Ts = 1/Fs;       dur = N/Fs;
```

- `readtable` membaca CSV menjadi tabel. `T.time_s` kolom waktu, `T.ppg_raw` kolom sinyal.
- **Fs dihitung dari data**, bukan ditebak: `1/mean(diff(t))` = 1/0,01 = 100 Hz. Ini penting; lihat Skenario 1B di `README_Presentasi.md` — salah menulis Fs membuat BPM jadi 2× atau ½×.
- Hasil: N = 6.000, Fs = 100 Hz, Ts = 0,01 s, T = 60 s, mean ≈ 1,006, std ≈ 0,421, min ≈ 0,070, max ≈ 2,042.

**Analogi:** Fs itu seperti fps kamera. Kalau fps-nya salah ditulis, seluruh gerakan jadi terlihat lebih cepat atau lebih lambat.

### Tahap 3 — Operasi dasar sinyal

| Operasi | Rumus | Yang berubah | Yang tetap |
|---|---|---|---|
| Scaling | y = a·x | tinggi gelombang | periode, HR |
| Shifting | y(t) = x(t − t₀) | posisi di sumbu waktu | bentuk, HR |
| Reversal | y(t) = x(−t) | urutan waktu (dibalik) | periode, HR |
| Penjumlahan noise | x + n | bentuk gelombang | — |

- Shift di sini 1 detik = 100 sampel (`n0 = round(t0*Fs)`).
- Poin ujian: operasi **linear** dan **pergeseran** tidak mengubah frekuensi dominan, jadi tidak mengubah BPM. Hanya noise yang benar-benar mengganggu.

**Analogi:** memperbesar foto (scaling), menggeser foto di meja (shifting), membalik foto di cermin (reversal). Isi fotonya tetap sama.

### Tahap 4 — Analisis domain waktu

Yang terlihat di G01 dan `Extra_artifact`:

- Pulsa berulang dengan periode ≈ 0,83 s.
- Puncak sistolik tajam, lalu turun dan ada tonjolan kecil (**dicrotic notch**).
- Garis dasar bergeser pelan (**drift**).
- Di sekitar **25–30 s** bentuk pulsa rusak: **motion artifact**. Ini temuan khas data ini dan dipakai sebagai bahan diskusi.

**Analogi:** membaca detak langsung dari bentuk gelombang itu seperti membaca denyut nadi di pergelangan tangan — bisa, tapi capek dan mudah salah. Karena itu kita pakai dua cara otomatis (FFT dan deteksi puncak).

### Tahap 5 — Menambah noise

```matlab
xn = x + sigma*randn(size(x));
```

- `randn` menghasilkan angka acak Gaussian dengan rata-rata 0 dan std 1, jadi `0,1*randn` punya σ = 0,1.
- `rng(42)` mengunci angka acak supaya hasil bisa diulang saat demo. **Karena itu angka noise di MATLAB tidak akan sama dengan angka di README** (README memakai rata-rata 30 percobaan).
- G05 = sinyal bernoise, G06 = raw vs bernoise.

### Tahap 6 — FFT sinyal mentah

- Buang mean dulu (hapus DC), supaya puncak di 0 Hz tidak menutupi yang lain.
- `A = 2/n·|fft(x)|`, sumbu frekuensi `(0:n/2)·Fs/n`.
- Resolusi = Fs/N = 1/60 Hz ≈ 0,017 Hz ≈ **1 BPM**.
- Yang terlihat di G07:
  - puncak ≈ **1,2 Hz** → detak jantung;
  - puncak ≈ **2,4 Hz** → harmonik ke-2, muncul karena pulsa bukan sinus murni;
  - komponen sangat rendah (≈ 0,03 Hz) → drift.

**Analogi:** FFT itu seperti memutar lagu lalu bertanya "nada apa saja yang ada di sini, dan mana yang paling keras?". Jawabannya daftar frekuensi, bukan urutan waktunya.

### Tahap 7 — HR dari FFT

- Cari puncak terbesar di dalam band 0,5–4 Hz → `f_peak`. **HR = 60 × f_peak.**
- `hr_from_fft` memakai zero-padding ×4 + interpolasi parabola: hanya penghalus, bukan informasi baru.
- Hasil: tanpa window **73,1 BPM** (f ≈ 1,219 Hz); dengan Hann **70,1 BPM** (f ≈ 1,169 Hz).

**Kenapa beda 3 BPM?** Window memberi bobot besar di tengah rekaman dan kecil di ujung. HR di rekaman ini **tidak konstan** (jendela 10 s bergeser: 68,3–75,1 BPM), dan bagian tengah rekaman memang lebih lambat. Jadi FFT adalah **rata-rata terbobot**, bukan HR saat ini. Selisih ini konsisten dengan data, tetapi belum diuji sebagai pembuktian terpisah — sebutkan apa adanya.

**Analogi:** menanyakan "berapa kecepatan rata-rata mobilmu?" sambil merekam 1 menit perjalanan. Jawabannya satu angka, padahal mobil sempat berhenti dan sempat ngebut.

### Tahap 8 — Filtering

```matlab
[b,a] = butter(4, [0.5 4]/(Fs/2), 'bandpass');
xf = filtfilt(b, a, xc);
```

- `[0.5 4]/(Fs/2)` menormalkan cutoff terhadap Nyquist (50 Hz). Tanpa pembagian ini `butter` menolak.
- Orde 4 pada bandpass = orde 8 total.
- `filtfilt` memfilter **maju lalu mundur** → fase nol → puncak tidak bergeser. Ini wajib, karena IBI dihitung dari posisi puncak. `filter` biasa menggeser puncak beberapa sampel.
- **0,5–4 Hz = 30–240 BPM.** Di bawah 0,5 Hz itu drift; di atas 4 Hz itu noise. Detak manusia di luar rentang itu praktis tidak ada.

**Analogi:** bandpass itu jendela. Kalau jendelanya terlalu kecil (0,8–1,6 Hz), pulsanya masih kelihatan tapi bentuknya jadi seperti sinus karena harmoniknya terpotong. Kalau jendelanya terlalu besar (0,05–20 Hz), drift dan noise ikut masuk.

### Tahap 9 — FFT sebelum vs sesudah filter

- Komponen 0,03 Hz (drift) dan semua di atas 4 Hz hilang.
- Puncak 1,2 Hz dan harmoniknya tetap.
- **BPM FFT hampir tidak berubah**, karena FFT memang hanya mencari puncak di 0,5–4 Hz. Manfaat filter baru terlihat di Tahap 10: jumlah puncak palsu turun dari 131 ke 72.

**Poin penting:** filter bukan kosmetik. Buktinya ada di angka, bukan di gambar.

### Tahap 10–11 — Peak detection dan HR

```matlab
[~, locs] = findpeaks(xf, 'MinPeakDistance', 27, ...
                      'MinPeakProminence', 0.3*(max(xf)-min(xf)));
ibi  = diff(locs)/Fs;
bpm  = 60/mean(ibi);
sdnn = std(ibi)*1000;
```

- **27** = `floor(100·60/220)`: jarak minimum supaya maksimum 220 BPM. Kalau jarak minimum lebih kecil, satu detak bisa terhitung dua kali.
- **Prominence 30%**: puncak harus menonjol minimal 30% dari rentang amplitudo sinyal.
- IBI di luar 40–220 BPM dibuang (kemungkinan besar itu bukan detak).
- Hasil: **72 puncak**, mean IBI **0,831 s**, **72,2 BPM**, SDNN **32 ms**.
- Pembanding penting: prominence 10% → **75 puncak**, 74,3 BPM, **SDNN 102 ms**. BPM-nya kelihatan "masih benar", tapi SDNN meledak 3×. Itu tanda ada puncak palsu dari artifact.

**Analogi prominence:** kamu berdiri di lapangan dan harus menunjuk "bukit". Kalau ambangnya rendah, gundukan tanah pun kamu sebut bukit. Kalau terlalu tinggi, bukit asli yang agak rendah malah terlewat.

**Analogi SDNN:** metronom yang sempurna punya SDNN 0. Kalau tiba-tiba SDNN-mu 100 ms padahal biasanya 32 ms, ada ketukan yang bukan dari metronom — yaitu puncak palsu.

### Tahap 12 — Perbandingan dua metode

| Metode | Hasil | Selisih vs peak |
|---|---|---|
| FFT tanpa window | 73,1 BPM | 0,88 BPM (≈ 1,2%) |
| FFT + Hann | 70,1 BPM | 2,1 BPM |
| Peak detection | 72,2 BPM | — |

- Dua metode mengukur hal yang sama (laju perulangan pulsa), jadi hasilnya dekat.
- **Dataset ini tidak punya ground truth.** Jadi 0,88 BPM itu *selisih antar-metode*, bukan *error terhadap kebenaran*. Jangan menyebutnya error.
- Kalau nanti punya HR referensi: `Error(%) = |HR_est − HR_ref| / HR_ref × 100`.

### Tahap 13 — Eksperimen noise

Tiga level: σ = 0,02 / 0,1 / 0,3 (kira-kira 5%, 24%, 71% dari std sinyal 0,42).

Angka di bawah adalah **rata-rata 30 percobaan acak**, sama dengan tabel di slide 15.

| σ | Dengan filter (peak) | Tanpa filter (peak) |
|---|---|---|
| 0,02 | 72,2 BPM | 78,7 BPM |
| 0,1 | 72,2 BPM | 115,9 BPM |
| 0,3 | 72,3 BPM | 157,6 BPM |

> `ppg_main.m` menjalankan **satu** percobaan per σ (`rng(42)`), bukan 30. Jadi angka tanpa filter di MATLAB bisa berbeda cukup jauh dari tabel ini; yang harus sama adalah **arahnya** (naik lalu jenuh). Pada satu percobaan dengan σ = 0,1, nilainya 131 puncak / 122,8 BPM.

- Tanpa filter, noise menciptakan puncak palsu, lalu hasilnya **jenuh** di ≈ 158 BPM karena MinPeakDistance 27 sampel membatasi maksimum ≈ 220 BPM.
- Dengan filter, hasilnya nyaris tidak berubah sampai σ = 0,3, karena noise putih tersebar di semua frekuensi sedangkan filter hanya meloloskan 0,5–4 Hz.
- **Catatan jujur:** noise yang ditambahkan itu putih Gaussian, mudah dibuang. **Motion artifact asli** di 25–30 s jauh lebih sulit karena frekuensinya berada **di dalam** band jantung — filter tidak bisa memisahkannya.

---

## Bagian 5. Hasil yang diharapkan (untuk mencocokkan MATLAB-mu)

| Besaran | Nilai acuan |
|---|---|
| N / Fs / Ts / T | 6.000 / 100 Hz / 0,01 s / 60 s |
| mean / std / min / max | 1,006 / 0,421 / 0,070 / 2,042 |
| FFT tanpa window | 73,1 BPM (f ≈ 1,219 Hz) |
| FFT + Hann | 70,1 BPM (f ≈ 1,169 Hz) |
| Peak, prominence 30% | 72 puncak, 72,2 BPM, SDNN 32 ms |
| Peak, prominence 10% | 75 puncak, 74,3 BPM, SDNN 102 ms |
| Moving window 10 s | ≈ 68–75 BPM |
| Band 0,7–3 Hz (pembanding) | 73,1 BPM FFT, 72,2 BPM peak, 72 puncak |

**Aturan mencocokkan angka:**

| Angka | Boleh beda? | Kenapa |
|---|---|---|
| N, Fs, T, mean, std, min, max | ❌ harus sama | deterministik, tidak ada unsur acak |
| FFT, peak, jumlah puncak, SDNN | ±0,5 BPM / ±1 puncak | `findpeaks` MATLAB dan `find_peaks` SciPy sedikit berbeda di batas jarak dan prominence |
| Tabel noise | boleh beda cukup jauh | MATLAB memakai **satu** realisasi acak (`rng(42)`), README memakai **rata-rata 30** realisasi |
| Moving window | boleh beda beberapa BPM | MATLAB memakai window Hann, versi Python tidak |

Kalau peak > 80 BPM pada prominence 30%, kemungkinan besar toolbox tidak ada dan fungsi cadangan yang dipakai. Cek baris pertama output.

---

## Bagian 6. Sepuluh pertanyaan analisis (jawab dengan kata sendiri)

1. **Karakteristik PPG di domain waktu?** Pulsa berulang kuasi-periodik (≈ 0,83 s), puncak sistolik tajam + dicrotic notch, ada drift, amplitudo bervariasi antar-detak, dan ada motion artifact di 25–30 s.
2. **Hubungan puncak dengan HR?** Satu puncak sistolik = satu kontraksi jantung. Jarak antar-puncak (IBI) = periode satu detak. HR = 60/IBI.
3. **Kenapa noise menyebabkan salah deteksi?** Noise menambah puncak palsu (over-count) atau menutupi puncak asli (under-count). Buktinya: σ = 0,1 tanpa filter → 131 puncak (122,8 BPM) padahal seharusnya 72.
4. **Fungsi bandpass?** Membuang drift (< 0,5 Hz) dan noise frekuensi tinggi (> 4 Hz), menyisakan band jantung.
5. **Kenapa HR bisa dihitung dari FFT?** PPG kuasi-periodik. FFT menunjukkan frekuensi perulangan dominannya, dan frekuensi itu × 60 = BPM.
6. **Domain waktu vs frekuensi?** Waktu: kapan dan bagaimana tiap detak (puncak individual, IBI, HRV). Frekuensi: laju rata-rata keseluruhan (stabil, tapi tidak menunjukkan perubahan).
7. **Apakah FFT dan peak sama?** Hampir: 73,1 vs 72,2. Beda kecil karena HR tidak konstan dan resolusi FFT ≈ 1 BPM.
8. **Pengaruh noise terhadap BPM?** Makin besar noise, makin besar penyimpangan. Tanpa filter penyimpangannya ke arah terlalu tinggi (puncak palsu). Dengan filter, noise Gaussian tertangani sampai σ ≈ 0,3; di atas itu variasi antar-run naik: std BPM hasil peak 0,02 → 0,03 → 1,27 BPM pada σ 0,1 → 0,3 → 1,0 (rata-rata 30 run).
9. **Apakah filter meningkatkan deteksi?** Ya. 131 puncak (122,8 BPM) menjadi 72 puncak (72,2 BPM).
10. **Kelemahan?** (a) motion artifact di dalam band HR tidak bisa dibuang filter; (b) FFT mengandaikan HR konstan padahal 68–75 BPM; (c) prominence dan MinPeakDistance disetel manual; (d) tidak ada ground truth.

---

## Bagian 7. Siapa bicara apa

18 slide, 8 pembicara, ±29 menit + 5 menit demo.

| Pembicara | Slide | Waktu | Isi |
|---|---|---|---|
| Adrian Satria Rahardjo | 1–2 | 2,5 mnt | Judul, mengapa PPG, tujuan |
| Dwiky Jerryan Koryanto Muhamma | 3–4 | 3 mnt | Satu pulsa, dataset (N, Fs, Ts, T) |
| I Gede Dio Devan Satria Prawira | 5–6 | 3,5 mnt | Operasi sinyal dasar, domain waktu |
| Mochammad Arya Lukmanul Hakim | 7–9 | 5 mnt | Arsitektur sistem, penyaringan, fitur sinyal |
| Muhammad Rifa Ardhan | 10–11 | 4 mnt | Domain frekuensi, estimasi HR dari FFT, efek window |
| Navanza Varel Akbar Mutaqin | 12–13 | 4 mnt | Deteksi puncak, IBI, SDNN, validasi deteksi |
| Rafi Ahmad Habibi | 14–15 | 3,5 mnt | Perbandingan metode, eksperimen noise |
| Rizqi Abdan | 16–17 | 3,5 mnt | Capaian, keterbatasan, kesimpulan, memimpin demo |
| Semua | 18 | — | Penutup |

Setiap orang wajib paham bagian kodenya sendiri **dan** punya gambaran kasar bagian orang lain, karena dosen bisa menunjuk siapa saja.

---

## Bagian 8. Demo 5 menit

Urutan: buka MATLAB Online → Run `ppg_main.m` → tunjukkan **G01** (raw) → **G09** (raw vs filtered) → **G10** (spektrum) → **G11** (puncak) → **G12** (noise) → ringkasan BPM di Command Window.

Tiga kalimat penutup demo: "Data 6.000 sampel. Dua metode memberi 73,1 dan 72,2 BPM. Selisihnya 0,9 BPM, kira-kira satu resolusi FFT."

---

## Bagian 9. Kalau dosen minta ubah parameter

Ubah di **bagian 0** `ppg_main.m`, lalu Run ulang. Tabel hasil lengkap dan alasannya ada di `README_Presentasi.md` Bagian 4.

| Permintaan | Variabel | Yang akan terlihat |
|---|---|---|
| Ubah cutoff | `fLow`, `fHigh` | `fLow` di atas 1,2 Hz → komponen dasar hilang, BPM jadi 2× (≈ 148) |
| Ubah noise | `noiseLevels`, `sigmaMid` | Makin besar σ, puncak palsu muncul (tanpa filter), SDNN naik |
| Ubah jarak puncak | `minDistSamples` | Terlalu besar → detak terlewat, jumlah puncak turun |
| Ubah prominence | `promFrac` | Terlalu kecil → puncak palsu, SDNN meledak. Terlalu besar → detak hilang |
| Ubah Fs | `dsFactor` (benar) / `FsOverride` (salah tulis) | Downsample benar → BPM tetap. Fs salah → BPM ×2 atau ÷2 |
| FFT dengan window | `useHann` di `hr_from_fft` | Beda ≈ 3 BPM |

---

## Bagian 10. Error yang sering muncul

| Pesan | Penyebab dan solusi |
|---|---|
| `Unable to find file 'raw_ppg_signal_60s_100Hz.csv'` | CSV belum di folder yang sama, atau Current Folder salah |
| `Undefined function 'xline'` | MATLAB lebih lama dari R2018b. Ganti `xline(...)` dengan `plot([x x], ylim, 'r--')` |
| `Undefined function 'exportgraphics'` | Sudah ada `try/catch`, grafik tetap tersimpan lewat `saveas` |
| `Local functions in scripts must be at the end` | Jangan pindahkan fungsi lokal ke tengah file |
| Peak jauh dari 72 | Cek status toolbox di baris pertama output; fungsi cadangan lebih kasar |
| `Matrix dimensions must agree` | Biasanya CSV ter-upload dua kali dengan nama berbeda, atau `x` bukan vektor kolom |
