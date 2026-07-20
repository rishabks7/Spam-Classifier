@echo off
title SpamShield AI — Backend Server
color 0B

echo.
echo  ============================================
echo   SpamShield AI - Starting Backend Server
echo   API will run at: http://localhost:5000
echo  ============================================
echo.
echo  NOTE: Only Flask and flask-cors are required.
echo  Pure Python Naive Bayes - no scikit-learn needed!
echo.
echo  Installing flask-cors if not present...
pip install flask-cors --quiet

echo.
echo  Starting server...
echo  Press CTRL+C to stop.
echo.

python app.py

echo.
echo  Server stopped.
pause
