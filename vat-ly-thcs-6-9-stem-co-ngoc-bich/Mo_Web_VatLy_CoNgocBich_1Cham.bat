@echo off
chcp 65001 >nul
title Kinh Tang Co Giao Le Thi Ngoc Bich — Vat Ly THCS (6-9) & STEM
echo ====================================================================
echo   KINH TANG CO GIAO LE THI NGOC BICH — TRUONG THCS PHAN BOI CHAU
echo   Cong Hoc Lieu Vat Ly THCS (6-7-8-9) & STEM — Chay Offline 100%%
echo ====================================================================
set "TARGET=%~dp0index.html"
if not exist "%TARGET%" (
    echo [LOI] Khong tim thay index.html!
    pause
    exit /b 1
)
echo [OK] Dang mo ung dung Web Offline tren trinh duyet mac dinh...
start "" "%TARGET%"
timeout /t 2 >nul
exit /b 0
