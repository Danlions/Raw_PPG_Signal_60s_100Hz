"""
Deck utama: Presentasi_PPG_Heart_Rate.pptx  (menimpa file lama)
Gaya: kertas hangat + tinta gelap + satu aksen merah sinyal.
Copy ditulis seperti orang berbicara; detail pindah ke speaker notes.
Gambar memakai figures/ asli proyek (bukan figures_v2).
Jalankan: python build_ppt_v2.py
"""
import os

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
ASSETS = os.path.join(HERE, "deck_assets")

# ---------- sistem visual ----------
PAPER = RGBColor(0xF8, 0xF5, 0xEF)
INK = RGBColor(0x14, 0x19, 0x1D)
INK2 = RGBColor(0x3E, 0x4A, 0x50)
MUTED = RGBColor(0x7C, 0x76, 0x6B)
RULE = RGBColor(0xDA, 0xD2, 0xC4)
CARD = RGBColor(0xED, 0xE6, 0xD9)
HEART = RGBColor(0xCF, 0x43, 0x27)
SAGE = RGBColor(0x2C, 0x6A, 0x59)
GOLD = RGBColor(0xA9, 0x7B, 0x2C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

DISPLAY = "Bahnschrift"
BODY = "Segoe UI"
MONO = "Consolas"

# ---------- nama tim: ganti di sini ----------
SPEAKERS = [
    "Adrian Satria Rahardjo",
    "Dwiky Jerryan Koryanto Muhamma",
    "I Gede Dio Devan Satria Prawira",
    "Mochammad Arya Lukmanul Hakim",
    "Muhammad Rifa Ardhan",
    "Navanza Varel Akbar Mutaqin",
    "Rafi Ahmad Habibi",
    "Rizqi Abdan",
]
NIMS = ["2404300", "2401401", "2401871", "2411157",
        "2400920", "2409181", "2409956", "2405122"]
COURSE = "Sinyal & Sistem"
TITLE = "Estimasi Laju Detak Jantung dari Sinyal PPG"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

M = 0.7          # margin kiri/kanan
CW = 13.333 - 2 * M


# ---------- primitif ----------
def new_slide():
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = PAPER
    return s


def _run(p, text, size=15, color=INK2, bold=False, font=BODY, italic=False, spc=None):
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    if spc:
        r.font._rPr.set("spc", str(spc))
    return r


def pblock(s, x, y, w, h, paras, size=15, color=INK2, font=BODY, line=1.22,
           space=8, anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT, bold=False, italic=False):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, item in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line
        p.space_after = Pt(space)
        if isinstance(item, str):
            _run(p, item, size, color, font=font, bold=bold, italic=italic)
        else:
            psize = item.get("size", size)
            pcolor = item.get("color", color)
            p.space_before = Pt(item.get("before", 0))
            p.space_after = Pt(item.get("after", space))
            p.line_spacing = item.get("line", line)
            p.alignment = item.get("align", align)
            for text, opt in item["runs"]:
                _run(p, text,
                     opt.get("size", psize),
                     opt.get("color", pcolor),
                     bold=opt.get("bold", False),
                     font=opt.get("font", font),
                     italic=opt.get("italic", False),
                     spc=opt.get("spc"))
    return tb


def kicker(s, text, y=0.42, color=MUTED, size=9.5):
    pblock(s, M, y, 10.5, 0.26, [text.upper()], size=size, color=color,
           font=DISPLAY, line=1.0)
    # letter spacing pada run pertama
    tb = s.shapes[-1]
    for p in tb.text_frame.paragraphs:
        for r in p.runs:
            r.font._rPr.set("spc", "120")


def head(s, kick, title, title_size=31, lead=None, lead_w=10.6):
    kicker(s, kick)
    pblock(s, M, 0.73, CW, 1.15, [title], size=title_size, color=INK,
           font=DISPLAY, line=0.98)
    if lead:
        pblock(s, M, 1.62, lead_w, 0.5, [lead], size=13.5, color=MUTED, line=1.2)


def footer(s, n):
    rule(s, M, 6.93, CW, RULE, 0.008)
    pblock(s, M, 7.02, 9.0, 0.28,
           [f"PPG · Estimasi Laju Detak Jantung · {COURSE}"], size=8.5, color=MUTED, font=DISPLAY)
    pblock(s, 12.13, 7.02, 0.5, 0.28, [str(n)], size=8.5, color=MUTED,
           font=DISPLAY, align=PP_ALIGN.RIGHT)


def rule(s, x, y, w, color=RULE, h=0.01):
    b = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    b.fill.solid()
    b.fill.fore_color.rgb = color
    b.line.fill.background()
    b.shadow.inherit = False
    return b


def rect(s, x, y, w, h, fill=CARD, line=None, radius=None):
    shape = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    b = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    b.fill.solid()
    b.fill.fore_color.rgb = fill
    if line is None:
        b.line.fill.background()
    else:
        b.line.color.rgb = line
        b.line.width = Pt(0.75)
    b.shadow.inherit = False
    if radius:
        b.adjustments[0] = radius
    return b


def arrow(s, x1, y1, x2, y2, color=INK2, w=1.1):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                               Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(w)
    ln = c.line._get_or_add_ln()
    tail = OxmlElement("a:tailEnd")
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("len", "med")
    ln.append(tail)
    return c


def line(s, x1, y1, x2, y2, color=INK2, w=1.0):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                               Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(w)
    return c


def pic(s, name, x, y, w):
    return s.shapes.add_picture(os.path.join(FIG, name), Inches(x), Inches(y), width=Inches(w))


def apic(s, name, x, y, w):
    """Gambar aset desain (bukan figure data)."""
    return s.shapes.add_picture(os.path.join(ASSETS, name), Inches(x), Inches(y), width=Inches(w))


def plate(s, name, x, y, w, pad=0.07):
    """Figure data ditempel seperti pelat cetak: bingkai putih tipis di atas kertas."""
    path = os.path.join(FIG, name)
    iw, ih = Image.open(path).size
    h = w * ih / iw
    frame = rect(s, x - pad, y - pad, w + 2 * pad, h + 2 * pad, fill=WHITE, line=RULE)
    frame.line.width = Pt(0.5)
    pic(s, name, x, y, w)
    return h


def stat(s, x, y, w, value, unit="", label="", size=46, color=INK, label_w=None):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(0.8))
    tf = tb.text_frame
    tf.word_wrap = False
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = value
    r.font.name = DISPLAY
    r.font.size = Pt(size)
    r.font.color.rgb = color
    if unit:
        r2 = p.add_run()
        r2.text = " " + unit
        r2.font.name = BODY
        r2.font.size = Pt(size * 0.36)
        r2.font.color.rgb = MUTED
    if label:
        pblock(s, x, y + size / 62.0, label_w or w, 0.5, [label],
               size=9, color=MUTED, font=DISPLAY, line=1.05)


def table(s, x, y, w, ratios, rows, size=12, row_h=0.36, aligns=None,
          header=True, top_rule=True):
    nc, nr = len(rows[0]), len(rows)
    gt = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr))
    tbl = gt.table
    tblPr = tbl._tbl.tblPr
    for attr in ("firstRow", "bandRow", "firstCol", "lastRow"):
        tblPr.set(attr, "0")
    for el in tblPr.findall(qn("a:tableStyleId")):
        tblPr.remove(el)
    sid = OxmlElement("a:tableStyleId")
    sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
    tblPr.append(sid)
    tot = sum(ratios)
    for i, ratio in enumerate(ratios):
        tbl.columns[i].width = Inches(w * ratio / tot)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            c = tbl.cell(i, j)
            c.fill.background()
            c.margin_left = 0
            c.margin_right = 0
            c.margin_top = 0
            c.margin_bottom = 0
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = c.text_frame.paragraphs[0]
            if aligns:
                p.alignment = aligns[j]
            else:
                p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.RIGHT
            p.line_spacing = 1.0
            r = p.add_run()
            r.text = str(val)
            r.font.name = BODY
            r.font.size = Pt(size if not (i == 0 and header) else size - 1.5)
            if i == 0 and header:
                r.font.color.rgb = MUTED
                r.font.bold = True
            else:
                r.font.color.rgb = INK
    if top_rule:
        rule(s, x, y, w, INK, 0.012)
    if header:
        rule(s, x, y + row_h, w, RULE, 0.008)
    rule(s, x, y + row_h * nr, w, INK, 0.012)
    return gt


def note(s, text):
    s.notes_slide.notes_text_frame.text = text


def chip(s, x, y, w, text, color=SAGE, size=9.5):
    b = rect(s, x, y, w, 0.34, fill=PAPER, line=RULE, radius=0.5)
    tf = b.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.12)
    tf.margin_right = Inches(0.12)
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = BODY
    r.font.size = Pt(size)
    r.font.color.rgb = color


n = 0

# =========================================================
# 1 · COVER
# =========================================================
n += 1
s = new_slide()
kicker(s, f"Kelompok 2  ·  Proyek mata kuliah {COURSE}", y=0.78, color=HEART)
pblock(s, M, 1.25, 11.6, 2.3, [TITLE], size=54, color=INK, font=DISPLAY, line=0.96)
pblock(s, M, 3.10, 9.6, 1.0,
       ["Pengolahan sinyal PPG 60 detik: dari rekaman mentah hingga estimasi "
        "yang dapat diverifikasi."], size=19, color=INK2, line=1.28)
rule(s, M, 4.42, 3.0, HEART, 0.03)
pblock(s, 9.3, 4.10, 3.3, 0.4,
       ["60 detik · 100 Hz · 6.000 sampel"], size=11.5, color=MUTED,
       font=DISPLAY, align=PP_ALIGN.RIGHT)
pblock(s, M, 4.62, 2.4, 0.3, ["ANGGOTA KELOMPOK"], size=9, color=MUTED, font=DISPLAY)
for i, (nm, nim) in enumerate(zip(SPEAKERS, NIMS)):
    col, row = i // 4, i % 4
    pblock(s, M + col * 5.70, 4.88 + row * 0.28, 5.4, 0.26,
           [{"runs": [(nm, {"color": INK}),
                      ("   " + nim, {"color": MUTED, "size": 9})]}],
           size=10.5, line=1.0)
apic(s, "hero_pulse.png", 0, 6.02, 13.333)
note(s, "[Adrian Satria Rahardjo, 30 detik] Buka dengan tenang, jangan buru-buru. "
        "\"Selamat pagi. Kami mau mulai dari sesuatu yang mungkin tiap hari kita lihat: "
        "angka BPM di jam tangan.\" Baru perkenalkan tim singkat, lalu sebut alurnya dalam satu tarikan napas: "
        "kenapa PPG, datanya apa, bagaimana mengolahnya, dan dua cara membaca lajunya. "
        "Jangan baca judul. Judul sudah ada di layar; tugas Anda membuat orang penasaran.")

# =========================================================
# 2 · MENGAPA
# =========================================================
n += 1
s = new_slide()
head(s, "01 · Latar Belakang", "Pengukuran denyut nadi melalui cahaya yang dipantulkan")
pblock(s, M, 1.78, 7.0, 2.6, [
    "Sensor optik tidak pernah menyentuh jantung. Ia hanya menembakkan cahaya ke kulit, "
    "lalu melihat berapa banyak yang dipantulkan kembali.",
    {"runs": [("Setiap detak mengubah jumlah darah di pembuluh sehingga cahaya yang kembali "
               "ikut berubah. Dari pola itulah BPM dihitung.", {})], "before": 4},
    {"runs": [("Namun, cahaya yang kembali juga membawa napas, gerakan tangan, dan noise sensor. "
               "Angka mentah belum tentu dapat dipercaya.", {"color": INK2})], "before": 4},
], size=15.5, line=1.34, space=10)

pblock(s, 8.35, 1.80, 4.3, 0.3, ["TUJUAN PENGERJAAN"], size=9.5, color=MUTED, font=DISPLAY)
rule(s, 8.35, 2.12, 4.3, RULE, 0.008)
goals = [
    ("01", "Merepresentasikan sinyal PPG", "termasuk operasi dasar: skala, geser, balik, tambah noise"),
    ("02", "Merancang filter yang tepat", "bandpass Butterworth 0,5–4 Hz, fase nol"),
    ("03", "Membandingkan dua cara hitung BPM", "domain frekuensi vs domain waktu"),
]
y = 2.26
for num, t1, t2 in goals:
    pblock(s, 8.35, y, 0.45, 0.3, [num], size=11, color=HEART, font=DISPLAY)
    pblock(s, 8.85, y - 0.03, 3.8, 0.3, [t1], size=12.5, color=INK, bold=True, line=1.0)
    pblock(s, 8.85, y + 0.26, 3.8, 0.5, [t2], size=10.5, color=MUTED, line=1.15)
    y += 0.82

pblock(s, M, 4.98, 6.0, 0.3, ["ALUR PENGOLAHAN"], size=9.5, color=MUTED, font=DISPLAY)
flow = ["Rekam 60 detik", "Bersihkan", "Baca laju", "Bandingkan"]
for i, f in enumerate(flow):
    bw = 2.62
    b = rect(s, M + i * (bw + 0.45), 5.32, bw, 0.72, fill=PAPER, line=RULE)
    tf = b.text_frame
    tf.margin_left = 0
    tf.margin_right = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = f
    r.font.name = BODY
    r.font.size = Pt(12.5)
    r.font.color.rgb = INK
    if i < 3:
        arrow(s, M + i * (bw + 0.45) + bw + 0.12, 5.68, M + (i + 1) * (bw + 0.45) - 0.12, 5.68,
              color=MUTED, w=0.9)
pblock(s, M, 6.28, 11.5, 0.4,
       ["Tujuan penelitian bukan sekadar memperoleh satu angka, melainkan mengetahui sejauh mana angka tersebut dapat dipercaya."],
       size=12, color=MUTED, italic=True)
footer(s, n)
note(s, "[Adrian Satria Rahardjo, 2 menit] Mulai dari benda yang dikenal: jam tangan, oximeter, atau HP. "
        "Tekankan bahwa sensornya tidak 'mengukur jantung' langsung — ia membaca cahaya. "
        "Kalau ditanya kenapa LED-nya hijau: karena cahaya hijau paling banyak diserap hemoglobin, "
        "jadi perubahannya paling mudah dibaca. Setelah itu sebut tiga pekerjaan kami, lalu tutup dengan kalimat "
        "terakhir di slide: yang penting bukan angkanya, tapi seberapa jauh angka itu bisa dipercaya. "
        "Transisi: 'Supaya jelas apa yang sebenarnya kita baca, mari lihat satu pulsa dulu.'")

# =========================================================
# 3 · KONSEP
# =========================================================
n += 1
s = new_slide()
head(s, "02 · Dasar Teori", "Satu siklus jantung menghasilkan satu pulsa")
apic(s, "pulse_anatomy.png", M, 1.95, 5.95)
pblock(s, 7.05, 1.95, 5.55, 0.3, ["CIRI PENTING SATU PULSA"], size=9.5, color=MUTED, font=DISPLAY)
rows = [
    ("Puncak sistolik", "jantung berkontraksi, darah terdorong ke pembuluh"),
    ("IBI", "jarak ke puncak berikutnya, di data ini ≈ 0,83 detik"),
    ("Satu detak", "satu siklus penuh: naik, turun, lalu istirahat sebentar"),
]
y = 2.30
for t1, t2 in rows:
    rule(s, 7.05, y, 5.55, RULE, 0.008)
    pblock(s, 7.05, y + 0.10, 1.55, 0.3, [t1], size=12.5, color=INK, bold=True)
    pblock(s, 8.70, y + 0.10, 3.9, 0.6, [t2], size=11.5, color=MUTED, line=1.15)
    y += 0.72
rect(s, 7.05, 4.48, 5.55, 0.98, fill=CARD)
pblock(s, 7.28, 4.60, 5.1, 0.3, ["RUMUS YANG SELALU DIGUNAKAN"], size=9, color=MUTED, font=DISPLAY)
pblock(s, 7.28, 4.86, 5.1, 0.5,
       [{"runs": [("HR = 60 / IBI", {"bold": True, "color": INK, "size": 20}),
                  ("   = 60 / 0,83 ≈ 72 BPM", {"color": INK2, "size": 15})]}], size=15)
pblock(s, 7.05, 5.72, 5.55, 1.0,
       ["Rentang 0,5–4 Hz dipertahankan karena di situlah frekuensi detak manusia berada (30–240 BPM)."],
       size=12.5, color=INK2, line=1.28)
footer(s, n)
note(s, "[Dwiky Jerryan Koryanto Muhamma, 1,5 menit] Tunjuk gambar, jangan baca. "
        "\"Ini satu detak. Bagian naiknya cepat, turunnya pelan. Yang kami pakai bukan tingginya, "
        "tapi jarak antar puncak.\" Sebut IBI 0,83 detik, lalu hitung di depan: 60 dibagi 0,83 kira-kira 72. "
        "Kalau ditanya kenapa bukan amplitudo: karena amplitudo berubah tergantung tekanan sensor, warna kulit, "
        "dan gerakan — bukan laju jantung. Transisi: 'Sekarang lihat datanya.'")

# =========================================================
# 4 · DATASET
# =========================================================
n += 1
s = new_slide()
head(s, "02 · Data Penelitian", "Satu menit rekaman terdiri atas enam ribu sampel")
plate(s, "01_raw.png", M, 1.95, 7.65)
stats = [("6.000", "sampel"), ("100", "Hz"), ("60", "detik"), ("0", "data hilang")]
for i, (v, u) in enumerate(stats):
    x = 8.85
    y = 1.98 + i * 1.02
    pblock(s, x, y, 3.5, 0.6, [{"runs": [(v, {"size": 30, "color": INK, "bold": True, "font": DISPLAY}),
                                         ("  " + u, {"size": 11, "color": MUTED})]}], size=30, line=1.0)
    if i < 3:
        rule(s, x, y + 0.74, 3.4, RULE, 0.008)
pblock(s, M, 5.42, 7.8, 1.2,
       [{"runs": [("Rata-rata 1,01 · rentang 0,07–2,04 · std 0,42.", {"bold": True, "color": INK})]},
        "Gangguan terbesar bukan noise kecil, melainkan pergerakan tangan pada detik 25–30."],
       size=12, line=1.3, space=6)
footer(s, n)
note(s, "[Dwiky Jerryan Koryanto Muhamma, 1,5 menit] Sebut empat fakta ini, lalu tunjuk area 25–30 detik. "
        "\"Sisanya relatif bersih. Justru karena data ini cukup bersih, kami bisa memakai sinyal yang sama "
        "untuk menguji apa yang terjadi kalau noise ditambah.\" Kalau ditanya asal data: sebutkan bahwa ini "
        "rekaman 60 detik pada 100 Hz yang disediakan untuk latihan; tidak ada label ground truth medis. "
        "Transisi: 'Sebelum diolah, kami coba dulu empat operasi dasar.'")

# =========================================================
# 5 · OPERASI SINYAL
# =========================================================
n += 1
s = new_slide()
head(s, "03 · Operasi Sinyal", "Empat operasi dasar tidak mengubah periode sinyal", title_size=29)
ops = ["02_scaling.png", "03_shift.png", "04_reversal.png", "06_raw_vs_noisy.png"]
w = 5.45
gap = (CW - 2 * w)
rows = [1.86, 4.18]
for i, fn in enumerate(ops):
    col, row = i % 2, i // 2
    x = M + col * (w + gap)
    plate(s, fn, x, rows[row], w, pad=0.05)
pblock(s, M, 6.50, CW, 0.34,
       [{"runs": [("Tinggi, posisi, urutan, dan bentuk berubah. ", {"bold": True, "color": INK}),
                  ("Yang tetap: periode ≈ 0,83 detik, sehingga HR ≈ 72 BPM.", {})]}],
       size=12, color=INK2)
footer(s, n)
note(s, "[I Gede Dio Devan Satria Prawira, 2 menit] Jangan jelaskan gambar satu per satu seperti membaca daftar. "
        "Mulai dari pola: 'Semua gambar ini sinyal yang sama, cuma diperlakukan beda.' "
        "Setelah empat panel, tunjuk baris paling bawah dan ulangi: periode tetap. "
        "Kalau dosen minta bukti: scaling mengubah tinggi tapi jarak puncak sama; shifting menggeser semua "
        "puncak dengan jarak sama; reversal membalik urutan tapi jaraknya tetap. "
        "Transisi: 'Sekarang lihat kapan tiap detak terjadi.'")

# =========================================================
# 6 · DOMAIN WAKTU
# =========================================================
n += 1
s = new_slide()
head(s, "03 · Domain Waktu", "Sinyal bersifat periodik, tetapi tidak sepenuhnya teratur")
plate(s, "05_noisy.png", M, 2.00, 7.35)
pblock(s, M, 5.06, 7.35, 0.3,
       ["10 detik pertama, dengan noise σ = 0,1 ditambahkan."], size=10, color=MUTED, italic=True)
rule(s, M, 5.50, 7.35, RULE, 0.008)
pblock(s, M, 5.64, 7.35, 1.1,
       ["Pada rekaman asli, detik 25–30 lebih terganggu: tangan bergerak dan garis dasar ikut meloncat. "
        "Gangguan itu bukan noise putih, dan filter tidak dapat membedakannya dari detak."],
       size=12, color=INK2, line=1.3)
pblock(s, 8.35, 2.00, 4.3, 0.3, ["TIGA CIRI YANG LANGSUNG TERLIHAT"], size=9.5, color=MUTED, font=DISPLAY)
obs = [
    ("Periodik", "jarak antar puncak ≈ 0,83 detik, cukup stabil"),
    ("Tidak seragam", "tinggi puncak berubah antar-detak"),
    ("Rentan gangguan", "noise kecil saja sudah mengaburkan puncak"),
]
y = 2.38
for t1, t2 in obs:
    rule(s, 8.35, y, 0.35, HEART, 0.03)
    pblock(s, 8.85, y - 0.04, 3.6, 0.3, [t1], size=12.5, color=INK, bold=True)
    pblock(s, 8.85, y + 0.26, 3.6, 0.7, [t2], size=11, color=MUTED, line=1.18)
    y += 1.02
pblock(s, 8.35, 5.55, 4.1, 1.0,
       ["Domain waktu menjawab kapan dan bagaimana detak terjadi; domain frekuensi menjawab seberapa cepat laju rata-ratanya."],
       size=12.5, color=INK2, line=1.3, italic=True)
footer(s, n)
note(s, "[I Gede Dio Devan Satria Prawira, 1,5 menit] Fokus ke tiga kata: periodik, tidak seragam, rentan gangguan. "
        "\"Perhatikan tingginya beda-beda. Kalau kita pakai tinggi untuk menghitung, hasilnya akan kacau. "
        "Yang kami pakai jaraknya.\" Panel ini sengaja ditambah noise σ = 0,1 supaya kelihatan bahwa "
        "gangguan kecil saja sudah cukup mengaburkan puncak. Saat menyebut detik 25–30, langsung sambungkan: "
        "'Itu yang nanti jadi puncak palsu di slide peak detection.' "
        "Transisi: 'Sebelum masuk ke hitungan, ini susunan sistemnya.'")

# =========================================================
# 7 · SISTEM
# =========================================================
n += 1
s = new_slide()
head(s, "04 · Arsitektur Sistem", "Satu jalur pengolahan, dua pendekatan estimasi")


def block(x, y, w, h, title, sub="", fill=PAPER, line=RULE, tcolor=INK, ssize=9.5):
    b = rect(s, x, y, w, h, fill=fill, line=line)
    tf = b.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.line_spacing = 1.05
    r = p.add_run()
    r.text = title
    r.font.name = BODY
    r.font.size = Pt(11.5)
    r.font.bold = True
    r.font.color.rgb = tcolor
    if sub:
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run()
        r2.text = sub
        r2.font.name = BODY
        r2.font.size = Pt(ssize)
        r2.font.color.rgb = MUTED


bx, bw = 1.05, 2.55
by = [2.02, 3.18, 4.34]
block(bx, by[0], bw, 0.80, "Sinyal PPG", "60 detik, 100 Hz")
block(bx, by[1], bw, 0.80, "Hapus DC", "x − mean(x)")
block(bx, by[2], bw, 0.80, "Bandpass", "Butterworth 0,5–4 Hz")
for i in range(2):
    arrow(s, bx + bw / 2, by[i] + 0.80, bx + bw / 2, by[i + 1] - 0.02)

lanes = [
    (2.02, "DOMAIN WAKTU", "Deteksi puncak", "findpeaks + distance + prominence", "72,2 BPM"),
    (4.34, "DOMAIN FREKUENSI", "FFT", "rfft + cari puncak di 0,5–4 Hz", "73,1 BPM"),
]
for y, tag, name, how, out in lanes:
    pblock(s, 4.55, y - 0.30, 4.4, 0.26, [tag], size=8.5, color=MUTED, font=DISPLAY)
    block(4.55, y, 3.55, 0.86, name, how)
    block(9.05, y, 2.1, 0.86, out, "estimasi", fill=CARD, line=None)
    arrow(s, 8.12, y + 0.43, 9.02, y + 0.43, color=MUTED, w=0.9)
# split: satu masukan, dua jalur
sx = 3.96
line(s, bx + bw, 4.77, sx, 4.77)
line(s, sx, 2.45, sx, 4.77)
arrow(s, sx, 2.45, 4.52, 2.45, color=MUTED, w=0.9)
arrow(s, sx, 4.77, 4.52, 4.77, color=MUTED, w=0.9)
pblock(s, 9.05, 5.45, 3.6, 0.9,
       ["Dua jalur ini tidak saling menggantikan, melainkan saling memverifikasi."],
       size=11.5, color=INK2, line=1.25, italic=True)
pblock(s, M, 5.95, 9.6, 0.8,
       ["Fungsi yang dipakai: readtable → butter/filtfilt → fft / findpeaks. Tersedia di MATLAB maupun Python."],
       size=11.5, color=MUTED)
footer(s, n)
note(s, "[Mochammad Arya Lukmanul Hakim, 1,5 menit] Ini slide arsitektur; jelaskan alurnya, bukan kotaknya. "
        "\"Masuk satu sinyal, dibersihkan, lalu dipecah dua. Kiri membaca waktu, kanan membaca frekuensi. "
        "Dua-duanya bertemu lagi di BPM.\" Sebutkan fungsi MATLAB sekali saja: readtable, butter, filtfilt, "
        "fft, findpeaks. Kalau ditanya kenapa dua jalur: karena satu memberi rata-rata, satu memberi detail "
        "per detak — nanti kelihatan di perbandingan. Transisi: 'Mulai dari yang paling menentukan: filter.'")

# =========================================================
# 8 · FILTERING
# =========================================================
n += 1
s = new_slide()
head(s, "04 · Penyaringan", "Penyaringan menurunkan puncak palsu dari 131 menjadi 72")
plate(s, "09_raw_vs_filtered.png", M, 1.98, 6.85)
pblock(s, M, 4.86, 6.85, 0.3,
       ["Biru: setelah DC dihapus. Oranye: setelah bandpass. Posisi puncak tetap, riaknya hilang."],
       size=10.5, color=MUTED, italic=True)
rule(s, M, 5.42, 6.85, RULE, 0.008)
pblock(s, M, 5.54, 6.85, 0.3, ["PRA-PENGOLAHAN · PENGHAPUSAN DC"], size=9, color=MUTED, font=DISPLAY)
pblock(s, M, 5.82, 6.85, 0.9,
       ["Grafik ini bukan data mentah: offset 1,01 dikurangkan terlebih dahulu (x − mean) sehingga "
        "sumbu-y berpusat di nol. Tanpa langkah ini, mean dan RMS tidak bermakna."],
       size=11, color=INK2, line=1.28)
pblock(s, 7.85, 1.98, 4.75, 0.3, ["FUNGSI PENYARINGAN"], size=9.5, color=MUTED, font=DISPLAY)
pblock(s, 7.85, 2.34, 4.75, 3.2, [
    {"runs": [("Bandpass 0,5–4 Hz, orde 4. ", {"bold": True, "color": INK}),
              ("Frekuensi di bawah 0,5 Hz berasal dari napas dan drift; di atas 4 Hz didominasi noise.", {})]},
    {"runs": [("filtfilt, bukan penyaringan satu arah. ", {"bold": True, "color": INK}),
              ("Penyaringan dilakukan dua arah sehingga fasenya nol dan posisi puncak tidak bergeser.", {})]},
    {"runs": [("Filter tidak menghilangkan noise di dalam band. ", {"bold": True, "color": INK}),
              ("Itu sebabnya motion artifact tetap menjadi kendala.", {})]},
], size=12.5, line=1.3, space=13)
rect(s, 7.85, 5.32, 4.75, 1.18, fill=CARD)
pblock(s, 8.08, 5.44, 4.3, 0.3, ["HASIL PADA NOISE σ = 0,1"], size=8.5, color=MUTED, font=DISPLAY)
pblock(s, 8.08, 5.70, 4.3, 0.6,
       [{"runs": [("131 → 72 puncak", {"size": 24, "bold": True, "color": HEART, "font": DISPLAY}),
                  ("   ·   BPM 122,8 → 72,2", {"size": 11, "color": INK2})]}], size=11)
footer(s, n)
note(s, "[Mochammad Arya Lukmanul Hakim, 2 menit] Sebelum bicara filter, sebut satu langkah preprocessing: "
        "offset DC 1,01 dikurangkan lebih dulu, jadi sumbu-y di grafik ini berpusat di nol. "
        "Angka 131 itu dari sinyal yang sama ditambah noise σ = 0,1, tanpa filter. "
        "Setelah filter, puncaknya kembali 72. Ini bukti paling kuat di presentasi ini: filter bukan kosmetik. "
        "Jelaskan filtfilt dengan gerakan tangan: 'maju sekali, mundur sekali, supaya puncaknya tidak geser.' "
        "Kalau dosen tanya kenapa orde 4: cukup datar di passband dan masih ringan dihitung. "
        "Transisi: 'Setelah bersih, kita lihat isi frekuensinya.'")

# =========================================================
# 9 · FITUR SINYAL (raw vs filtered)
# =========================================================
n += 1
s = new_slide()
head(s, "04 · Fitur Sinyal", "Perubahan fitur sinyal sebelum dan sesudah penyaringan")
pblock(s, M, 1.80, 6.1, 0.3, ["FITUR DASAR · DATA MENTAH VS TERSARING"], size=9.5, color=MUTED, font=DISPLAY)
rows = [
    ["Fitur", "Raw", "Filtered"],
    ["Mean", "1,01", "0,00"],
    ["Std", "0,42", "0,41"],
    ["RMS", "1,09", "0,41"],
    ["Max", "2,04", "0,91"],
    ["Min", "0,07", "−0,74"],
    ["Peak-to-peak", "1,97", "1,65"],
]
table(s, M, 2.16, 6.15, [2.1, 1.0, 1.0], rows, size=12.5, row_h=0.42,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])
pblock(s, M, 5.36, 6.15, 0.9,
       [{"runs": [("Urutannya: hapus DC terlebih dahulu, kemudian bandpass. ", {"bold": True, "color": INK}),
                  ("Hasil bandpass praktis sama karena DC juga terbuang oleh cutoff 0,5 Hz, "
                   "tetapi mean dan RMS baru bermakna setelah DC dihapus.", {"color": INK2})]}],
       size=11.5, line=1.28)

pblock(s, 7.70, 1.80, 4.6, 0.3, ["CARA MEMBACA PERUBAHAN"], size=9.5, color=MUTED, font=DISPLAY)
reads = [
    ("1,01 → 0,00", "Mean. Penghapusan DC: sinyal bergeser ke sekitar nol, bentuknya tidak berubah."),
    ("1,09 → 0,41", "RMS. Pada data mentah, 85% dayanya merupakan offset DC. Setelah DC dihapus, RMS ≈ std."),
    ("1,97 → 1,65", "Peak-to-peak. Puncak tertinggi ikut turun karena drift dan spike hilang."),
]
y = 2.18
for big, small in reads:
    pblock(s, 7.70, y, 4.6, 0.32, [big], size=14, color=INK, bold=True, font=DISPLAY)
    pblock(s, 7.70, y + 0.32, 4.6, 0.62, [small], size=10.5, color=MUTED, line=1.2)
    rule(s, 7.70, y + 0.96, 4.6, RULE, 0.008)
    y += 1.06
rect(s, 7.70, 5.42, 4.6, 1.32, fill=CARD)
pblock(s, 7.90, 5.54, 4.2, 0.3, ["BAND PEMBANDING 0,7–3 HZ"], size=8.5, color=MUTED, font=DISPLAY)
pblock(s, 7.90, 5.82, 4.2, 0.85,
       ["Hasilnya sama: 73,1 BPM (FFT), 72,2 BPM (deteksi puncak), 72 puncak. Kami tetap menggunakan "
        "0,5–4 Hz karena margin terhadap napas lebih longgar."],
       size=10.5, color=INK2, line=1.22)
footer(s, n)
note(s, "[Mochammad Arya Lukmanul Hakim, 1,5 menit] Slide ini menjawab pertanyaan 'apa buktinya filter "
        "mengubah sesuatu'. Jangan bacakan semua baris. Cukup tiga: mean jadi nol (itu buang DC), RMS "
        "turun karena offset hilang, peak-to-peak menyusut karena drift dan spike ikut terbuang. "
        "Tekankan std hampir tidak berubah (0,42 → 0,41): noise di dalam band memang tidak hilang. "
        "Sebut juga band 0,7–3 Hz dari panduan memberi hasil identik di data ini — jadi pilihan 0,5–4 Hz "
        "bukan soal angka, tapi margin. Transisi: 'Sekarang isi frekuensinya.'")

# =========================================================
# 10 · FFT
# =========================================================
n += 1
s = new_slide()
head(s, "05 · Domain Frekuensi", "Detak jantung terwakili oleh satu puncak frekuensi")
plate(s, "10_spec_filtered.png", M, 1.98, 7.05)
pblock(s, M, 4.95, 7.05, 0.3,
       ["Panduan menyarankan fokus 0–5 Hz. Spektrum ditampilkan sampai 10 Hz agar harmonik 2,44 Hz tetap terlihat."],
       size=10.5, color=MUTED, italic=True)
pblock(s, 8.15, 1.98, 4.45, 0.3, ["MEMBACA SPEKTRUM"], size=9.5, color=MUTED, font=DISPLAY)
facts = [
    ("1,22 Hz", "frekuensi detak jantung pada rekaman ini"),
    ("73,1 BPM", "60 × 1,22. Satu puncak, satu laju rata-rata"),
    ("2,44 Hz", "harmonik ke-2, bukan detak kedua; muncul karena bentuk pulsa tidak sinusoidal"),
]
y = 2.34
for big, small in facts:
    pblock(s, 8.15, y, 4.45, 0.32, [big], size=15, color=INK, bold=True)
    pblock(s, 8.15, y + 0.30, 4.45, 0.6, [small], size=10.5, color=MUTED, line=1.18)
    rule(s, 8.15, y + 0.92, 4.45, RULE, 0.008)
    y += 1.04
pblock(s, 8.15, 5.55, 4.45, 0.9,
       ["Di atas 4 Hz spektrum hampir kosong; itu akibat bandpass sebelumnya."],
       size=11.5, color=INK2, line=1.25)
footer(s, n)
note(s, "[Muhammad Rifa Ardhan, 2 menit] Mulai dari yang terlihat: satu puncak tinggi, dua puncak kecil di kanan. "
        "\"Puncak pertama yang kami pakai. Yang kedua bukan detak tambahan — itu harmonik, karena bentuk "
        "pulsanya tidak sinusoidal.\" Sebut resolusi FFT: 1 sampel frekuensi = 1/60 Hz = 1 BPM. "
        "Itu penting untuk slide berikutnya. Kalau ditanya kenapa bukan puncak harmonik: karena laju "
        "perulangan ada di frekuensi dasar. Transisi: 'Tapi angka 73,1 ini punya cerita sendiri.'")

# =========================================================
# 10 · HR FFT
# =========================================================
n += 1
s = new_slide()
head(s, "05 · Estimasi HR dari FFT", "Estimasi FFT merupakan laju rata-rata, bukan laju sesaat")
plate(s, "13_moving_hr.png", M, 1.98, 6.80)
pblock(s, M, 4.55, 6.80, 0.3,
       ["Jendela 10 detik, digeser tiap 5 detik. Sumbu-x adalah waktu awal jendela."],
       size=10.5, color=MUTED, italic=True)
pblock(s, M, 4.95, 6.80, 1.0,
       ["Nilai terendah terjadi pada detik 35, tepat setelah segmen dengan gangguan gerakan terbanyak (25–30 detik)."],
       size=12, color=INK2, line=1.3)
pblock(s, 7.75, 1.98, 4.85, 0.3, ["PENYEBAB PERUBAHAN ANGKA"], size=9.5, color=MUTED, font=DISPLAY)
table(s, 7.75, 2.38, 4.85, [2.2, 1.4, 1.2],
      [["Konfigurasi", "f peak", "BPM"],
       ["Tanpa window", "1,219 Hz", "73,1"],
       ["Window Hann", "1,169 Hz", "70,1"],
       ["Window Hamming", "1,170 Hz", "70,2"]],
      size=12, row_h=0.40)
pblock(s, 7.75, 4.30, 4.85, 1.9,
       ["Window memberi bobot lebih besar pada bagian tengah rekaman. Pada rekaman ini bagian tengah "
        "lebih lambat (68–71 BPM), sehingga hasilnya ikut menurun."],
       size=12, color=INK2, line=1.3)
pblock(s, 7.75, 5.72, 4.85, 0.9,
       [{"runs": [("Yang perlu diingat: ", {"bold": True, "color": INK}),
                  ("FFT menjawab laju rata-rata, bukan laju sesaat.", {})]}],
       size=11.5, line=1.25)
footer(s, n)
note(s, "[Muhammad Rifa Ardhan, 2 menit] Ini slide yang sering memancing pertanyaan, jadi jawab duluan sebelum ditanya. "
        "\"Kalau kami ganti window, hasilnya berubah 3 BPM. Bukan bug.\" Tunjuk grafik moving window: HR memang "
        "turun dari 75 ke 68 lalu naik lagi. Window Hann membobot tengah, dan tengah rekaman ini lebih lambat. "
        "Kalau ditanya mana yang benar: tidak ada yang 'benar' tanpa ground truth; yang penting konsisten dan "
        "disebutkan asumsinya. Transisi: 'Sekarang cara kedua, yang melihat tiap detak.'")

# =========================================================
# 11 · PEAK DETECTION
# =========================================================
n += 1
s = new_slide()
head(s, "06 · Deteksi Puncak", "Deteksi puncak mengenali setiap siklus denyut")
plate(s, "11_peaks.png", M, 1.98, 6.90)
pblock(s, M, 4.82, 6.90, 0.3,
       ["10 detik pertama: 13 puncak. Sepanjang 60 detik, totalnya 72."],
       size=10.5, color=MUTED, italic=True)
pblock(s, 7.95, 1.98, 4.65, 0.3, ["DUA PARAMETER YANG PERLU DISETEL"], size=9.5, color=MUTED, font=DISPLAY)
knobs = [
    ("distance = 27 sampel", "0,27 detik. Batas atas 220 BPM. Mencegah satu detak dihitung dua kali."),
    ("prominence = 30%", "Puncak harus menonjol minimal 30% dari rentang amplitudo."),
]
y = 2.34
for t1, t2 in knobs:
    rect(s, 7.95, y, 4.65, 1.02, fill=CARD)
    pblock(s, 8.15, y + 0.13, 4.25, 0.3, [t1], size=12.5, color=INK, bold=True)
    pblock(s, 8.15, y + 0.42, 4.25, 0.5, [t2], size=10, color=MUTED, line=1.15)
    y += 1.18
pblock(s, 7.95, 5.0, 4.65, 0.3, ["HASIL"], size=9.5, color=MUTED, font=DISPLAY)
pblock(s, 7.95, 5.28, 4.65, 1.4,
       [{"runs": [("72 puncak", {"size": 30, "color": INK, "font": DISPLAY, "bold": True}),
                  ("  dalam 60 detik", {"size": 11, "color": MUTED})]},
        {"runs": [("IBI rata-rata 0,83 s → 72,2 BPM", {"color": INK2})], "before": 2}],
       size=11, line=1.2)
footer(s, n)
note(s, "[Navanza Varel Akbar Mutaqin, 2 menit] Analogi yang enak dipakai: 'distance itu aturan jarak antar orang di antrean; "
        "prominence itu aturan seberapa tinggi orang harus supaya dihitung.' "
        "Jelaskan 27 sampel: 100 sampel per detik, BPM maksimum 220, jadi jarak minimum 60/220 detik = 0,27 s. "
        "Tunjukkan puncak-puncak di grafik dan bilang 'ini 10 detik pertama, totalnya 72 sepanjang menit'. "
        "Transisi: 'Angka 72,2 ini kelihatan meyakinkan. Tapi kami sempat dapat angka lain.'")

# =========================================================
# 12 · VALIDASI PUNCAK
# =========================================================
n += 1
s = new_slide()
head(s, "06 · Validasi Deteksi", "BPM tampak benar meskipun terdapat detak yang hilang")
plate(s, "15_artifact.png", M, 1.90, 6.50)
pblock(s, M, 5.64, 6.50, 0.5,
       ["Segmen 20–40 detik: sinyal mentah di atas, hasil deteksi di bawah. Perhatikan puncak merah yang rapat."],
       size=10.5, color=MUTED, italic=True, line=1.2)
pblock(s, 7.65, 1.96, 4.95, 0.3, ["AMBANG 10% DAN 30% · DATA YANG SAMA"], size=9, color=MUTED, font=DISPLAY)
table(s, 7.65, 2.32, 4.95, [2.0, 1.45, 1.45],
      [["", "10%", "30%"],
       ["Puncak", "75", "72"],
       ["BPM rata-rata", "74,3", "72,2"],
       ["BPM sesaat", "67–182", "67–80"],
       ["SD BPM sesaat", "19,1", "2,8"],
       ["SDNN (SD IBI)", "102 ms", "32 ms"],
       ["IBI min", "330 ms", "750 ms"]],
      size=11.5, row_h=0.36, aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])
pblock(s, 7.65, 4.94, 4.95, 1.1,
       ["Selisih BPM hanya 2, tetapi SD BPM tujuh kali lipat. Itu indikasi puncak palsu: satu interval "
        "tercatat 330 ms sehingga BPM sesaat melonjak ke 182."],
       size=11.5, color=INK2, line=1.28)
pblock(s, 7.65, 5.98, 4.95, 0.6,
       [{"runs": [("Cek jumlah puncak dan SDNN, ", {"bold": True, "color": HEART}),
                  ("bukan hanya BPM.", {"color": INK})]}], size=12)
footer(s, n)
note(s, "[Navanza Varel Akbar Mutaqin, 2 menit] Ceritakan sebagai temuan, bukan kesalahan: "
        "'Awalnya kami pakai ambang bawaan 10%, hasilnya 74,3 BPM — kelihatan bagus. Tapi waktu kami cek, "
        "ada 75 puncak, dan IBI terpendek cuma 330 ms. Itu mustahil.' "
        "Jelaskan SDNN: simpangan baku jarak antar-detak. Kalau meledak, berarti ada detak palsu. "
        "Kalau ditanya kenapa 30%: karena 20–30% masih memberi hasil sama (72 puncak), dan 30% "
        "lebih jauh dari ambang yang meloloskan puncak palsu. "
        "Transisi: 'Sekarang kedua metode kita taruh bersebelahan.'")

# =========================================================
# 13 · PERBANDINGAN
# =========================================================
n += 1
s = new_slide()
head(s, "07 · Perbandingan Metode", "Dua metode estimasi menghasilkan selisih 0,9 BPM")
pblock(s, M, 1.95, CW, 0.3, ["HASIL PADA REKAMAN YANG SAMA"], size=9.5, color=MUTED, font=DISPLAY)
rule(s, M, 2.28, CW, RULE, 0.008)
nums = [
    ("72,2", "BPM", "Deteksi puncak", "mean IBI 0,83 s · 72 puncak", SAGE),
    ("73,1", "BPM", "FFT tanpa window", "f peak 1,219 Hz", HEART),
    ("70,1", "BPM", "FFT + Hann", "f peak 1,169 Hz", MUTED),
    ("0,88", "BPM", "Selisih antar-metode", "≈ 1,2% dari 72,2", INK),
]
for i, (v, u, t1, t2, c) in enumerate(nums):
    x = M + i * (CW / 4)
    stat(s, x, 2.55, CW / 4 - 0.2, v, u, "", size=46, color=c)
    pblock(s, x, 3.62, CW / 4 - 0.25, 0.3, [t1], size=12, color=INK, bold=True)
    pblock(s, x, 3.92, CW / 4 - 0.25, 0.6, [t2], size=10, color=MUTED, line=1.15)
    if i > 0:
        rule(s, x - 0.12, 2.62, 0.008, RULE, 1.15)
pblock(s, M, 4.85, 5.7, 1.7,
       ["Keduanya mengukur besaran yang sama dari sudut berbeda. FFT membaca laju rata-rata "
        "selama 60 detik; deteksi puncak membaca setiap siklus lalu merata-ratakannya."],
       size=12.5, color=INK2, line=1.32)
pblock(s, 6.95, 4.85, 5.7, 1.7,
       [{"runs": [("Catatan jujur: ", {"bold": True, "color": INK}),
                  ("dataset ini tidak memiliki ground truth medis. Selisih 0,9 BPM merupakan selisih antar-metode, "
                   "bukan galat terhadap nilai acuan.", {})]}],
       size=12.5, line=1.32)
rule(s, M, 6.14, CW, RULE, 0.008)
pblock(s, M, 6.32, CW, 0.4,
       ["Resolusi FFT di sini 1/60 Hz = 1 BPM, sehingga selisih 0,9 BPM setara kira-kira satu kotak spektrum."],
       size=11, color=MUTED)
footer(s, n)
note(s, "[Rafi Ahmad Habibi, 1,5 menit] Jangan mengklaim akurasi. Kalimat yang aman: 'kedua metode saling menguatkan'. "
        "Kalau dosen tanya mana yang lebih baik: FFT lebih halus untuk laju rata-rata, peak detection lebih "
        "informatif karena memberi IBI dan SDNN. Sebut juga bahwa 0,88 BPM itu kira-kira satu resolusi FFT. "
        "Transisi: 'Pertanyaan berikutnya: seberapa berisik sampai sistem ini menyerah?'")

# =========================================================
# 14 · NOISE
# =========================================================
n += 1
s = new_slide()
head(s, "07 · Eksperimen Noise", "Batas ketahanan penyaringan terhadap penambahan noise")
plate(s, "12_noise_levels.png", M, 1.95, 4.55)
pblock(s, M, 6.08, 4.55, 0.5,
       ["Empat panel: tanpa noise, lalu σ = 0,02 / 0,1 / 0,3. Tabel di kanan menguji sampai σ = 2."],
       size=10, color=MUTED, italic=True, line=1.2)
pblock(s, 5.75, 1.98, 6.2, 0.3, ["RATA-RATA 30 PERCOBAAN ACAK"], size=9, color=MUTED, font=DISPLAY)
rows = [["σ", "Filter", "Tanpa filter"]]
data = [("0,02", "72,2", "78,7"), ("0,1", "72,2", "115,9"), ("0,3", "72,3", "157,6"),
        ("0,5", "72,3", "158,4"), ("1", "73,2", "158,6"), ("2", "76,5", "158,7")]
for a, b, c in data:
    rows.append([a, b, c])
table(s, 5.75, 2.38, 6.2, [1, 1.4, 1.5], rows, size=11.5, row_h=0.36,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])
pblock(s, 5.75, 5.02, 6.2, 1.2,
       ["Tanpa filter, puncak palsu memenuhi band sehingga BPM jenuh di ≈158. Dengan filter, hasil masih "
        "72,3 pada σ = 0,3; mulai tidak stabil pada σ = 1; dan pada σ = 2 sudah ada detak yang hilang."],
       size=12, color=INK2, line=1.3)
pblock(s, 5.75, 6.20, 6.2, 0.4,
       ["Catatan: noise yang diuji adalah noise putih, bukan gerakan tubuh."], size=10, color=GOLD, italic=True)
footer(s, n)
note(s, "[Rafi Ahmad Habibi, 2 menit] Bacakan tren, bukan semua angka. "
        "\"Sampai σ = 0,3, hasilnya nyaris tidak bergerak. Di σ = 1 mulai ada detak yang terlewat. "
        "Di σ = 2 hasilnya goyang.\" Jelaskan kenapa tanpa filter jenuh: puncak palsu sudah memenuhi jarak "
        "minimum, jadi algoritma berhenti di sekitar 158. Kalau ditanya kenapa filter efektif: noise putih "
        "tersebar rata, sedangkan band kita cuma sekitar 7% dari lebar 0–50 Hz. "
        "Transisi: 'Jadi di mana batas sistem ini?'")

# =========================================================
# 15 · DISKUSI
# =========================================================
n += 1
s = new_slide()
head(s, "08 · Diskusi", "Capaian, keterbatasan, dan rencana pengembangan")
pblock(s, M, 1.95, 5.9, 0.3, ["CAPAIAN"], size=9.5, color=SAGE, font=DISPLAY)
pblock(s, 7.05, 1.95, 5.6, 0.3, ["KETERBATASAN"], size=9.5, color=HEART, font=DISPLAY)
rule(s, M, 2.28, 5.9, SAGE, 0.02)
rule(s, 7.05, 2.28, 5.6, HEART, 0.02)
left = [
    "Bandpass menghilangkan drift dan noise di luar band",
    "Dua metode memberikan jawaban yang hampir sama",
    "Stabil sampai noise σ ≈ 0,3",
    "Parameter memiliki rentang aman yang jelas (prominence 20–30% menghasilkan 72 puncak)",
]
right = [
    "Motion artifact berada di dalam band sehingga tidak dapat dibuang filter",
    "HR tidak konstan: FFT hanya memberikan nilai rata-rata",
    "distance dan prominence disetel secara manual per rekaman",
    "Tidak ada ground truth medis untuk menghitung galat",
]
y = 2.46
for a, b in zip(left, right):
    rule(s, M, y + 0.14, 0.16, SAGE, 0.030)
    pblock(s, M + 0.30, y, 5.45, 0.7, [a], size=12, color=INK2, line=1.25)
    rule(s, 7.05, y + 0.14, 0.16, HEART, 0.030)
    pblock(s, 7.35, y, 5.25, 0.7, [b], size=12, color=INK2, line=1.25)
    y += 0.78
pblock(s, M, 5.72, CW, 0.3, ["LANGKAH BERIKUTNYA"], size=9.5, color=MUTED, font=DISPLAY)
chips = ["Moving-window HR", "Indikator kualitas sinyal", "Bandingkan filter lain", "Validasi dengan EKG"]
cwid = (CW - 0.16 * (len(chips) - 1)) / len(chips)
x = M
for c in chips:
    chip(s, x, 6.05, cwid, c, size=9)
    x += cwid + 0.16
footer(s, n)
note(s, "[Rizqi Abdan, 2 menit] Ini bagian yang menaikkan nilai: kejujuran. "
        "Jangan buru-buru ke kesimpulan. Sebut satu kekuatan, satu kelemahan, bergantian. "
        "\"Yang paling mengganjal adalah motion artifact: frekuensinya masuk band jantung, jadi filter tidak "
        "bisa membedakan.\" Kalau ditanya solusi: indikator kualitas sinyal, atau sensor tambahan (akselerometer) "
        "untuk membuang segmen yang bergerak. Transisi: 'Jadi apa yang kami bawa pulang?'")

# =========================================================
# 16 · KESIMPULAN
# =========================================================
n += 1
s = new_slide()
head(s, "08 · Kesimpulan", "Tiga temuan utama dari pengolahan sinyal PPG")
items = [
    ("01", "PPG yang tercemar noise tetap dapat dibersihkan.",
     "Bandpass 0,5–4 Hz menghilangkan drift dan noise; fase nol menjaga posisi puncak."),
    ("02", "Dua metode memberikan satu jawaban yang konsisten.",
     "FFT 73,1 BPM; deteksi puncak 72,2 BPM. Selisih 0,9 BPM, bukan dua hasil yang saling bertentangan."),
    ("03", "Pemilihan parameter menentukan hasil.",
     "Window dan prominence mengubah hasil. Jumlah puncak dan SDNN perlu diperiksa, bukan hanya BPM."),
]
y = 1.95
for num, t1, t2 in items:
    pblock(s, M, y - 0.04, 0.8, 0.4, [num], size=15, color=HEART, font=DISPLAY)
    pblock(s, M + 0.75, y - 0.08, 10.8, 0.4, [t1], size=20, color=INK, bold=True, line=1.0)
    pblock(s, M + 0.75, y + 0.38, 10.8, 0.5, [t2], size=12, color=MUTED, line=1.25)
    if num != "03":
        rule(s, M, y + 1.12, CW, RULE, 0.008)
    y += 1.30
rect(s, M, 5.92, CW, 0.78, fill=CARD)
pblock(s, M + 0.24, 6.08, CW - 0.5, 0.5,
       [{"runs": [("Demo langsung:  ", {"bold": True, "color": INK}),
                  ("Fs · cutoff · noise σ · distance · prominence — silakan memilih parameter yang akan diubah.", {"color": INK2})]}],
       size=12)
footer(s, n)
note(s, "[Rizqi Abdan, 1,5 menit] Tiga kalimat, lalu berhenti. Jangan mengulang seluruh presentasi. "
        "Kalimat penutup yang disarankan: 'Sinyalnya berisik, tapi lajunya tetap bisa dibaca — asal kita tahu "
        "bagian mana yang harus dipercaya.' Setelah itu langsung pindah ke demo dan tawarkan parameter. "
        "Ingat urutan reset setelah demo ada di README.")

# =========================================================
# 17 · PENUTUP
# =========================================================
n += 1
s = new_slide()
kicker(s, "Terima kasih", y=1.05, color=HEART)
pblock(s, M, 1.50, 11.0, 1.5, ["Terima kasih."], size=54, color=INK, font=DISPLAY, line=1.0)
pblock(s, M, 3.00, 9.0, 0.4, [f"Kelompok 2 · {COURSE} · Estimasi laju detak jantung dari sinyal PPG"], size=12, color=MUTED)
apic(s, "hero_pulse.png", 0, 6.10, 13.333)
note(s, "[Semua] Slide penutup. Ucapkan terima kasih, lalu buka sesi tanya jawab. Demo dan perubahan "
        "parameter ada di slide sebelumnya; kalau dosen meminta, kembali ke sana.")

out = os.path.join(HERE, "Presentasi_PPG_Heart_Rate.pptx")
prs.save(out)
print("saved", out, "slides:", len(prs.slides))
