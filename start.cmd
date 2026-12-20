@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo [1/4] checking python...
where python >nul 2>nul
if errorlevel 1 (
  echo   Python 3 not found. Install from https://www.python.org/downloads/ then rerun.
  pause & exit /b 1
)

echo [2/4] checking websocket-client...
python -c "import websocket" 2>nul
if errorlevel 1 (
  echo   installing websocket-client...
  python -m pip install websocket-client
)

echo [3/4] enabling Edge remote debugging policy (HKCU, reversible)...
reg add "HKCU\Software\Policies\Microsoft\Edge" /v RemoteDebuggingAllowed /t REG_DWORD /d 1 /f >nul

echo [4/4] launching Edge with --remote-debugging-port=9222 ...
start "" "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe" --remote-debugging-port=9222 --restore-last-session
if not exist "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe" (
  start "" "%ProgramFiles%\Microsoft\Edge\Application\msedge.exe" --remote-debugging-port=9222 --restore-last-session
)

echo.
echo Done. Next:
echo   1) In the opened Edge window, log in to your course platform and open the exam list tab.
echo   2) Copy config.example.json to config.json and fill in courseId/classId/cpi (from the exam URL).
echo   3) Run:  python scripts\cdp.py list     (to check the debugging port works)
echo   4) Read README.md for the full 5-step flow.
echo.
pause
