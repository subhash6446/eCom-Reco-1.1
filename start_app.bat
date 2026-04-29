@echo off
set APP_ENV=LIVE

echo Starting eCom Reco App (FastAPI Backend) in %APP_ENV% mode...
echo Please ensure 'pip install fastapi uvicorn hdbcli' is run once.
echo Server running at http://localhost:8001
start "" cmd /c "timeout /t 3 & start http://localhost:8001"
py -m uvicorn app.main:app --reload --port 8001
pause
