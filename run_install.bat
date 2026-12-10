@echo off
setlocal EnableExtensions
title LiteOS Setup

:loading
cls
echo ==========================================
echo            LiteOS Setup Loader
echo ==========================================
echo.
echo [..] Preparing setup...
timeout /t 1 /nobreak >nul
cls
echo ==========================================
echo            LiteOS Setup Loader
echo ==========================================
echo.
echo [####------] Loading modules...
timeout /t 1 /nobreak >nul
cls
echo ==========================================
echo            LiteOS Setup Loader
echo ==========================================
echo.
echo [########--] Checking Python...
timeout /t 1 /nobreak >nul

where python >nul 2>nul
if errorlevel 1 (
  cls
  echo Python was not found in PATH.
  echo Install Python 3 and try again.
  echo.
  pause
  exit /b 1
)

:menu
cls
echo ==========================================
echo              LiteOS Setup Menu
echo ==========================================
echo.
echo   1. Install all packs
echo   2. Install all packs and start LiteOS
echo   3. Start LiteOS
echo   4. Exit
echo.
set /p choice=Select an option: 

if "%choice%"=="1" goto install
if "%choice%"=="2" goto install_run
if "%choice%"=="3" goto run
if "%choice%"=="4" goto end

echo Invalid option.
timeout /t 1 /nobreak >nul
goto menu

:install
cls
echo ==========================================
echo          Installing LiteOS Packs
echo ==========================================
echo.
echo Installing required packages...
echo.
python -m pip install --upgrade pip
python -m pip install pygame pyserial
echo.
echo Done installing packs.
echo.
pause
goto menu

:install_run
cls
echo ==========================================
echo          Installing LiteOS Packs
echo ==========================================
echo.
echo Installing required packages...
echo.
python -m pip install --upgrade pip
python -m pip install pygame pyserial
echo.
echo Done installing packs.
echo Starting LiteOS...
timeout /t 1 /nobreak >nul
goto run

:run
cls
echo ==========================================
echo              Starting LiteOS
echo ==========================================
echo.
python lite.py
echo.
pause
goto menu

:end
cls
echo Goodbye.
endlocal
