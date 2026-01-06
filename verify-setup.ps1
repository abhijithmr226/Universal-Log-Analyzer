# Universal Log Analyzer - Setup & Verification Script
# Run this script to verify your installation and setup

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "Universal Log Analyzer - Setup Check" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

$errors = 0
$warnings = 0

# Check Python
Write-Host "[1/8] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    if ($pythonVersion -match "Python (\d+)\.(\d+)") {
        $major = [int]$matches[1]
        $minor = [int]$matches[2]
        if ($major -ge 3 -and $minor -ge 8) {
            Write-Host "  ✓ Python $pythonVersion found" -ForegroundColor Green
        } else {
            Write-Host "  ✗ Python 3.8+ required, found $pythonVersion" -ForegroundColor Red
            $errors++
        }
    }
} catch {
    Write-Host "  ✗ Python not found" -ForegroundColor Red
    $errors++
}

# Check pip
Write-Host "[2/8] Checking pip installation..." -ForegroundColor Yellow
try {
    $pipVersion = pip --version 2>&1
    Write-Host "  ✓ pip found: $pipVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ pip not found" -ForegroundColor Red
    $errors++
}

# Check virtual environment
Write-Host "[3/8] Checking virtual environment..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "  ✓ Virtual environment exists" -ForegroundColor Green
} else {
    Write-Host "  ⚠ Virtual environment not found" -ForegroundColor Yellow
    Write-Host "    Run: python -m venv venv" -ForegroundColor Gray
    $warnings++
}

# Check if venv is activated
Write-Host "[4/8] Checking if virtual environment is active..." -ForegroundColor Yellow
if ($env:VIRTUAL_ENV) {
    Write-Host "  ✓ Virtual environment is active" -ForegroundColor Green
} else {
    Write-Host "  ⚠ Virtual environment not activated" -ForegroundColor Yellow
    Write-Host "    Run: .\venv\Scripts\activate" -ForegroundColor Gray
    $warnings++
}

# Check project structure
Write-Host "[5/8] Verifying project structure..." -ForegroundColor Yellow
$requiredFiles = @(
    "run.py",
    "config.py",
    "requirements.txt",
    "README.md",
    "app\__init__.py",
    "app\routes.py",
    "app\analyzers.py",
    "app\models.py",
    "app\templates\base.html",
    "app\templates\index.html",
    "app\templates\upload.html",
    "app\templates\dashboard.html",
    "app\templates\export.html",
    "app\static\sample_logs\sample_syslog.log",
    "app\static\sample_logs\sample_usb.log",
    "app\static\sample_logs\sample_network.log"
)

$missingFiles = @()
foreach ($file in $requiredFiles) {
    if (-not (Test-Path $file)) {
        $missingFiles += $file
    }
}

if ($missingFiles.Count -eq 0) {
    Write-Host "  ✓ All project files present ($($requiredFiles.Count) files)" -ForegroundColor Green
} else {
    Write-Host "  ✗ Missing files:" -ForegroundColor Red
    foreach ($file in $missingFiles) {
        Write-Host "    - $file" -ForegroundColor Red
    }
    $errors++
}

# Check directories
Write-Host "[6/8] Checking required directories..." -ForegroundColor Yellow
$requiredDirs = @("uploads", "exports")
foreach ($dir in $requiredDirs) {
    if (Test-Path $dir) {
        Write-Host "  ✓ $dir/ directory exists" -ForegroundColor Green
    } else {
        Write-Host "  ⚠ Creating $dir/ directory..." -ForegroundColor Yellow
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "    ✓ Created" -ForegroundColor Green
    }
}

# Check dependencies (if venv is active)
Write-Host "[7/8] Checking Python dependencies..." -ForegroundColor Yellow
if ($env:VIRTUAL_ENV) {
    try {
        $installed = pip list 2>&1
        $required = @("Flask", "pandas", "plotly", "Flask-SQLAlchemy", "Flask-Login")
        $missing = @()
        
        foreach ($pkg in $required) {
            if ($installed -notmatch $pkg) {
                $missing += $pkg
            }
        }
        
        if ($missing.Count -eq 0) {
            Write-Host "  ✓ All required packages installed" -ForegroundColor Green
        } else {
            Write-Host "  ⚠ Missing packages: $($missing -join ', ')" -ForegroundColor Yellow
            Write-Host "    Run: pip install -r requirements.txt" -ForegroundColor Gray
            $warnings++
        }
    } catch {
        Write-Host "  ⚠ Could not verify packages" -ForegroundColor Yellow
        $warnings++
    }
} else {
    Write-Host "  ⚠ Skipped (activate virtual environment first)" -ForegroundColor Yellow
    $warnings++
}

# Check sample logs
Write-Host "[8/8] Verifying sample log files..." -ForegroundColor Yellow
$sampleLogs = @(
    "app\static\sample_logs\sample_syslog.log",
    "app\static\sample_logs\sample_usb.log",
    "app\static\sample_logs\sample_network.log"
)

$validSamples = 0
foreach ($log in $sampleLogs) {
    if (Test-Path $log) {
        $size = (Get-Item $log).Length
        if ($size -gt 100) {
            $validSamples++
        }
    }
}

if ($validSamples -eq $sampleLogs.Count) {
    Write-Host "  ✓ All sample logs present and valid" -ForegroundColor Green
} else {
    Write-Host "  ⚠ Some sample logs missing or empty" -ForegroundColor Yellow
    $warnings++
}

# Summary
Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "Setup Check Complete" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan

if ($errors -eq 0 -and $warnings -eq 0) {
    Write-Host "✓ All checks passed! Ready to run." -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Cyan
    Write-Host "  1. Activate virtual environment: .\venv\Scripts\activate" -ForegroundColor White
    Write-Host "  2. Run the application: python run.py" -ForegroundColor White
    Write-Host "  3. Open browser: http://localhost:5000" -ForegroundColor White
} elseif ($errors -eq 0) {
    Write-Host "⚠ Setup incomplete ($warnings warnings)" -ForegroundColor Yellow
    Write-Host "  Please review warnings above" -ForegroundColor Yellow
} else {
    Write-Host "✗ Setup has errors ($errors errors, $warnings warnings)" -ForegroundColor Red
    Write-Host "  Please fix errors above before running" -ForegroundColor Red
}

Write-Host ""
Write-Host "For help, see README.md or QUICKSTART.md" -ForegroundColor Gray
