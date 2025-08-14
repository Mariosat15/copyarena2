@echo off
echo.
echo ====================================
echo   CopyArena - GitHub Remote Setup
echo ====================================
echo.

REM Check if we're in a git repository
git status >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Not in a git repository!
    echo Initializing git repository...
    git init
    if %errorlevel% neq 0 (
        echo ERROR: Failed to initialize git repository!
        pause
        exit /b 1
    )
)

REM Check current remote
echo [1/3] Checking current remote configuration...
git remote -v
echo.

REM Remove existing origin if it exists
git remote remove origin >nul 2>&1

REM Add the correct remote
echo [2/3] Setting up GitHub remote...
git remote add origin https://github.com/Mariosat15/copyarena2.git
if %errorlevel% neq 0 (
    echo ERROR: Failed to add remote!
    pause
    exit /b 1
)

REM Verify remote setup
echo [3/3] Verifying remote configuration...
git remote -v
echo.

echo ====================================
echo   ✅ SETUP COMPLETE!
echo ====================================
echo.
echo Your repository is now configured to push to:
echo https://github.com/Mariosat15/copyarena2.git
echo.
echo You can now use any of these scripts to push:
echo - quick-push.bat          (Quick push with timestamp)
echo - push-to-github.bat      (Interactive push with custom message)
echo - push-to-github.ps1      (PowerShell version)
echo.
pause
