@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto :install
where py >nul 2>&1
if not errorlevel 1 (
    py -3 -m venv .venv
    goto :install
)
where python >nul 2>&1
if not errorlevel 1 (
    python -m venv .venv
    goto :install
)
echo Python 3.10+ Windows kurulumu bulunamadi.
exit /b 1
:install
if not exist ".venv\Scripts\python.exe" exit /b 1
echo Word PDF PNG ve Windows derleme yazilim bilesenleri kuruluyor.
".venv\Scripts\python.exe" -m pip install -r requirements-extra.txt
if errorlevel 1 exit /b 1
echo Kurulum tamam. BASLAT.cmd ile programi acin.
endlocal
