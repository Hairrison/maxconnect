@echo off
REM Gera dist\MaxConnect.exe localmente (requer Python 3.10+ no PATH).
cd /d "%~dp0"
if not exist .venv-build (
  python -m venv .venv-build || (echo Instale o Python 3.10+ em python.org & pause & exit /b 1)
)
.venv-build\Scripts\python -m pip install --upgrade pip >nul
.venv-build\Scripts\pip install -r requirements.txt pyinstaller || (pause & exit /b 1)
.venv-build\Scripts\pyinstaller --noconfirm --clean packaging\maxconnect.spec || (pause & exit /b 1)
echo.
echo Pronto: dist\MaxConnect.exe
pause
