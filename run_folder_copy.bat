@echo off
chcp 65001 > nul
title Smart Folder Copy App

echo ==========================================
echo      اپلیکیشن کپی پوشه‌ها
echo ==========================================
echo.

echo در حال بررسی وابستگی‌ها...

REM بررسی وجود Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo خطا: Python نصب نشده است
    echo لطفاً ابتدا Python را نصب کنید
    pause
    exit /b 1
)

REM بررسی وجود PyQt5
python -c "import PyQt5" >nul 2>&1
if %errorlevel% neq 0 (
    echo در حال نصب PyQt5...
    pip install PyQt5
    if %errorlevel% neq 0 (
        echo خطا در نصب PyQt5
        pause
        exit /b 1
    )
)

echo وابستگی‌ها بررسی شدند ✓
echo.
echo در حال اجرای اپلیکیشن...
echo.

REM اجرای اپلیکیشن
python folder_copy_app.py

if %errorlevel% neq 0 (
    echo.
    echo خطا در اجرای برنامه
    pause
)

echo.
echo برنامه بسته شد
pause
