@echo off
setlocal
cd /d "%~dp0"
title Building TikTokLiveChat.exe

echo.
echo === [1/4] Installing required packages ===
py -m pip install -U pyinstaller pillow PySide6 TikTokLive
if errorlevel 1 exit /b 1

echo.
echo === [2/4] Creating icon from chat.png ===
py make_icon.py
if errorlevel 1 exit /b 1

echo.
echo === [3/4] Building the exe (this takes a few minutes) ===
py -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name TikTokLiveChat ^
  --icon chat.ico ^
  --add-data "chat.png;." ^
  --collect-all TikTokLive ^
  main.py
if errorlevel 1 exit /b 1

echo.
echo === [4/4] Done ===
echo Your program is here:  %~dp0dist\TikTokLiveChat.exe
echo.
explorer "%~dp0dist"
pause
