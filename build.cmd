@echo off
setlocal
cd /d "%~dp0"
if not exist ".buildenv\Scripts\python.exe" (
  py -3.13 -m venv .buildenv || goto fail
)
set "PY=.buildenv\Scripts\python.exe"
"%PY%" -m pip install -r requirements-build.txt || goto fail
"%PY%" test_game.py || goto fail
"%PY%" -m PyInstaller --clean --noconfirm --onefile --windowed --name NumpadMelody --icon NumpadMelody.ico --add-data "NumpadMelody.ico:." --add-data "online.json:." --add-data "codes.txt:." --add-data "flags:flags" --add-data "FLAGS-LICENSE.txt:." NumpadMelody.pyw || goto fail
echo Ready: %CD%\dist\NumpadMelody.exe
if not defined CI pause
exit /b 0
:fail
echo Build failed. See the error above.
if not defined CI pause
exit /b 1
