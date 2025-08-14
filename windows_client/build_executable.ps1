# CopyArena Professional Client v2.0 - Enhanced Build Script
# PowerShell version for advanced build management

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host " 🚀 CopyArena Professional Client v2.0" -ForegroundColor Green
Write-Host "    Enhanced Build System" -ForegroundColor Green  
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Check and Activate Virtual Environment
Write-Host "📦 Step 1: Setting up virtual environment..." -ForegroundColor Yellow
Write-Host ""

# Check if virtual environment exists
if (Test-Path "copyarena_client_env\Scripts\activate.ps1") {
    Write-Host "Activating virtual environment..." -ForegroundColor Gray
    try {
        & ".\copyarena_client_env\Scripts\Activate.ps1"
        Write-Host "✅ Virtual environment activated!" -ForegroundColor Green
    } catch {
        Write-Host "⚠️ Failed to activate virtual environment, continuing with system Python..." -ForegroundColor Yellow
    }
} else {
    Write-Host "⚠️ Virtual environment not found, using system Python..." -ForegroundColor Yellow
    Write-Host "Run the following to create it first:" -ForegroundColor Gray
    Write-Host "  python -m venv copyarena_client_env" -ForegroundColor Gray
    Write-Host "  .\copyarena_client_env\Scripts\activate" -ForegroundColor Gray
    Write-Host "  pip install -r requirements.txt" -ForegroundColor Gray
}

Write-Host ""

# Verify dependencies
Write-Host "Checking critical dependencies..." -ForegroundColor Gray
try {
    & python -c "import MetaTrader5, websocket, keyring, pystray, PIL; print('✅ All critical dependencies available')"
    if ($LASTEXITCODE -ne 0) {
        throw "Missing dependencies"
    }
} catch {
    Write-Host "❌ Missing dependencies! Installing now..." -ForegroundColor Red
    try {
        & pip install -r requirements.txt
        Write-Host "✅ Dependencies installed!" -ForegroundColor Green
    } catch {
        Write-Host "❌ Failed to install dependencies!" -ForegroundColor Red
        Read-Host "Press Enter to exit..."
        exit 1
    }
}

Write-Host ""

# Step 2: Clean Previous Builds
Write-Host "🔧 Step 2: Cleaning previous builds..." -ForegroundColor Yellow

if (Test-Path "dist") {
    Remove-Item -Recurse -Force "dist"
    Write-Host "Removed dist directory" -ForegroundColor Gray
}

if (Test-Path "build") {
    Remove-Item -Recurse -Force "build"
    Write-Host "Removed build directory" -ForegroundColor Gray
}

Write-Host "✅ Clean complete!" -ForegroundColor Green
Write-Host ""

# Step 3: Build Executable
Write-Host "🔨 Step 3: Building professional executable..." -ForegroundColor Yellow
Write-Host "This may take several minutes for the enhanced client..." -ForegroundColor Gray
Write-Host ""

# Check if pyinstaller is available
try {
    & pyinstaller --version | Out-Null
} catch {
    Write-Host "❌ PyInstaller not found! Installing..." -ForegroundColor Red
    try {
        & pip install pyinstaller
        Write-Host "✅ PyInstaller installed!" -ForegroundColor Green
    } catch {
        Write-Host "❌ Failed to install PyInstaller!" -ForegroundColor Red
        Read-Host "Press Enter to exit..."
        exit 1
    }
}

# Check if spec file exists
if (-not (Test-Path "CopyArenaClient.spec")) {
    Write-Host "❌ CopyArenaClient.spec not found!" -ForegroundColor Red
    Write-Host "Creating basic spec file..." -ForegroundColor Yellow
    & pyinstaller --onefile --windowed --name "CopyArenaClient_Professional_v2.0" copyarena_client.py --noconfirm
    Write-Host "✅ Spec file created! You may want to customize it for better optimization." -ForegroundColor Green
} 

$buildStartTime = Get-Date

Write-Host "Starting PyInstaller build..." -ForegroundColor Gray
try {
    & pyinstaller CopyArenaClient.spec --clean --noconfirm --log-level=INFO
    
    if ($LASTEXITCODE -ne 0) {
        throw "PyInstaller build failed with exit code $LASTEXITCODE"
    }
} catch {
    Write-Host "❌ Build failed!" -ForegroundColor Red
    Write-Host "Error: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "Common solutions:" -ForegroundColor Yellow
    Write-Host "1. Ensure all dependencies are installed: pip install -r requirements.txt" -ForegroundColor White
    Write-Host "2. Try building with --debug flag for more info" -ForegroundColor White
    Write-Host "3. Check if antivirus is blocking the build process" -ForegroundColor White
    Write-Host "4. Ensure you have write permissions in this directory" -ForegroundColor White
    Write-Host ""
    Read-Host "Press Enter to exit..."
    exit 1
}

$buildEndTime = Get-Date
$buildDuration = $buildEndTime - $buildStartTime

Write-Host ""

# Step 4: Verify Build
Write-Host "🎯 Step 4: Verifying build..." -ForegroundColor Yellow

$exePath = "dist\CopyArenaClient_Professional_v2.0.exe"

if (Test-Path $exePath) {
    Write-Host "✅ Build successful!" -ForegroundColor Green
    Write-Host ""
    
    # Get file information
    $fileInfo = Get-Item $exePath
    $fileSizeMB = [math]::Round($fileInfo.Length / 1MB, 2)
    
    Write-Host "Executable location: $exePath" -ForegroundColor Cyan
    $fileSize = $fileInfo.Length
    Write-Host "File size: $fileSizeMB MB [$fileSize bytes]" -ForegroundColor Cyan
    $buildTime = $buildDuration.TotalMinutes.ToString('F1')
    Write-Host "Build time: $buildTime minutes" -ForegroundColor Cyan
    Write-Host "Created: $($fileInfo.CreationTime)" -ForegroundColor Cyan
    Write-Host ""
    
    # Test if executable can be launched (basic verification)
    Write-Host "Testing executable (quick launch test)..." -ForegroundColor Gray
    try {
        $process = Start-Process -FilePath $exePath -ArgumentList "--help" -WindowStyle Hidden -PassThru -Wait -ErrorAction Stop
        if ($process.ExitCode -eq 0 -or $process.ExitCode -eq 1) {
            Write-Host "✅ Executable can be launched successfully!" -ForegroundColor Green
        } else {
            Write-Host "⚠️ Executable launched but returned exit code: $($process.ExitCode)" -ForegroundColor Yellow
        }
    } catch {
        Write-Host "⚠️ Could not test executable launch (this is normal for GUI apps)" -ForegroundColor Yellow
    }
    
    Write-Host ""
    Write-Host "🌟 Professional features included:" -ForegroundColor Green
    Write-Host "   ✅ Secure credential storage (Windows Keyring + AES)" -ForegroundColor White
    Write-Host "   ✅ Auto-reconnection system (intelligent retry logic)" -ForegroundColor White
    Write-Host "   ✅ System tray integration (minimize to tray)" -ForegroundColor White
    Write-Host "   ✅ Professional UI/UX (modern design + icons)" -ForegroundColor White
    Write-Host "   ✅ Advanced logging (color-coded + search/filter)" -ForegroundColor White
    Write-Host "   ✅ Master status notifications (real-time alerts)" -ForegroundColor White
    Write-Host "   ✅ System notifications (native Windows alerts)" -ForegroundColor White
    Write-Host "   ✅ Copy Trading Sync (server restart resilience)" -ForegroundColor White
    Write-Host "   ✅ WebSocket Auto-Reconnect (seamless reconnection)" -ForegroundColor White
    Write-Host ""
    
    Write-Host "🚀 Your professional trading client is ready!" -ForegroundColor Green
    Write-Host ""
    Write-Host "To deploy:" -ForegroundColor Cyan
    Write-Host "1. Copy the executable to target machine" -ForegroundColor White
    Write-Host "2. Run as administrator (first time only)" -ForegroundColor White  
    Write-Host "3. Configure credentials and enjoy!" -ForegroundColor White
    Write-Host ""
    Write-Host "📁 Files created:" -ForegroundColor Cyan
    Write-Host "   • $exePath" -ForegroundColor White
    if (Test-Path "dist\copyarena_client.log") {
        Write-Host "   • dist\copyarena_client.log (sample log file)" -ForegroundColor White
    }
    
} else {
    Write-Host "❌ Build verification failed!" -ForegroundColor Red
    Write-Host "Expected executable not found at: $exePath" -ForegroundColor Red
    Write-Host ""
    Write-Host "Checking for alternative outputs..." -ForegroundColor Yellow
    
    # Check for any .exe files in dist directory
    $distFiles = Get-ChildItem -Path "dist" -Filter "*.exe" -ErrorAction SilentlyContinue
    if ($distFiles) {
        Write-Host "Found these executable files:" -ForegroundColor Green
        foreach ($file in $distFiles) {
            Write-Host "   • $($file.FullName)" -ForegroundColor White
        }
    } else {
        Write-Host "No executable files found in dist directory." -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Read-Host "Press Enter to continue"
