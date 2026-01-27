# Windows PowerShell launcher for World Engine Backend
# Bulletproof launcher with auto-detection and setup

param(
    [int]$Port = 0,  # 0 = auto-select available port
    [string]$BindHost = "127.0.0.1",
    [int]$Seed = 12345,
    [string]$Store = ".\nexus.db",
    [switch]$SkipDeps
)

Write-Host "🚀 World Engine Backend Launcher" -ForegroundColor Green
Write-Host "=================================" -ForegroundColor Yellow

# Check Python version (requires Python 3.12+)
$pythonVersion = python --version 2>&1
$pythonVersionNumber = if ($pythonVersion -match "Python (\d+)\.(\d+)") {
    [int]$matches[1] * 100 + [int]$matches[2]
} else { 0 }

Write-Host "🐍 Python Version: $pythonVersion" -ForegroundColor Cyan

if ($pythonVersionNumber -lt 312) {
    Write-Host "❌ Python 3.12+ required. Found: $pythonVersion" -ForegroundColor Red
    Write-Host "💡 Please install Python 3.12 or later" -ForegroundColor Yellow
    exit 1
}

$requirementsFile = "requirements.txt"

Write-Host "📋 Using requirements: $requirementsFile" -ForegroundColor Cyan

# Check if we're in a virtual environment
$inVenv = $env:VIRTUAL_ENV -or $env:CONDA_DEFAULT_ENV
if (-not $inVenv) {
    Write-Warning "⚠️  Not in a virtual environment. Creating one..."

    $venvName = "venv312"
    $pythonCmd = "py -3.12"

    if (-not (Test-Path $venvName)) {
        Write-Host "Creating virtual environment: $venvName" -ForegroundColor Blue
        & $pythonCmd -m venv $venvName
        if ($LASTEXITCODE -ne 0) {
            Write-Host "❌ Failed to create virtual environment" -ForegroundColor Red
            exit 1
        }
    }

    Write-Host "Activating virtual environment..." -ForegroundColor Blue
    & ".\$venvName\Scripts\Activate.ps1"
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to activate virtual environment" -ForegroundColor Red
        exit 1
    }
}

# Auto-select available port if not specified
if ($Port -eq 0) {
    Write-Host "🔍 Auto-selecting available port..." -ForegroundColor Blue
    for ($testPort = 8010; $testPort -le 8999; $testPort += 10) {
        $portCheck = netstat -ano | findstr ":$testPort"
        if (-not $portCheck) {
            $Port = $testPort
            break
        }
    }
    if ($Port -eq 0) {
        Write-Host "❌ No available ports found in range 8010-8999" -ForegroundColor Red
        exit 1
    }
    Write-Host "📡 Selected port: $Port" -ForegroundColor Green
}

# Check if port is in use
Write-Host "🔍 Checking if port $Port is available..." -ForegroundColor Blue
# Prefer Get-NetTCPConnection (newer Windows); fall back to netstat parsing for compatibility
$processId = $null
$portCheck = $null

try {
    $netConn = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction Stop
    if ($netConn) {
        $processId = $netConn.OwningProcess
    }
} catch {
    # Get-NetTCPConnection may not be available on older systems — fall back to netstat
    $portCheck = netstat -ano | findstr ":$Port"
    if ($portCheck) {
        $processId = ($portCheck -split '\s+')[-1]
    }
}

if ($processId) {
    Write-Warning "⚠️  Port $Port is already in use!"
    try {
        $proc = Get-Process -Id $processId -ErrorAction SilentlyContinue
        if ($proc) {
            Write-Host "Process details: $($proc.ProcessName) (Id=$($proc.Id))" -ForegroundColor Red
        } else {
            if ($portCheck) { Write-Host $portCheck -ForegroundColor Red }
            else { Write-Host "Process Id: $processId" -ForegroundColor Red }
        }
    } catch {
        if ($portCheck) { Write-Host $portCheck -ForegroundColor Red }
        else { Write-Host "Process Id: $processId" -ForegroundColor Red }
    }

    $kill = Read-Host "Kill the process using port $Port? (y/n)"
    if ($kill -match '^[yY]') {
        Write-Host "Stopping process $processId..." -ForegroundColor Yellow
        try {
            Stop-Process -Id $processId -Force -ErrorAction Stop
        } catch {
            # compatibility fallback
            taskkill /PID $processId /F 2>$null
        }
        Start-Sleep -Seconds 2
    } else {
        Write-Host "❌ Cannot proceed with port conflict" -ForegroundColor Red
        exit 1
    }
}

# Install/update dependencies if needed
if (-not $SkipDeps) {
    Write-Host "📦 Installing/updating dependencies..." -ForegroundColor Blue

    # Upgrade pip safely
    python -m pip install --upgrade pip setuptools wheel --quiet
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to upgrade pip" -ForegroundColor Red
        exit 1
    }

    # Install requirements
    pip install -r $requirementsFile --quiet
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to install requirements from $requirementsFile" -ForegroundColor Red
        exit 1
    }

    Write-Host "✅ Dependencies installed" -ForegroundColor Green
}

# Start the server
Write-Host "🌟 Starting World Engine Backend..." -ForegroundColor Green
Write-Host "Host: $BindHost" -ForegroundColor Cyan
Write-Host "Port: $Port" -ForegroundColor Cyan
Write-Host "Seed: $Seed" -ForegroundColor Cyan
Write-Host "Store: $Store" -ForegroundColor Cyan
Write-Host "" -ForegroundColor White

# Health check function
function Test-ServerReady {
    param([string]$url, [int]$timeout = 30)

    $startTime = Get-Date
    while (((Get-Date) - $startTime).TotalSeconds -lt $timeout) {
        try {
            $response = Invoke-WebRequest -Uri $url -Method GET -TimeoutSec 5
            if ($response.StatusCode -eq 200) {
                return $true
            }
        } catch {
            # Server not ready yet
        }
        Start-Sleep -Seconds 1
    }
    return $false
}

try {
    # Start server in background
    $serverJob = Start-Job -ScriptBlock {
        param($BindHost, $Port)
        python -m uvicorn app.main:app --host $BindHost --port $Port --reload
    } -ArgumentList $BindHost, $Port

    # Wait for server to be ready
    Write-Host "⏳ Waiting for server to start..." -ForegroundColor Blue
    $ready = Test-ServerReady -url "http://$BindHost`:$Port/health" -timeout 30

    if ($ready) {
        Write-Host "" -ForegroundColor White
        Write-Host "🎉 SERVER READY!" -ForegroundColor Green
        Write-Host "🌐 API: http://$BindHost`:$Port" -ForegroundColor Cyan
        Write-Host "📚 Docs: http://$BindHost`:$Port/docs" -ForegroundColor Cyan
        Write-Host "💚 Health: http://$BindHost`:$Port/health" -ForegroundColor Cyan
        Write-Host "" -ForegroundColor White
        Write-Host "🧪 Run smoke tests:" -ForegroundColor Yellow
        Write-Host "   .\smoke_test.ps1 -Port $Port" -ForegroundColor White
        Write-Host "   .\determinism_test.ps1 -Port $Port" -ForegroundColor White
        Write-Host "" -ForegroundColor White

        # Keep the job running
        Wait-Job $serverJob
    } else {
        Write-Host "❌ Server failed to start within 30 seconds" -ForegroundColor Red
        Stop-Job $serverJob -ErrorAction SilentlyContinue
        exit 1
    }
} catch {
    Write-Error "❌ Failed to start server: $_"
    Write-Host "💡 Troubleshooting tips:" -ForegroundColor Yellow
    Write-Host "1. Check if port $Port is still available" -ForegroundColor White
    Write-Host "2. Try a different port: .\run_win.ps1 -Port 18010" -ForegroundColor White
    Write-Host "3. Check Python and pip installation" -ForegroundColor White
    Write-Host "4. Run: pip install -r $requirementsFile" -ForegroundColor White
    exit 1
}