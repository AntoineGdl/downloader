
@echo off
title Installation YouTube MP3 Downloader
color 0B

echo ==========================================
echo     YOUTUBE MP3 DOWNLOADER - INSTALLATION
echo ==========================================
echo.

cd /d "%~dp0"

echo [1/5] Verification de Python...

where python >nul 2>nul
if errorlevel 1 (
    echo Python est introuvable.
    echo Installez Python depuis https://www.python.org/
    pause
    exit /b 1
)

echo Python detecte !
echo.

echo [2/5] Installation des dependances...

python -m pip install --upgrade pip
python -m pip install --upgrade yt-dlp

if errorlevel 1 (
    echo Erreur pendant l'installation des dependances.
    pause
    exit /b 1
)

echo.
echo [3/5] Verification de FFmpeg...

where ffmpeg >nul 2>nul

if errorlevel 1 (
    echo FFmpeg est absent.
    echo Installez-le depuis :
    echo https://www.gyan.dev/ffmpeg/builds/
    echo.
    pause
    exit /b 1
)

echo FFmpeg detecte !
echo.

echo [4/5] Preparation du dossier Downloads...

if not exist "%USERPROFILE%\Downloads\YouTubeMP3" (
    mkdir "%USERPROFILE%\Downloads\YouTubeMP3"
)

echo.
echo [5/5] Installation terminee !
echo.

echo Lancement de l'application...

python youtube_mp3.py

pause
