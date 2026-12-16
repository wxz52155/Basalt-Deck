@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
title Basalt Deck

set "PY="
set "PYW="

rem 1) Basalt 自带的 Python 环境（D:/Basalt/.venv）
if exist "D:/Basalt/.venv/Scripts/python.exe" (
  set "PY=D:/Basalt/.venv/Scripts/python.exe"
  set "PYW=D:/Basalt/.venv/Scripts/pythonw.exe"
  goto :found
)

rem 2) py 启动器
where py >nul 2>nul
if not errorlevel 1 (
  for /f "delims=" %%i in ('py -3 -c "import sys;print(sys.executable)" 2^>nul') do set "PY=%%i"
  if defined PY goto :found
)

rem 3) PATH 里的 python
where python >nul 2>nul
if not errorlevel 1 (
  for /f "delims=" %%i in ('python -c "import sys;print(sys.executable)" 2^>nul') do set "PY=%%i"
  if defined PY goto :found
)

rem 4) 常见安装位置
for %%d in ("%LOCALAPPDATA%\Programs\Python\Python313" "%LOCALAPPDATA%\Programs\Python\Python312" "%LOCALAPPDATA%\Programs\Python\Python311" "C:/Python313" "C:/Python312" "C:/Python311") do (
  if exist "%%~d\python.exe" (
    set "PY=%%~d\python.exe"
    set "PYW=%%~d\pythonw.exe"
    goto :found
  )
)

echo.
echo  [Basalt Deck] 没有找到 Python 3.11 或更高版本。
echo  请安装 Python：https://www.python.org/downloads/ （安装时勾选 Add python.exe to PATH）
echo  或者确认 D:/Basalt/.venv/Scripts/python.exe 存在后重试。
echo.
pause
exit /b 1

:found
if not defined PYW set "PYW=%PY%"
for %%i in ("%PY%") do if exist "%%~dpi\pythonw.exe" set "PYW=%%~dpi\pythonw.exe"
start "" "%PYW%" "%~dp0server.py" --port 8765
exit /b 0
