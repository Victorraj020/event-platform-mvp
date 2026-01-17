@echo off
echo Starting Event Platform MVP...
echo Open http://localhost:8000 in your browser once it starts.
echo.
pip install -r requirements.txt
python -m uvicorn gateway.main:app --reload --host 0.0.0.0 --port 8000
pause
