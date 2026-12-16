@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
title Basalt Deck (Window)

rem Basalt Deck 窗口版：确保后端在跑，然后用 Edge/Chrome 的“应用模式”打开一个独立窗口。
rem 与网页版共用同一个后端(127.0.0.1:8765)，可以同时打开；窗口版使用独立配置目录 data\app-profile。

set "PY="
set "PYW="

if exist "D:/Basalt/.venv/Scripts/python.exe" (
  set "PY=D:/Basalt/.venv/Scripts/python.exe"
  set "PYW=D:/Basalt/.venv/Scripts/pythonw.exe"
  goto :found
)
where py >nul 2>nul
if not errorlevel 1 (
  for /f "delims=" %%i in ('py -3 -c "import sys;print(sys.executable)" 2^>nul') do set "PY=%%i"
  if defined PY goto :found
)
where python >nul 2>nul
if not errorlevel 1 (
  for /f "delims=" %%i in ('python -c "import sys;print(sys.executable)" 2^>nul') do set "PY=%%i"
  if defined PY goto :found
)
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
echo.
pause
exit /b 1

:found
if not defined PYW set "PYW=%PY%"
for %%i in ("%PY%") do if exist "%%~dpi\pythonw.exe" set "PYW=%%~dpi\pythonw.exe"

rem 后端已经在运行就不重复启动
"%PY%" -c "import urllib.request,sys;sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8765/api/ping',timeout=1).status==200 else 1)" >nul 2>nul
if not errorlevel 1 goto :open_window

rem 后台启动后端（不弹控制台、不自动打开浏览器标签页）
start "" "%PYW%" "%~dp0server.py" --port 8765 --no-browser

set /a TRIES=0
:wait_backend
set /a TRIES+=1
"%PY%" -c "import urllib.request,sys;sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8765/api/ping',timeout=1).status==200 else 1)" >nul 2>nul
if not errorlevel 1 goto :open_window
if %TRIES% GEQ 25 goto :backend_failed
ping -n 2 127.0.0.1 >nul
goto :wait_backend

:backend_failed
echo.
echo  [Basalt Deck] 后端 20 秒内没有启动成功，请运行 Debug-BasaltDeck.cmd 查看原因。
echo.
pause
exit /b 1

:open_window
set "PROFILE=%~dp0data\app-profile"
if not exist "%PROFILE%" mkdir "%PROFILE%"
set "URL=http://127.0.0.1:8765/"
rem 精简参数：不加载扩展/同步/后台联网，独立配置只占 ~580MB（不加这些 Edge 会加载内置扩展，涨到 ~2GB）
set "SLIM=--no-first-run --no-default-browser-check --disable-background-mode --disable-extensions --disable-component-extensions-with-background-pages --disable-sync --disable-background-networking --disable-component-update --disable-default-apps --no-service-autorun --hide-crash-restore-bubble"

set "BROWSER="
for %%b in (
  "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"
  "%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"
  "%LOCALAPPDATA%\Microsoft\Edge\Application\msedge.exe"
  "%ProgramFiles%\Google\Chrome\Application\chrome.exe"
  "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
  "%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"
) do (
  if not defined BROWSER if exist "%%~b" set "BROWSER=%%~b"
)

if not defined BROWSER (
  echo  [Basalt Deck] 没找到 Edge 或 Chrome，改用默认浏览器打开。
  start "" "%URL%"
  exit /b 0
)

start "" "%BROWSER%" --app=%URL% --user-data-dir="%PROFILE%" --window-size=1420,940 %SLIM%
exit /b 0
