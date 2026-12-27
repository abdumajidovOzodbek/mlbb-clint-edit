@echo off
title Video render
cd /d "%~dp0"
set "UV_CACHE_DIR=%CD%\tools\cache"
set "UV_PYTHON_INSTALL_DIR=%CD%\tools\python"
set "PYTHONUTF8=1"
echo.
echo  Step 1 of 3: getting the tools (about 1 GB, only the first time)
echo.
if not exist "tools\venv\Scripts\python.exe" tools\uv.exe venv --managed-python --python 3.13 tools\venv
if errorlevel 1 goto bad
tools\uv.exe pip install --python tools\venv\Scripts\python.exe bpy==5.3.1 opencv-python-headless==5.1.0.95 imageio-ffmpeg==0.8.2
if errorlevel 1 goto bad
tools\venv\Scripts\python.exe b\go.py
if errorlevel 1 goto bad
echo.
echo  FINISHED. Your video is UNDISPUTED_edit_v2.mp4 in this folder.
explorer /select,"%CD%\UNDISPUTED_edit_v2.mp4"
pause
exit /b 0
:bad
echo.
echo  Something went wrong. Please send a photo or copy of this window to Claude.
echo  You can also just start START.bat again: it continues where it stopped.
pause
exit /b 1
