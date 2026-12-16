@echo off
chcp 65001 >nul
where curl >nul 2>nul
if errorlevel 1 (
  echo 系统缺少 curl，无法自动通知退出。请在网页左下角点击「退出 Basalt Deck」。
  pause
  exit /b 1
)
curl -s -m 4 -X POST http://127.0.0.1:8765/api/shutdown >nul 2>nul
if errorlevel 1 (
  echo Basalt Deck 没有在运行（或已经退出）。
) else (
  echo 已通知 Basalt Deck 退出，由它启动的 Basalt 引擎也会一起停止、释放显存与内存。
)
timeout /t 2 >nul
exit /b 0
