# ttdpdf — Aplikasi Tambah TTD/Stempel ke PDF

Aplikasi desktop Python (PyQt6) untuk menambahkan tanda tangan (TTD) dan stempel ke file PDF secara batch. Mendukung semua orientasi halaman PDF termasuk **landscape dengan rotasi tersimpan** (`page.rotation=90`).

---

## ✨ Fitur

- 📂 **Multi-file** — pilih beberapa PDF sekaligus (batch processing)
- 🖼️ **Preview real-time** — menggunakan PyMuPDF langsung, preview **identik 100%** dengan hasil export
- 🎯 **Auto-posisi aman** — otomatis hitung posisi TTD di pojok kanan bawah sesuai ukuran halaman
- 📐 **Slider + SpinBox sinkron** — geser slider atau ketik angka langsung
- 🔄 **Rotasi** 0° / 90° / 180° / 270°
- ⚡ **Background processing** — proses berjalan di thread terpisah, UI tidak freeze
- 📊 **Progress dialog** saat memproses banyak file
- 🌙 **Dark theme** modern

---

## 📋 Persyaratan

- Python 3.10+
- Windows 10 / 11

---

## 🚀 Instalasi

```bash
git clone https://github.com/iksanarisandi/ttdpdf.git
cd ttdpdf
pip install -r requirements.txt
```

### Jalankan

```bash
# Dengan jendela CMD
python scripts/ttd_stempel_gui.py

# Tanpa jendela CMD (Windows)
pythonw scripts/ttd_stempel_gui.py

# Atau klik dua kali
TTD Stempel GUI.bat
```

---

## 📖 Cara Penggunaan

1. **Pilih PDF** — klik "📂 Pilih PDF", bisa pilih lebih dari satu file  
   *(slider otomatis menyesuaikan ukuran halaman & posisi TTD dihitung ulang)*

2. **Pilih Gambar TTD** — klik "🖼 Pilih Gambar", disarankan PNG transparan

3. **Atur posisi** via slider atau ketik langsung di spinbox:

   | Kontrol | Fungsi |
   |---------|--------|
   | Posisi X | Kiri / kanan |
   | Posisi Y | Atas / bawah |
   | Ukuran % | Skala gambar |
   | Rotasi | 0° / 90° / 180° / 270° |
   | 📌 Posisi Aman | Reset ke pojok kanan bawah |

4. **Proses** — klik "✅ PROSES SEMUA FILE"  
   Output: `NamaFile_signed.pdf` di folder yang sama *(overwrite otomatis)*

---

## ⚙️ Default Setting

| Setting | Default |
|---------|---------|
| Posisi X | `374` |
| Posisi Y | `208` |
| Ukuran | `60%` |
| Rotasi | `90°` |

---

## 🗂️ Struktur Project

```
ttdpdf/
├── scripts/
│   └── ttd_stempel_gui.py   # Aplikasi utama
├── TTD Stempel GUI.bat      # Launcher Windows
├── requirements.txt
├── .gitignore
└── README.md
```

> File gambar TTD dan dokumen PDF **tidak disertakan** dalam repo (dilindungi `.gitignore`).

---

## 🔧 Catatan Teknis

### PDF Landscape dengan Rotasi Tersimpan

Beberapa PDF landscape disimpan secara internal sebagai portrait dengan atribut `page.rotation=90`. Ini menyebabkan koordinat sistem berbeda antara tampilan dan data internal PDF.

Aplikasi ini mengatasinya dengan menggunakan PyMuPDF secara langsung untuk preview:
- Insert TTD ke memori → render → tampilkan → close **tanpa save**
- Sehingga koordinat preview dan hasil export selalu identik

### Stack

| Komponen | Library |
|----------|---------|
| GUI | PyQt6 |
| PDF | PyMuPDF (fitz) |
| Threading | QThread |
| Image | Pillow |

---

## 📄 Lisensi

MIT License
