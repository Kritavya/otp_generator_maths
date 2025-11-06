@echo off
REM ============================================
REM Run All Script for Recurrence-Based OTP System
REM Starts all three components simultaneously
REM ============================================

echo.
echo ====================================================
echo    Starting Recurrence-Based OTP System
echo ====================================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found!
    echo Please run setup.bat first to install dependencies.
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

echo [*] Starting FastAPI Backend Server...
start "OTP Backend Server" cmd /k "venv\Scripts\activate.bat && python -m uvicorn fastapi_server:app --reload --host 0.0.0.0 --port 8000"

REM Wait for backend to start
timeout /t 3 /nobreak > nul

echo [*] Starting OTP Generator (Streamlit)...
start "OTP Generator" cmd /k "venv\Scripts\activate.bat && streamlit run streamlit_generator.py --server.port 8501 --server.enableCORS false --browser.gatherUsageStats false"

REM Wait before starting verifier
timeout /t 2 /nobreak > nul

echo [*] Starting OTP Verifier (Streamlit)...
start "OTP Verifier" cmd /k "venv\Scripts\activate.bat && streamlit run streamlit_verifier.py --server.port 8502 --server.enableCORS false --browser.gatherUsageStats false"

echo.
echo ====================================================
echo              All Services Started!
echo ====================================================
echo.
echo Running services:
echo   - Backend API:     http://localhost:8000
echo   - OTP Generator:   http://localhost:8501
echo   - OTP Verifier:    http://localhost:8502
echo.
echo API Documentation: http://localhost:8000/docs
echo.
echo Press any key to close this window (services will continue running)
echo To stop services, close the individual terminal windows
echo ====================================================
pause
