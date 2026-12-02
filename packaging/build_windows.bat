@echo off
REM Gera dist\Temoprix.exe no Windows (requer Python 3.12 instalado).
cd /d "%~dp0\.."
python -m venv .venv || goto :error
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt pyinstaller || goto :error
pyinstaller packaging\temoprix.spec --noconfirm --clean || goto :error
echo.
echo Pronto! O executavel esta em dist\Temoprix.exe
goto :eof
:error
echo Falhou com o erro %errorlevel%.
exit /b %errorlevel%
