@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" app.py
    goto :end
)
where py >nul 2>&1
if not errorlevel 1 (
    py -3 app.py
    goto :end
)
where python >nul 2>&1
if not errorlevel 1 (
    python app.py
    goto :end
)
echo Python 3.10 veya daha yeni bir Windows Python kurulumu gerekli.
echo Kurulumdan sonra KURULUM.cmd ve BASLAT.cmd dosyalarini calistirin.
pause
:end
if errorlevel 1 pause
endlocal
