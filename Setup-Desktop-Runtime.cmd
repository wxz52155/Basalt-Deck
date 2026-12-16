@echo off
setlocal
cd /d "%~dp0"
set "RT=%~dp0desktop\runtime"
set "PY=%RT%\Scripts\python.exe"

if exist "%PY%" goto done

echo 正在为原生桌面版准备独立的 Python 运行环境（约 190 MB，只需一次）...
where uv >nul 2>nul
if errorlevel 1 goto use_venv
uv venv "%RT%" --python 3.12
if not exist "%PY%" goto use_venv
uv pip install --python "%PY%" "pyside6-essentials==6.8.*"
if errorlevel 1 goto fail
goto done

:use_venv
where py >nul 2>nul
if errorlevel 1 goto use_python
py -3.12 -m venv "%RT%"
if not exist "%PY%" goto use_python
goto pip_install

:use_python
python -m venv "%RT%"
if not exist "%PY%" goto fail

:pip_install
"%PY%" -m pip install --upgrade pip
"%PY%" -m pip install "pyside6-essentials==6.8.*"
if errorlevel 1 goto fail
goto done

:done
echo.
echo  桌面版运行环境已就绪，双击 BasaltDeck-Desktop.vbs 启动 Basalt Deck 桌面版。
echo.
pause
exit /b 0

:fail
echo.
echo  安装失败：请检查网络连接，并确认本机有 Python 3.12（或安装 uv）。
echo  也可以继续使用网页版 Start-BasaltDeck.cmd 和窗口版 BasaltDeck-Window.vbs。
echo.
pause
exit /b 1
