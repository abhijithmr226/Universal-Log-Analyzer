# Quick Start Script for ELK Stack Deployment

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Universal Log Analyzer - ELK Deployment" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Docker
Write-Host "[1/5] Checking Docker..." -ForegroundColor Yellow
try {
    $dockerVersion = docker --version
    Write-Host "  ✓ Docker found: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Docker not found. Please install Docker Desktop." -ForegroundColor Red
    exit 1
}

# Check Docker Compose
Write-Host "[2/5] Checking Docker Compose..." -ForegroundColor Yellow
try {
    $composeVersion = docker-compose --version
    Write-Host "  ✓ Docker Compose found: $composeVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Docker Compose not found." -ForegroundColor Red
    exit 1
}

# Build application image
Write-Host "[3/5] Building Log Analyzer image..." -ForegroundColor Yellow
docker build -t log-analyzer:latest .
if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ Image built successfully" -ForegroundColor Green
} else {
    Write-Host "  ✗ Build failed" -ForegroundColor Red
    exit 1
}

# Start services
Write-Host "[4/5] Starting ELK Stack and Log Analyzer..." -ForegroundColor Yellow
docker-compose up -d
if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ Services started" -ForegroundColor Green
} else {
    Write-Host "  ✗ Failed to start services" -ForegroundColor Red
    exit 1
}

# Wait for services to be ready
Write-Host "[5/5] Waiting for services to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 30

# Check service status
Write-Host ""
Write-Host "Service Status:" -ForegroundColor Cyan
docker-compose ps

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "✓ Deployment Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Access your services:" -ForegroundColor Cyan
Write-Host "  • Log Analyzer:   http://localhost:8080" -ForegroundColor White
Write-Host "  • Elasticsearch:  http://localhost:9200" -ForegroundColor White
Write-Host "  • Kibana:         http://localhost:5601" -ForegroundColor White
Write-Host ""
Write-Host "View logs: docker-compose logs -f log-analyzer-app" -ForegroundColor Gray
Write-Host "Stop all:  docker-compose down" -ForegroundColor Gray
Write-Host ""
