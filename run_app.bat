@echo off
title Solar Load Calculator
echo.
echo  ===================================================
echo   Solar Load Calculator - Starting...
echo  ===================================================
echo.
cd /d "E:\AI Internship Task\solar-load-calculator"
C:\Users\vj937\AppData\Local\Python\bin\python3.exe -m streamlit run main.py --server.port 8501 --browser.gatherUsageStats false
pause
