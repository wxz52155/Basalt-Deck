@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
title Basalt Deck (debug)

set "PY="
if exist "D:/Basalt/.venv/Scripts/python.exe" set "PY=D:/Basalt/.venv/Scripts/python.exe"
if not defined PY (
  where py >nul 2>nul
  if not errorlevel 1 for /f "delims=" %%i in ('py -3 -c "import sys;print(sys.executable)" 2^>nul') do set "PY=%%i"
)
if not defined PY (
  where python >nul 2>nul
  if not errorlevel 1 for /f "delims=" %%i in ('python -c "import sys;print(sys.executable)" 2^>nul') do set "PY=%%i"
)
if not defined PY (
  echo 没有找到 Python 3.11+，请先安装 Python。
  pause
  exit /b 1
)
echo 以调试模式启动（关闭本窗口或按 Ctrl+C 即退出 Basalt Deck）。
echo 浏览器会自动打开 http://127.0.0.1:8765/ ，下面的输出可用于排查问题。
echo.
"%PY%" "%~dp0server.py" --port 8765
echo.
echo Basalt Deck 已退出（退出码 %ERRORLEVEL%）。
pause
