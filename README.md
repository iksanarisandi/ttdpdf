# TTD PDF — Aplikasi Tambah TTD/Stempel ke PDF

Aplikasi desktop Python (PyQt6) untuk menambahkan tanda tangan (TTD) dan stempel ke file PDF secara batch. Mendukung semua orientasi halaman PDF termasuk **landscape dengan rotasi tersimpan** (`page.rotation=90`).

---

## ✨ Fitur

- 📂 **Pilih multiple PDF** sekaligus (batch processing)
- 🖼️ **Preview real-time** — menggunakan PyMuPDF langsung, preview **identik 100%** dengan hasil export
- 🎯 **Auto-posisi aman** — otomatis hitung posisi TTD di pojok kanan bawah sesuai ukuran halaman
- 📐 **Slider + SpinBox sinkron** — geser slider atau ketik angka langsung
- 🔄 **Rotasi 0°/90°/180°/270°** 
- ⚡ **Background processing** — PDF diproses di thread terpisah, UI tidak freeze
- 📊 **Progress dialog** saat proses banyak file
- 🌙 **Dark theme** modern (Catppuccin Mocha)

---

## 🖥️ Screenshot

> Preview akan muncul otomatis setelah PDF dipilih, identik dengan hasil export.

---

## 📋 Persyaratan

- Python 3.10+
- Windows (diuji di Windows 10/11)

### Dependencies

```
PyMuPDF >= 1.24.0
Pillow  >= 10.0.0
PyQt6   >= 6.6.0
```

---

## 🚀 Instalasi

### 1. Clone repo

```bash
git clone https://github.com/YOUR_USERNAME/ttdpdf.git
cd ttdpdf
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Jalankan aplikasi

**Option A — Klik dua kali:**
```
TTD Stempel GUI.bat
```

**Option B — Dari terminal:**
```bash
python scripts/ttd_stempel_gui.py
```

**Option C — Tanpa jendela CMD (Windows):**
```bash
pythonw scripts/ttd_stempel_gui.py
```

---

## 📖 Panduan Penggunaan

### Langkah 1 — Pilih File PDF
Klik tombol **"📂 Pilih PDF"** dan pilih satu atau beberapa file PDF.

> Setelah PDF dipilih, aplikasi otomatis:
> - Membaca ukuran halaman PDF
> - Menyesuaikan batas slider sesuai dimensi halaman
> - Menghitung posisi TTD yang aman (pojok kanan bawah)
> - Menampilkan preview halaman pertama

### Langkah 2 — Pilih Gambar TTD/Stempel
Klik **"🖼 Pilih Gambar"** dan pilih file gambar TTD/Stempel (PNG/JPG).

> Disarankan menggunakan file **PNG dengan latar transparan** agar TTD menyatu dengan dokumen.

### Langkah 3 — Atur Posisi

| Kontrol | Fungsi |
|---------|--------|
| **Slider Posisi X** | Geser TTD ke kiri/kanan |
| **Slider Posisi Y** | Geser TTD ke atas/bawah |
| **Slider Ukuran** | Perbesar/perkecil TTD (%) |
| **Rotasi 0°/90°/180°/270°** | Putar TTD |
| **📌 Posisi Aman** | Reset ke pojok kanan bawah halaman |

> **Koordinat PDF:**  
> `X=0, Y=0` adalah sudut **kiri atas** halaman.  
> Nilai X bertambah ke kanan, nilai Y bertambah ke bawah.

### Langkah 4 — Proses
Klik **"✅ PROSES SEMUA FILE"**.

File output disimpan di folder yang sama dengan file asli, dengan nama:
```
NamaFile_signed.pdf
```

> File `_signed` lama akan **otomatis diganti** (overwrite) setiap kali proses.

---

## ⚙️ Default Setting

Nilai default saat aplikasi dibuka:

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
│   └── ttd_stempel_gui.py   # Aplikasi utama (PyQt6)
├── TTD Stempel GUI.bat      # Launcher Windows
├── requirements.txt         # Dependencies Python
├── .gitignore
└── README.md
```

---

## 🔧 Penjelasan Teknis

### Masalah PDF Landscape dengan Rotasi Tersimpan

Banyak PDF landscape yang sebenarnya **disimpan sebagai portrait** di dalam file, namun ditampilkan landscape dengan atribut `page.rotation = 90`. Ini menyebabkan koordinat sistem berbeda antara tampilan dan penyimpanan.

Aplikasi ini mengatasi hal ini dengan:
- Menggunakan `page.rect` (yang sudah memperhitungkan rotasi) sebagai acuan koordinat
- Menggunakan PyMuPDF langsung untuk preview (insert ke memori → render → discard), sehingga koordinat **selalu konsisten** antara preview dan hasil export

### Stack Teknologi

| Komponen | Library |
|----------|---------|
| GUI | PyQt6 |
| PDF processing | PyMuPDF (fitz) |
| Image processing | Pillow |
| Background task | QThread |

---

## 📄 Lisensi

MIT License — bebas digunakan dan dimodifikasi.

---

*Dibuat untuk keperluan internal Rumah Tahanan Negara Kelas IIB Malino.*
