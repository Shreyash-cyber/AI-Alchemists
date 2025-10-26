@echo off
echo ========================================
echo AI Alchemist MSP Security Co-Pilot
echo Full Stack AI-Powered Security Platform
echo ========================================
echo.

echo [1/6] Checking environment...
if not exist "backend\app\.env" (
    echo Creating .env file from template...
    copy "backend\app\.env.example" "backend\app\.env"
    echo.
    echo IMPORTANT: Please edit backend\app\.env with your API keys:
    echo - OpenAI API Key for AI reports
    echo - Anthropic API Key for structured responses  
    echo - Google API Key for traffic generation
    echo - Redis URL for caching
    echo - AWS credentials for report storage
    echo - Resend API Key for email notifications
    echo.
    pause
)

echo [2/6] Installing backend dependencies...
cd backend
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Failed to install backend dependencies
    pause
    exit /b 1
)

echo.
echo [3/6] Installing frontend dependencies...
cd ..\frontend
call npm install
if %errorlevel% neq 0 (
    echo Failed to install frontend dependencies
    pause
    exit /b 1
)

echo.
echo [4/6] Starting backend server with AI services...
cd ..\backend\app
start "AI Alchemist Backend" cmd /k "echo Starting AI-powered backend... && python main.py"

echo.
echo [5/6] Waiting for backend to initialize...
timeout /t 8 /nobreak > nul

echo [6/6] Starting frontend dashboard...
cd ..\..\frontend
start "AI Alchemist Frontend" cmd /k "echo Starting React dashboard... && npm run dev"

echo.
echo ========================================
echo AI Alchemist is starting up!
echo ========================================
echo.
echo Backend API: http://localhost:8000
echo Frontend Dashboard: http://localhost:5173
echo API Documentation: http://localhost:8000/docs
echo.
echo Features Available:
echo - AI-powered security reports
echo - Real-time threat analysis
echo - Automated playbook suggestions
echo - Intelligent traffic simulation
echo - Email notifications
echo - Cloud report storage
echo.
echo Demo Login: demo_user / demo_pass
echo.
echo Press any key to exit...
pause > nul