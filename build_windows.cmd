@echo off
setlocal
set "ROOT=%~dp0"
pushd "%ROOT%"

if exist ".venv\Scripts\python.exe" (
    set "PYTHON=%ROOT%.venv\Scripts\python.exe"
) else (
    set "PYTHON=python"
)

if not defined UPX_DIR set "UPX_DIR=%ROOT%.tools\upx-5.3.1-win64"
if not exist "%UPX_DIR%\upx.exe" goto missing_upx

if not defined DIST_DIR set "DIST_DIR=%ROOT%dist"
set "PYINSTALLER_CONFIG_DIR=%ROOT%build\pyinstaller_config"

"%UPX_DIR%\upx.exe" -V >nul 2>nul
if errorlevel 1 goto missing_upx

"%PYTHON%" -c "import PyInstaller" >nul 2>nul
if errorlevel 1 goto missing_pyinstaller

"%PYTHON%" -m PyInstaller --noconfirm --clean --upx-dir "%UPX_DIR%" --distpath "%DIST_DIR%" --workpath "%ROOT%build\pyinstaller" "%ROOT%packaging\MeshtasticSDRDecoder.spec"
if errorlevel 1 goto build_failed

echo Build ready: "%DIST_DIR%\MeshtasticSDRDecoder\MeshtasticSDRDecoder.exe"
popd
exit /b 0

:missing_pyinstaller
echo PyInstaller is missing. Install build dependencies with: "%PYTHON%" -m pip install -r requirements-build.txt
popd
exit /b 1

:missing_upx
echo UPX 5.3.1 is required. Extract upx-5.3.1-win64.zip to "%ROOT%.tools\upx-5.3.1-win64" or set UPX_DIR to its folder.
popd
exit /b 1

:build_failed
echo PyInstaller failed.
popd
exit /b 1
