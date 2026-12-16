@echo off
setlocal
cd /d "%~dp0"
set "PYW=%~dp0desktop\runtime\Scripts\pythonw.exe"
if not exist "%PYW%" goto missing
start "" "%PYW%" "%~dp0desktop\deck_app.py"
exit /b 0

:missing
echo.
echo  [Basalt Deck] 还没有安装桌面版运行环境：
echo    %PYW%
echo.
echo  请先运行 Setup-Desktop-Runtime.cmd（需要联网，约 190 MB），
echo  或改用 Start-BasaltDeck.cmd（网页版）/ BasaltDeck-Window.vbs（应用窗口版）。
echo.
pause
exit /b 1
