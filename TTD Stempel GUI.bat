@echo off
cd /d "%~dp0"
echo Menjalankan Aplikasi TTD Stempel...
python "scripts\ttd_stempel_gui.py"
if errorlevel 1 (
    echo.
    echo [ERROR] Aplikasi gagal dijalankan. Tekan tombol apa saja untuk melihat error.
    pause
)
