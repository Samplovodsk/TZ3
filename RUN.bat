@echo off
echo Creating database...
python create_db.py

echo.
echo Starting server...
echo Open browser: http://localhost:5000
python server.py

