@echo off
echo Installing dependencies...
pip install -r requirements.txt

echo Starting Face Authentication System...
python main.py
pause
