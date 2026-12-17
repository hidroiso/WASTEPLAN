@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" call KURULUM.cmd
if errorlevel 1 goto :fail
".venv\Scripts\python.exe" -m pip install -r requirements-extra.txt
if errorlevel 1 goto :fail
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --onefile --windowed --name "NETEN_WASTEPLAN_PRO" --icon "assets\neten.ico" --paths vendor --collect-all openpyxl --collect-all xlrd --collect-all et_xmlfile --collect-all docx --collect-all reportlab --collect-all PIL --add-data "assets;assets" --add-data "belgeler;belgeler" --add-data "ornekler;ornekler" app.py
if errorlevel 1 goto :fail
echo Derleme tamamlandi: dist\NETEN_WASTEPLAN_PRO.exe
echo Windows 11 uzerinde acilis, dosya aktarimi ve rapor testleri yapilmalidir.
pause
exit /b 0
:fail
echo Derleme basarisiz. Yukaridaki hata mesajlarini kontrol edin.
pause
exit /b 1
