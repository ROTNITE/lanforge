@echo off
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
 echo Node.js 20+ is required on the host. Install Node.js LTS and run again.
 pause
 exit /b 1
)
start "LANFORGE" /b cmd /c "timeout /t 2 /nobreak >nul & start http://localhost:4173"
node server.js
pause
