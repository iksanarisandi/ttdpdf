# -*- coding: utf-8 -*-
"""
Aplikasi Desktop: Tambah TTD/Stempel ke PDF
Stack: PyQt6 + PyMuPDF (fitz) + Pillow
Versi 3.0 -- Rewrite dengan PyQt6
"""

import os
import sys as _sys

# Fix encoding Windows console agar emoji tidak crash
if hasattr(_sys.stdout, 'reconfigure'):
    _sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(_sys.stderr, 'reconfigure'):
    _sys.stderr.reconfigure(encoding='utf-8', errors='replace')
import io
import sys
from pathlib import Path

import fitz  # PyMuPDF
from PIL import Image

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QGridLayout, QLabel, QPushButton, QSlider, QFileDialog, QMessageBox,
    QScrollArea, QButtonGroup, QRadioButton, QGroupBox, QSizePolicy,
    QFrame, QProgressDialog, QSpinBox,
)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QPixmap, QImage, QFont, QIcon, QColor, QPalette


# ─────────────────────────────────────────────────────────────
#  Worker thread: proses PDF di background agar UI tidak freeze
# ─────────────────────────────────────────────────────────────
class ProcessWorker(QThread):
    progress = pyqtSignal(int, str)   # (index, filename)
    finished = pyqtSignal(int, list)  # (success_count, failed_list)
    error    = pyqtSignal(str)

    def __init__(self, pdf_files, sig_path, x, y, scale_pct, rot, parent=None):
        super().__init__(parent)
        self.pdf_files  = pdf_files
        self.sig_path   = sig_path
        self.x          = x
        self.y          = y
        self.scale_pct  = scale_pct
        self.rot        = rot

    def run(self):
        try:
            # Ukuran asli TTD (dalam pixel → anggap 1px = 1pt untuk PDF 72dpi)
            sig_pil = Image.open(self.sig_path)
            orig_w, orig_h = sig_pil.size
            sig_pil.close()

            sig_w = orig_w * self.scale_pct
            sig_h = orig_h * self.scale_pct

            # Jika dirotasi 90/270 tukar dimensi agar rect-nya benar
            if self.rot in (90, 270):
                sig_w, sig_h = sig_h, sig_w

            success = 0
            failed  = []

            for i, pdf_file in enumerate(self.pdf_files):
                self.progress.emit(i, os.path.basename(pdf_file))
                try:
                    doc  = fitz.open(pdf_file)
                    rect = fitz.Rect(self.x, self.y,
                                     self.x + sig_w, self.y + sig_h)

                    for page_num in range(len(doc)):
                        page = doc[page_num]
                        page.insert_image(rect, filename=self.sig_path,
                                          overlay=True, rotate=self.rot)

                    # Selalu overwrite file _signed agar user tidak bingung
                    # (hapus file lama dulu kalau ada)
                    path_obj = Path(pdf_file)
                    out_path = path_obj.parent / f"{path_obj.stem}_signed{path_obj.suffix}"
                    if out_path.exists():
                        out_path.unlink()   # hapus file lama

                    # Simpan dengan garbage=4 agar gambar benar-benar ter-embed
                    doc.save(str(out_path), garbage=4, deflate=True, clean=True)
                    doc.close()
                    success += 1
                    print(f"[OK] {out_path}")

                except Exception as e:
                    print(f"[GAGAL] {pdf_file}: {e}")
                    failed.append((pdf_file, str(e)))
                    try:
                        doc.close()
                    except Exception:
                        pass

            self.finished.emit(success, failed)

        except Exception as e:
            self.error.emit(str(e))


# ─────────────────────────────────────────────────────────────
#  Main Window
# ─────────────────────────────────────────────────────────────
class TTDStempelApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tambah TTD / Stempel ke PDF")
        self.resize(1100, 720)
        self.setMinimumSize(900, 600)

        # State
        self.pdf_files    : list[str] = []
        self.sig_path     : str       = ""
        self.pdf_page_w   : float     = 595.0   # lebar halaman PDF dalam poin
        self.pdf_page_h   : float     = 842.0   # tinggi halaman PDF dalam poin
        self._preview_timer = QTimer(self)
        self._preview_timer.setSingleShot(True)
        self._preview_timer.timeout.connect(self._do_preview)

        self._apply_dark_theme()
        self._build_ui()
        self._load_default_signature()

    # ── Tema ─────────────────────────────────────────────────
    def _apply_dark_theme(self):
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #1e1e2e;
                color: #cdd6f4;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 13px;
            }
            QGroupBox {
                border: 1px solid #45475a;
                border-radius: 8px;
                margin-top: 8px;
                padding-top: 10px;
                color: #89b4fa;
                font-weight: bold;
                font-size: 13px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 4px;
            }
            QPushButton {
                background-color: #313244;
                color: #cdd6f4;
                border: 1px solid #45475a;
                border-radius: 6px;
                padding: 6px 14px;
                font-size: 13px;
            }
            QPushButton:hover  { background-color: #45475a; }
            QPushButton:pressed{ background-color: #585b70; }
            QPushButton#btn_process {
                background-color: #40a02b;
                color: #ffffff;
                font-size: 15px;
                font-weight: bold;
                border: none;
                padding: 10px;
                border-radius: 8px;
            }
            QPushButton#btn_process:hover  { background-color: #57be3e; }
            QPushButton#btn_process:pressed{ background-color: #2d7a1e; }
            QPushButton#btn_preview {
                background-color: #1e66f5;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 7px 14px;
            }
            QPushButton#btn_preview:hover { background-color: #3d7ef7; }
            QSlider::groove:horizontal {
                height: 4px;
                background: #45475a;
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                width: 16px; height: 16px;
                background: #89b4fa;
                border-radius: 8px;
                margin: -6px 0;
            }
            QSlider::sub-page:horizontal {
                background: #89b4fa;
                border-radius: 2px;
            }
            QLabel#info_label {
                color: #a6adc8;
                font-size: 11px;
            }
            QLabel#preview_placeholder {
                color: #45475a;
                font-size: 14px;
            }
            QScrollArea {
                border: 1px solid #313244;
                border-radius: 8px;
                background-color: #181825;
            }
            QRadioButton {
                spacing: 5px;
                color: #cdd6f4;
            }
            QRadioButton::indicator {
                width: 16px; height: 16px;
                border-radius: 8px;
                border: 2px solid #89b4fa;
                background: #1e1e2e;
            }
            QRadioButton::indicator:checked {
                background: #89b4fa;
            }
            QSpinBox {
                background-color: #313244;
                color: #cdd6f4;
                border: 1px solid #45475a;
                border-radius: 5px;
                padding: 3px 6px;
            }
        """)

    # ── Build UI ─────────────────────────────────────────────
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(10, 10, 10, 10)
        root_layout.setSpacing(10)

        # ── Panel kiri (kontrol) ──────────────────────────────
        left_widget = QWidget()
        left_widget.setFixedWidth(330)
        left_layout = QVBoxLayout(left_widget)
        left_layout.setSpacing(8)
        left_layout.setContentsMargins(0, 0, 0, 0)

        # Judul
        title_lbl = QLabel("✍  TTD / Stempel ke PDF")
        title_lbl.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        title_lbl.setStyleSheet("color: #89b4fa; margin-bottom: 4px;")
        left_layout.addWidget(title_lbl)

        # ── Group: File ───────────────────────────────────────
        grp_file = QGroupBox("File")
        grp_file_layout = QGridLayout(grp_file)
        grp_file_layout.setSpacing(6)

        grp_file_layout.addWidget(QLabel("PDF:"), 0, 0)
        self.pdf_lbl = QLabel("Belum ada file dipilih")
        self.pdf_lbl.setStyleSheet("color: #6c7086; font-size: 12px;")
        self.pdf_lbl.setWordWrap(True)
        grp_file_layout.addWidget(self.pdf_lbl, 0, 1)
        btn_pdf = QPushButton("📂  Pilih PDF")
        btn_pdf.clicked.connect(self._select_pdf)
        grp_file_layout.addWidget(btn_pdf, 0, 2)

        grp_file_layout.addWidget(QLabel("TTD:"), 1, 0)
        self.sig_lbl = QLabel("Belum ada gambar")
        self.sig_lbl.setStyleSheet("color: #6c7086; font-size: 12px;")
        self.sig_lbl.setWordWrap(True)
        grp_file_layout.addWidget(self.sig_lbl, 1, 1)
        btn_sig = QPushButton("🖼  Pilih Gambar")
        btn_sig.clicked.connect(self._select_sig)
        grp_file_layout.addWidget(btn_sig, 1, 2)

        # Label info ukuran halaman PDF
        self.page_size_lbl = QLabel("Ukuran halaman: -")
        self.page_size_lbl.setStyleSheet("color: #fab387; font-size: 11px;")
        grp_file_layout.addWidget(self.page_size_lbl, 2, 0, 1, 3)

        left_layout.addWidget(grp_file)

        # ── Group: Posisi & Ukuran ────────────────────────────
        grp_pos = QGroupBox("Posisi & Ukuran")
        grp_pos_layout = QGridLayout(grp_pos)
        grp_pos_layout.setSpacing(6)
        grp_pos_layout.setColumnStretch(1, 1)

        def _make_slider_row(label_text, min_v, max_v, default, row,
                             on_change, unit=""):
            lbl = QLabel(label_text)
            grp_pos_layout.addWidget(lbl, row, 0)

            spinbox = QSpinBox()
            spinbox.setRange(min_v, max_v)
            spinbox.setValue(default)
            spinbox.setSuffix(unit)
            spinbox.setFixedWidth(80)
            grp_pos_layout.addWidget(spinbox, row, 2)

            slider = QSlider(Qt.Orientation.Horizontal)
            slider.setRange(min_v, max_v)
            slider.setValue(default)
            grp_pos_layout.addWidget(slider, row, 1)

            # Sinkronisasi slider ↔ spinbox
            slider.valueChanged.connect(spinbox.setValue)
            spinbox.valueChanged.connect(slider.setValue)
            slider.valueChanged.connect(on_change)

            return slider, spinbox

        self.slider_x, self.spin_x = _make_slider_row(
            "Posisi X", 0, 1200, 374, 0, self._schedule_preview)
        self.slider_y, self.spin_y = _make_slider_row(
            "Posisi Y", 0, 900,  208, 1, self._schedule_preview)
        self.slider_s, self.spin_s = _make_slider_row(
            "Ukuran",   5, 200,   60, 2, self._schedule_preview, "%")

        # Tombol posisi aman (pojok kanan bawah)
        btn_safe = QPushButton("📌  Posisi Aman (Kanan Bawah)")
        btn_safe.clicked.connect(self._set_safe_position)
        btn_safe.setToolTip("Otomatis set posisi TTD di pojok kanan bawah halaman")
        grp_pos_layout.addWidget(btn_safe, 3, 0, 1, 3)

        left_layout.addWidget(grp_pos)

        # ── Group: Rotasi ─────────────────────────────────────
        grp_rot = QGroupBox("Rotasi")
        grp_rot_layout = QHBoxLayout(grp_rot)
        self.rot_group = QButtonGroup(self)
        for deg in ("0°", "90°", "180°", "270°"):
            rb = QRadioButton(deg)
            if deg == "90°":
                rb.setChecked(True)
            self.rot_group.addButton(rb, int(deg[:-1]))
            grp_rot_layout.addWidget(rb)
        self.rot_group.buttonClicked.connect(lambda _: self.show_preview())

        left_layout.addWidget(grp_rot)

        # ── Info label ────────────────────────────────────────
        self.info_lbl = QLabel("Pilih file PDF untuk memulai")
        self.info_lbl.setObjectName("info_label")
        self.info_lbl.setWordWrap(True)
        left_layout.addWidget(self.info_lbl)

        # ── Tombol Preview & Proses ───────────────────────────
        btn_preview = QPushButton("🔄  Perbarui Preview")
        btn_preview.setObjectName("btn_preview")
        btn_preview.clicked.connect(self.show_preview)
        left_layout.addWidget(btn_preview)

        btn_process = QPushButton("✅  PROSES SEMUA FILE")
        btn_process.setObjectName("btn_process")
        btn_process.clicked.connect(self._process_all)
        left_layout.addWidget(btn_process)

        left_layout.addStretch()
        root_layout.addWidget(left_widget)

        # ── Panel kanan (preview) ─────────────────────────────
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(4)

        preview_title = QLabel("PREVIEW")
        preview_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        preview_title.setStyleSheet("color: #6c7086; font-size: 12px; font-weight: bold;")
        right_layout.addWidget(preview_title)

        self.scroll_area = QScrollArea()
        self.scroll_area.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.scroll_area.setWidgetResizable(True)

        self.preview_lbl = QLabel("Preview akan muncul\nsetelah file PDF dipilih")
        self.preview_lbl.setObjectName("preview_placeholder")
        self.preview_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_lbl.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.scroll_area.setWidget(self.preview_lbl)

        right_layout.addWidget(self.scroll_area, 1)
        root_layout.addWidget(right_widget, 1)

    # ── Default Signature ─────────────────────────────────────
    def _load_default_signature(self):
        base_dir = Path(__file__).resolve().parent.parent
        default  = base_dir / "ttd stempel karutan.png"
        if default.exists():
            self.sig_path = str(default)
            self.sig_lbl.setText(default.name)
            self.sig_lbl.setStyleSheet("color: #a6e3a1; font-size: 12px;")

    # ── File selectors ────────────────────────────────────────
    def _select_pdf(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Pilih File PDF", "", "PDF Files (*.pdf)")
        if files:
            self.pdf_files = files
            n = len(files)
            self.pdf_lbl.setText(f"{n} file dipilih")
            self.pdf_lbl.setStyleSheet("color: #a6e3a1; font-size: 12px;")
            self._update_page_size()   # <-- baca ukuran halaman & sesuaikan slider
            self.show_preview()

    def _select_sig(self):
        file, _ = QFileDialog.getOpenFileName(
            self, "Pilih Gambar TTD/Stempel", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)")
        if file:
            self.sig_path = file
            self.sig_lbl.setText(os.path.basename(file))
            self.sig_lbl.setStyleSheet("color: #a6e3a1; font-size: 12px;")
            self.show_preview()

    # ── Helpers ───────────────────────────────────────────────
    def _get_rotation(self) -> int:
        return self.rot_group.checkedId()

    def _update_page_size(self):
        """Baca dimensi halaman PDF pertama, sesuaikan batas slider dan posisi default"""
        if not self.pdf_files:
            return
        try:
            doc  = fitz.open(self.pdf_files[0])
            page = doc[0]
            pw   = page.rect.width
            ph   = page.rect.height
            doc.close()

            self.pdf_page_w = pw
            self.pdf_page_h = ph

            # Update batas slider sesuai ukuran halaman (tambah sedikit margin)
            self.slider_x.setRange(0, int(pw))
            self.spin_x.setRange(0, int(pw))
            self.slider_y.setRange(0, int(ph))
            self.spin_y.setRange(0, int(ph))

            # Info label ukuran halaman
            orient = "Portrait" if ph > pw else "Landscape"
            self.page_size_lbl.setText(
                f"Ukuran halaman: {pw:.0f} x {ph:.0f} pt  ({orient})"
            )

            # Auto-set posisi ke pojok kanan bawah
            self._set_safe_position()

        except Exception as e:
            print(f"[WARNING] Gagal baca ukuran halaman: {e}")

    def _set_safe_position(self):
        """Set posisi TTD ke pojok kanan bawah halaman dengan margin 20pt"""
        if not self.sig_path or not os.path.exists(self.sig_path):
            return
        try:
            sig_pil  = Image.open(self.sig_path)
            orig_w, orig_h = sig_pil.size
            sig_pil.close()

            scale_pct = self.spin_s.value() / 100
            sig_w = orig_w * scale_pct
            sig_h = orig_h * scale_pct

            rot = self._get_rotation()
            if rot in (90, 270):
                sig_w, sig_h = sig_h, sig_w

            pw = self.pdf_page_w
            ph = self.pdf_page_h
            margin = 20

            x_safe = max(0, int(pw - sig_w - margin))
            y_safe = max(0, int(ph - sig_h - margin))

            # Block sinyal sementara agar tidak trigger preview berkali-kali
            self.slider_x.blockSignals(True)
            self.spin_x.blockSignals(True)
            self.slider_y.blockSignals(True)
            self.spin_y.blockSignals(True)

            self.spin_x.setValue(x_safe)
            self.slider_x.setValue(x_safe)
            self.spin_y.setValue(y_safe)
            self.slider_y.setValue(y_safe)

            self.slider_x.blockSignals(False)
            self.spin_x.blockSignals(False)
            self.slider_y.blockSignals(False)
            self.spin_y.blockSignals(False)

            self.show_preview()

        except Exception as e:
            print(f"[WARNING] Gagal hitung posisi aman: {e}")

    def _schedule_preview(self):
        """Debounce 250ms agar slider tidak lag saat digeser"""
        self._preview_timer.start(250)

    def show_preview(self):
        self._preview_timer.stop()
        self._do_preview()

    # ── Preview ───────────────────────────────────────────────
    def _do_preview(self):
        """
        Preview menggunakan PyMuPDF murni:
        Insert TTD ke doc di MEMORI → render → tampilkan → close tanpa save.
        Ini menjamin preview IDENTIK 100% dengan hasil export,
        termasuk untuk PDF landscape dengan page.rotation=90.
        """
        if not self.pdf_files:
            return

        try:
            pdf_path  = self.pdf_files[0]
            sig_path  = self.sig_path
            scale_pct = self.spin_s.value() / 100
            rot       = self._get_rotation()
            x_pos     = self.spin_x.value()
            y_pos     = self.spin_y.value()

            # Buka PDF (hanya di memori, tidak akan di-save)
            doc  = fitz.open(pdf_path)
            page = doc[0]

            pdf_w_pt   = page.rect.width
            pdf_h_pt   = page.rect.height
            stored_rot = page.rotation   # rotasi yang tersimpan di PDF (bisa 90, 180, dll)

            # ── Insert TTD ke memori (sama persis dengan ProcessWorker) ──
            if sig_path and os.path.exists(sig_path):
                try:
                    from PIL import Image as _PIL
                    _si = _PIL.open(sig_path)
                    orig_w, orig_h = _si.size
                    _si.close()

                    sig_w = orig_w * scale_pct
                    sig_h = orig_h * scale_pct
                    if rot in (90, 270):
                        sig_w, sig_h = sig_h, sig_w

                    rect = fitz.Rect(x_pos, y_pos,
                                     x_pos + sig_w, y_pos + sig_h)
                    page.insert_image(rect, filename=sig_path,
                                      overlay=True, rotate=rot)
                except Exception as e:
                    print(f"[WARNING] Preview insert gagal: {e}")

            # ── Render halaman (sudah include TTD) ke pixels ──
            avail_w = max(400, self.scroll_area.width()  - 20)
            avail_h = max(300, self.scroll_area.height() - 20)
            scale_x = avail_w / max(pdf_w_pt, 1)
            scale_y = avail_h / max(pdf_h_pt, 1)
            render_scale = min(scale_x, scale_y, 2.0)

            mat = fitz.Matrix(render_scale, render_scale)
            pix = page.get_pixmap(matrix=mat, alpha=False)

            # Close tanpa save → perubahan TTD di memori dibuang
            doc.close()

            # ── Tampilkan di panel preview ──
            qimg = QImage(
                pix.samples,
                pix.width, pix.height,
                pix.stride,
                QImage.Format.Format_RGB888,
            )
            pixmap = QPixmap.fromImage(qimg)
            self.preview_lbl.setPixmap(pixmap)
            self.preview_lbl.setObjectName("")

            self.info_lbl.setText(
                f"X={x_pos}  Y={y_pos}  |  "
                f"Ukuran={self.spin_s.value()}%  |  Rotasi TTD={rot}\u00b0  |  "
                f"PDF: {pdf_w_pt:.0f}\u00d7{pdf_h_pt:.0f}pt  (rot_stored={stored_rot}\u00b0)"
            )

        except Exception as e:
            self.preview_lbl.setText(f"\u274c Error preview:\n{e}")
            print(f"[ERROR] Preview: {e}")

    # ── Proses ───────────────────────────────────────────────
    def _process_all(self):
        if not self.pdf_files:
            QMessageBox.warning(self, "Peringatan", "Pilih file PDF terlebih dahulu!")
            return
        if not self.sig_path or not os.path.exists(self.sig_path):
            QMessageBox.warning(self, "Peringatan", "Pilih gambar TTD/Stempel terlebih dahulu!")
            return

        # Dialog progress
        self.progress_dlg = QProgressDialog(
            "Memproses file...", "Batal", 0, len(self.pdf_files), self)
        self.progress_dlg.setWindowTitle("Memproses")
        self.progress_dlg.setWindowModality(Qt.WindowModality.WindowModal)
        self.progress_dlg.setMinimumDuration(0)
        self.progress_dlg.show()

        self.worker = ProcessWorker(
            pdf_files  = self.pdf_files,
            sig_path   = self.sig_path,
            x          = self.spin_x.value(),
            y          = self.spin_y.value(),
            scale_pct  = self.spin_s.value() / 100,
            rot        = self._get_rotation(),
        )
        self.worker.progress.connect(self._on_worker_progress)
        self.worker.finished.connect(self._on_worker_done)
        self.worker.error.connect(self._on_worker_error)
        self.worker.start()

    def _on_worker_progress(self, idx: int, fname: str):
        self.progress_dlg.setValue(idx)
        self.progress_dlg.setLabelText(f"Memproses: {fname}")

    def _on_worker_done(self, success: int, failed: list):
        self.progress_dlg.close()
        total = len(self.pdf_files)
        msg   = f"✅ Berhasil: {success} dari {total} file\n\n"
        if failed:
            msg += "❌ Gagal:\n"
            for f, err in failed[:5]:
                msg += f"• {os.path.basename(f)}: {err}\n"
        else:
            msg += "Semua file disimpan dengan suffix '_signed'\ndi folder yang sama dengan file asli."
        QMessageBox.information(self, "Selesai", msg)

    def _on_worker_error(self, err: str):
        self.progress_dlg.close()
        QMessageBox.critical(self, "Error", f"Terjadi error:\n{err}")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Perbarui preview saat jendela di-resize
        if self.pdf_files:
            self._schedule_preview()


# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("TTD Stempel PDF")
    window = TTDStempelApp()
    window.show()
    sys.exit(app.exec())
