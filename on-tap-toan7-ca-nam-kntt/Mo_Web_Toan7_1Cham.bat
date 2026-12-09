@echo off
chcp 65001 >nul
title Mo Web On Tap Toan 7 Ca Nam (SGK KNTT) — Chay Offline 100%%
echo ====================================================================
echo   ON TAP TOAN 7 CA NAM — SGK KET NOI TRI THUC VOI CUOC SONG
echo   Thay giao Nguyen Tien Tuc — Truong THCS Thanh An, Ninh Binh
echo ====================================================================
echo.
set "TARGET=%~dp0index.html"
if not exist "%TARGET%" (
    echo [LOI] Khong tim thay tep index.html tai: %TARGET%
    echo Vui long giu tep .bat nay nam cung thu muc voi index.html!
    pause
    exit /b 1
)
echo [OK] Dang mo ung dung Web Offline tren trinh duyet mac dinh...
echo [INFO] Ung dung chay 100%% khong can Internet (Zero-CDN).
start "" "%TARGET%"
timeout /t 2 >nul
exit /b 0
