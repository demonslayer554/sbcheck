@echo off
echo ========================================
echo   StudyBuddyBot Launcher
echo ========================================
echo.

REM Activate virtual environment if it exists
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo Warning: Virtual environment not found!
    echo Run: python -m venv venv
    echo.
)

REM Check if .env exists
if not exist ".env" (
    echo Error: .env file not found!
    echo Please copy .env.example to .env and configure it.
    pause
    exit /b 1
)

REM Run the bot
echo Starting StudyBuddyBot...
echo.
python bot.py

pause
