@echo off
setlocal
set "ROOT=%~dp0"
pushd "%ROOT%"

if exist ".venv\Scripts\python.exe" (
    set "PYTHON=%ROOT%.venv\Scripts\python.exe"
) else (
    set "PYTHON=python"
)

"%PYTHON%" -c "import PyInstaller" >nul 2>nul
if errorlevel 1 goto missing_pyinstaller

"%PYTHON%" -m PyInstaller --noconfirm --clean --distpath "%ROOT%dist" --workpath "%ROOT%build\pyinstaller" "%ROOT%packaging\MeshtasticSDRDecoder.spec"
if errorlevel 1 goto build_failed

echo Build ready: "%ROOT%dist\MeshtasticSDRDecoder\MeshtasticSDRDecoder.exe"
popd
exit /b 0

:missing_pyinstaller
echo PyInstaller is missing. Install build dependencies with: "%PYTHON%" -m pip install -r requirements-build.txt
popd
exit /b 1

:build_failed
echo PyInstaller failed.
popd
exit /b 1
