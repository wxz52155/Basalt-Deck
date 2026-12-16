@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
title Basalt Deck - Build EXE

set "PY="
if exist "desktop\runtime\Scripts\python.exe" set "PY=desktop\runtime\Scripts\python.exe"
if not defined PY (
  where python >nul 2>nul
  if not errorlevel 1 set "PY=python"
)
if not defined PY (
  echo  [build] 没有找到 Python，请先安装 Python 3.11+ 或运行 Setup-Desktop-Runtime.cmd
  pause
  exit /b 1
)

"%PY%" build_exe.py %*
if errorlevel 1 (
  echo.
  echo  [build] 打包失败，请查看上面的日志。
  pause
  exit /b 1
)
echo.
echo  [build] 打包完成，exe 位于 dist\BasaltDeck.exe
pause
exit /b 0
