@echo off
chcp 65001 >nul
title Mo Web Ôn Tập Cuối HK1 Tiếng Anh 7 · Global Success — Chay Offline 100%%
echo ====================================================================
echo   Ôn Tập Cuối HK1 Tiếng Anh 7 · Global Success
echo   Thay giao Nguyen Tien Tuc — Truong THCS Thanh An, Ninh Binh
echo ====================================================================
echo.
set "TARGET=%~dp0index.html"
if not exist "%TARGET%" (
    echo [LOI] Khong tim thay tep index.html tai: %TARGET%
    pause
    exit /b 1
)
echo [OK] Dang mo ung dung Web Offline tren trinh duyet mac dinh...
start "" "%TARGET%"
timeout /t 2 >nul
exit /b 0
