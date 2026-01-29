@echo off
echo ==========================================
echo       Deploying to GitHub
echo ==========================================

:: Check if git is installed
where git >nul 2>nul
if %errorlevel% neq 0 (
    echo Git is not installed! Please install Git first.
    pause
    exit /b
)

:: Configure User (Interactive if needed, or just warn)
echo Configuring Git User...
git config user.email
if %errorlevel% neq 0 (
    set /p "email=Enter your GitHub Email: "
    set /p "name=Enter your GitHub Name: "
    git config user.email "%email%"
    git config user.name "%name%"
)

:: Add and Commit
echo.
echo Adding files...
git add .
git commit -m "Initial commit of Face Auth System"

:: Branch
git branch -M main

:: Push
echo.
echo Pushing to GitHub...
echo Note: A browser window or login prompt may appear.
git push -u origin main

echo.
if %errorlevel% equ 0 (
    echo Deployment Successful!
) else (
    echo Deployment Failed. check errors above.
)
pause
