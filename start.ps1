# ✅ VERIFICATION & STARTUP SCRIPT
# Run this to check and start your Universal Log Analyzer

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Universal Log Analyzer - Startup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if in correct directory
$currentDir = Get-Location
if ($currentDir.Path -notlike "*Log-Analyzer*") {
    Write-Host "⚠️  Not in Log-Analyzer directory" -ForegroundColor Yellow
    Write-Host "   Changing to project directory..." -ForegroundColor Gray
    cd C:\Users\abhijith\Documents\Github-Projects\Log-Analyzer
}

Write-Host "📂 Project Directory: $((Get-Location).Path)" -ForegroundColor Green
Write-Host ""

# Check Python
Write-Host "[1/6] Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "  ✓ Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Python not found" -ForegroundColor Red
    exit 1
}

# Check Virtual Environment
Write-Host "[2/6] Checking Virtual Environment..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "  ✓ Virtual environment exists" -ForegroundColor Green
    
    # Activate it
    Write-Host "  → Activating virtual environment..." -ForegroundColor Gray
    & ".\venv\Scripts\Activate.ps1"
} else {
    Write-Host "  ⚠️  Virtual environment not found" -ForegroundColor Yellow
    Write-Host "  → Creating virtual environment..." -ForegroundColor Gray
    python -m venv venv
    & ".\venv\Scripts\Activate.ps1"
}

# Check Dependencies
Write-Host "[3/6] Checking Dependencies..." -ForegroundColor Yellow
$requiredPackages = @("Flask", "pandas", "plotly", "reportlab", "elasticsearch")
$missing = @()

foreach ($package in $requiredPackages) {
    $installed = pip list 2>&1 | Select-String $package
    if ($installed) {
        Write-Host "  ✓ $package installed" -ForegroundColor Green
    } else {
        Write-Host "  ✗ $package missing" -ForegroundColor Red
        $missing += $package
    }
}

if ($missing.Count -gt 0) {
    Write-Host ""
    Write-Host "  → Installing missing dependencies..." -ForegroundColor Yellow
    pip install -r requirements.txt --quiet
    Write-Host "  ✓ Dependencies installed" -ForegroundColor Green
}

# Check Database
Write-Host "[4/6] Checking Database..." -ForegroundColor Yellow
if (Test-Path "instance\logs.db") {
    Write-Host "  ✓ Database exists" -ForegroundColor Green
} else {
    Write-Host "  ⚠️  Database not found, creating..." -ForegroundColor Yellow
    New-Item -ItemType Directory -Force -Path instance | Out-Null
    $dbCmd = "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
    python -c $dbCmd
    Write-Host "  ✓ Database created" -ForegroundColor Green
}

# Check Sample Logs
Write-Host "[5/6] Checking Sample Logs..." -ForegroundColor Yellow
$sampleLogs = Get-ChildItem "app\static\sample_logs\*.log" -ErrorAction SilentlyContinue
if ($sampleLogs) {
    Write-Host "  ✓ $($sampleLogs.Count) sample log files found" -ForegroundColor Green
    foreach ($log in $sampleLogs) {
        Write-Host "    - $($log.Name)" -ForegroundColor Gray
    }
} else {
    Write-Host "  ⚠️  No sample logs found" -ForegroundColor Yellow
}

# Check if port 5000 is free
Write-Host "[6/6] Checking Port 5000..." -ForegroundColor Yellow
$portCheck = netstat -ano | Select-String ":5000.*LISTENING"
if ($portCheck) {
    Write-Host "  ⚠️  Port 5000 already in use" -ForegroundColor Yellow
    Write-Host "  → Application may already be running" -ForegroundColor Gray
    Write-Host "  → Or try port 5001 instead" -ForegroundColor Gray
} else {
    Write-Host "  ✓ Port 5000 is available" -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  ✅ Verification Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# Ask to start application
Write-Host "Ready to start the application?" -ForegroundColor Cyan
Write-Host ""
Write-Host "Choose an option:" -ForegroundColor Yellow
Write-Host "  [1] Start Standalone App (Simple - Recommended)" -ForegroundColor White
Write-Host "  [2] Start with Docker (ELK Stack - Advanced)" -ForegroundColor White
Write-Host "  [3] Just verify, don't start" -ForegroundColor White
Write-Host "  [Q] Quit" -ForegroundColor White
Write-Host ""

$choice = Read-Host "Enter choice (1-3 or Q)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "🚀 Starting Universal Log Analyzer..." -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Application will start at: http://localhost:5000" -ForegroundColor Green
        Write-Host "Press CTRL+C to stop the server" -ForegroundColor Yellow
        Write-Host ""
        Start-Sleep -Seconds 2
        python run.py
    }
    "2" {
        Write-Host ""
        Write-Host "🐳 Starting Docker ELK Stack..." -ForegroundColor Cyan
        Write-Host ""
        
        # Check Docker
        try {
            docker --version | Out-Null
            Write-Host "  ✓ Docker found" -ForegroundColor Green
            
            if (Test-Path "deploy-elk.ps1") {
                .\deploy-elk.ps1
            } else {
                Write-Host "  ⚠️  deploy-elk.ps1 not found" -ForegroundColor Yellow
                Write-Host "  Running manually..." -ForegroundColor Gray
                docker-compose up -d
            }
        } catch {
            Write-Host "  ✗ Docker not found or not running" -ForegroundColor Red
            Write-Host "  Please install Docker Desktop" -ForegroundColor Yellow
        }
    }
    "3" {
        Write-Host ""
        Write-Host "✓ Verification complete. Ready when you are!" -ForegroundColor Green
        Write-Host ""
        Write-Host "To start manually:" -ForegroundColor Cyan
        Write-Host "  python run.py" -ForegroundColor White
        Write-Host ""
    }
    default {
        Write-Host ""
        Write-Host "Exiting. Run this script again when ready!" -ForegroundColor Gray
        Write-Host ""
    }
}
