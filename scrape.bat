@echo off
REM MCP E-commerce Scraper - Windows Batch Script
REM This script uses the Python docker_scraper.py for all operations

if "%1"=="" (
    echo.
    echo 🕷️ MCP E-commerce Scraper
    echo.
    echo Usage: scrape.bat ^<url^> [format] [max_products]
    echo.
    echo Examples:
    echo   scrape.bat "https://www.mijnijzerwaren.nl/"
    echo   scrape.bat "https://www.mijnijzerwaren.nl/" csv 100
    echo   scrape.bat "https://www.mijnijzerwaren.nl/" excel 50
    echo.
    echo Other commands:
    echo   scrape.bat start    - Start the container
    echo   scrape.bat status   - Check container status
    echo   scrape.bat list     - List exported files
    echo   scrape.bat copy     - Copy files to local directory
    echo   scrape.bat logs     - Show container logs
    echo.
    goto :eof
)

REM Check if first argument looks like a URL
echo %1 | findstr "http" >nul
if not errorlevel 1 (
    REM First argument is a URL, so this is a scrape command
    python docker_scraper.py scrape %*
) else (
    REM Pass through other commands
    python docker_scraper.py %*
)


