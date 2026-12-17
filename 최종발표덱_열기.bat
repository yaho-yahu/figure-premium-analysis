@echo off
rem Final deck launcher: start local server (port 8765) if needed, then open the deck
cd /d "%~dp0"
netstat -ano | findstr ":8765" | findstr "LISTENING" >nul
if errorlevel 1 (
  start "deck-server" /min python -m http.server 8765 --directory site
  timeout /t 2 >nul
)
start "" "http://localhost:8765/final-deck/index.html"
