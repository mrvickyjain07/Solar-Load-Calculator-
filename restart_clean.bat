@echo off
echo Clearing Python bytecode cache...
cd /d "e:\AI Internship Task\solar-load-calculator"

:: Copy logo from parent folder
if exist "..\logo.png" (
    copy /y "..\logo.png" "logo.png" >nul
    echo Logo copied.
)

:: Delete all __pycache__ folders recursively
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"

:: Delete all .pyc files recursively
del /s /q *.pyc 2>nul

echo Done. Cache cleared.
echo.
echo Starting Solar Load Calculator...
echo.

call run_app.bat
