"""Cek konsistensi seluruh proyek sebelum presentasi.

Menguji bahwa angka di dokumen/slide masih cocok dengan data, semua file ada,
dan deck/PDF tidak rusak. Jalankan:  python check_konsistensi.py

Tidak mengubah file apa pun. Keluar dengan kode 1 kalau ada yang gagal.
"""
import json
import os
import re
import sys
import zipfile

from pypdf import PdfReader
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
fails = []
checks = 0


def ok(name, cond, detail=""):
    global checks
    checks += 1
    if cond:
        print(f"  OK    {name}")
    else:
        print(f"  FAIL  {name}  {detail}")
        fails.append(name)


def near(name, got, want, tol=0.02):
    ok(name, abs(got - want) <= tol, f"(dapat {got:.4f}, harusnya {want})")


def main():
    r = json.load(open(os.path.join(HERE, "results.json"), encoding="utf-8"))
    s = json.load(open(os.path.join(HERE, "scenarios.json"), encoding="utf-8"))

    print("\n[1] Data dan hasil utama")
    ok("N = 6000", r["N"] == 6000, r["N"])
    near("Fs = 100 Hz", r["fs"], 100.0, 0.01)
    near("T = 60 s", r["T"], 60.0, 0.01)
    near("FFT tanpa window = 73,12 BPM", r["main"]["bpm_fft"], 73.12)
    near("f_peak = 1,219 Hz", r["main"]["f_peak"], 1.219, 0.001)
    near("FFT + Hann = 70,12 BPM", r["fft_hann"], 70.12)
    near("Peak = 72,24 BPM", r["main"]["bpm_peak"], 72.24)
    ok("Jumlah puncak = 72", r["main"]["n_peaks"] == 72, r["main"]["n_peaks"])
    near("Mean IBI = 0,831 s", r["main"]["mean_ibi_s"], 0.831, 0.001)
    near("SDNN = 32 ms", r["main"]["sdnn_ms"], 32.0, 0.2)
    near("Selisih FFT-Peak = 0,88 BPM", r["main"]["diff_bpm"], 0.88)
    near("Band 0,7-3 Hz: FFT 73,12", r["band_0.7_3.0"]["bpm_fft"], 73.12)
    near("Band 0,7-3 Hz: peak 72,22", r["band_0.7_3.0"]["bpm_peak"], 72.22)
    ok("Band 0,7-3 Hz: 72 puncak", r["band_0.7_3.0"]["n_peaks"] == 72)

    print("\n[2] Bukti filter (slide 8)")
    fe = r["filter_effect_noise0.1"]
    ok("Tanpa filter: 131 puncak", fe["before"]["n_peaks"] == 131, fe["before"]["n_peaks"])
    near("Tanpa filter: 122,8 BPM", fe["before"]["bpm_peak"], 122.8, 0.1)
    ok("Setelah filter: 72 puncak", fe["after"]["n_peaks"] == 72)
    near("Setelah filter: 72,24 BPM", fe["after"]["bpm_peak"], 72.24)

    print("\n[3] Skenario parameter (README Bagian 4)")
    near("Acuan: FFT 73,12", s["baseline"]["fft"], 73.12)
    near("Acuan: peak 72,24", s["baseline"]["peak"], 72.24)
    d = {row["fs"]: row for row in s["fs_downsample"]}
    near("Fs 10 Hz: FFT tetap 73,12", d[10]["fft"], 73.12)
    near("Fs 5 Hz: fHigh turun ke 2,48", d[5]["hi_used"], 2.475, 0.001)
    w = {row["fs_declared"]: row for row in s["fs_wrong"]}
    near("Fs salah 50 -> 36,56", w[50]["fft"], 36.56)
    near("Fs salah 200 -> 146,24", w[200]["fft"], 146.24)
    c = {(row["lo"], row["hi"]): row for row in s["cutoff"]}
    near("Band 1,5-4 -> 148,69", c[(1.5, 4.0)]["fft"], 148.69)
    ok("Band 1,5-4 -> 123 puncak", c[(1.5, 4.0)]["n"] == 123)
    near("Band 0,5-1,0 -> 54,89", c[(0.5, 1.0)]["fft"], 54.89)
    near("Band 0,7-3 -> peak 72,22", c[(0.7, 3.0)]["peak"], 72.22)
    dist = {row["dist"]: row for row in s["distance"]}
    ok("Distance 80 -> 68 puncak", dist[80]["n_p30"] == 68, dist[80]["n_p30"])
    near("Distance 80 -> 71,97 BPM", dist[80]["peak_p30"], 71.97)
    prom = {row["prom"]: row for row in s["prominence"]}
    ok("Prominence 0,1 -> 75 puncak", prom[0.1]["n"] == 75)
    near("Prominence 0,1 -> SDNN 102 ms", prom[0.1]["sdnn"], 102.2, 0.2)
    ok("Prominence 0,2 -> 72 puncak", prom[0.2]["n"] == 72)
    ok("Prominence 0,3 -> 72 puncak", prom[0.3]["n"] == 72)
    ok("Prominence 0,5 -> 71 puncak", prom[0.5]["n"] == 71)
    ok("Prominence 0,7 -> 55 puncak", prom[0.7]["n"] == 55)
    near("Window Hann -> 70,12", s["window"]["hann"], 70.12)
    near("Window Hamming -> 70,20", s["window"]["hamming"], 70.20)
    n1 = {row["sigma"]: row for row in s["noise"]}[0.1]
    near("Noise 0,1 rata-rata 30 run: tanpa filter 115,9", n1["unf_peak_mean"], 115.9, 0.1)
    ok("Noise 0,1 rata-rata 30 run: 121 puncak", abs(n1["unf_n_mean"] - 121.1) < 0.2)

    print("\n[4] Gambar")
    figdir = os.path.join(HERE, "figures")
    pngs = sorted(f for f in os.listdir(figdir) if f.lower().endswith(".png"))
    ok("15 gambar di figures/", len(pngs) == 15, len(pngs))
    ok("Tidak ada file debug (_dbg)", not any("_dbg" in f for f in pngs))
    missing = [f for f in pngs if os.path.getsize(os.path.join(figdir, f)) < 5000]
    ok("Semua gambar > 5 KB", not missing, missing)

    print("\n[5] Deck PPTX")
    prs = Presentation(os.path.join(HERE, "Presentasi_PPG_Heart_Rate.pptx"))
    ok("18 slide", len(prs.slides) == 18, len(prs.slides))
    notes = [s.notes_slide.notes_text_frame.text.strip() if s.has_notes_slide else "" for s in prs.slides]
    ok("Semua slide punya speaker notes", all(notes))
    body = " ".join(sh.text_frame.text for s in prs.slides for sh in s.shapes if sh.has_text_frame)
    ok("Tidak ada label 'Pembicara N'", "Pembicara" not in body)
    cover = " ".join(sh.text_frame.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    nims = ["2404300", "2401401", "2401871", "2411157", "2400920", "2409181", "2409956", "2405122"]
    ok("8 NIM ada di cover", all(n in cover for n in nims),
       [n for n in nims if n not in cover])
    ok("Cover menyebut 'Kelompok 2'", "kelompok 2" in cover.lower())
    ok("Slide 18 hanya penutup", "Terima kasih" in " ".join(
        sh.text_frame.text for sh in prs.slides[17].shapes if sh.has_text_frame))
    titles = []
    for s in prs.slides:
        txts = [sh.text_frame.text.strip() for sh in s.shapes if sh.has_text_frame]
        txts = [t for t in txts if t]
        if len(txts) > 1:
            titles.append(txts[1])
    informal = [r"\btapi\b", r"\bjadi\b", r"\bcuma\b", r"\btoh\b", r"\bpadahal\b", r"\bkelihatan\b"]
    hits = [(t, w) for t in titles for w in informal if re.search(w, t, re.I)]
    ok("Judul slide memakai bahasa formal", not hits, hits)
    ok("Judul slide 13 formal", "meskipun terdapat detak yang hilang" in titles[12], titles[12])

    print("\n[6] PDF dan paket MATLAB")
    pdf = PdfReader(os.path.join(HERE, "Presentasi_PPG_Heart_Rate.pdf"))
    ok("PDF 18 halaman", len(pdf.pages) == 18, len(pdf.pages))
    zip_path = os.path.join(HERE, "matlab", "Upload_MATLAB_Online.zip")
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
    ok("Zip berisi ppg_main.m + CSV",
       "ppg_main.m" in names and "raw_ppg_signal_60s_100Hz.csv" in names, names)
    m = open(os.path.join(HERE, "matlab", "ppg_main.m"), encoding="utf-8").read()
    ok("ppg_main.m memakai 0,5-4 Hz", "fLow         = 0.5" in m and "fHigh        = 4.0" in m)
    ok("ppg_main.m prominence 30%", "promFrac     = 0.3" in m)
    ok("ppg_main.m menyimpan 12 grafik wajib", m.count("save_fig(outDir, 'G") == 12,
       m.count("save_fig(outDir, 'G"))

    print("\n[7] Dokumen")
    readme = open(os.path.join(HERE, "README_Presentasi.md"), encoding="utf-8").read()
    panduan = open(os.path.join(HERE, "Panduan_MATLAB_dan_Penjelasan.md"), encoding="utf-8").read()
    ok("README menyebut 18 slide", "18 slide" in readme)
    ok("README tidak lagi menyebut 16 slide", "16 slide" not in readme)
    ok("README: rentang prominence 20-30%", "20–30%" in readme and "20–50%" not in readme)
    ok("README: generator build_ppt_v2.py", "build_ppt_v2.py" in readme)
    ok("Panduan punya kamus istilah", "Kamus istilah" in panduan)
    ok("Panduan menjelaskan 8 pembicara", "Rizqi Abdan" in panduan and "Navanza Varel Akbar Mutaqin" in panduan)
    ok("Panduan menyebut angka 131 puncak", "131" in panduan)

    print("\n" + "=" * 52)
    if fails:
        print(f"HASIL: {checks - len(fails)}/{checks} lulus, {len(fails)} GAGAL")
        for f in fails:
            print("  -", f)
        return 1
    print(f"HASIL: {checks}/{checks} lulus. Semua konsisten.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
