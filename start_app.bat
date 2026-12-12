@echo off
title Cross-Modal Attention Analytics Platform
echo ======================================================================
echo    Cross-Modal Attention Alignment Analytics Platform
echo    Heterogeneous Signal Fusion for Large-Scale Decision Systems
echo ======================================================================
echo.
cd /d "%~dp0"
echo [1/2] Checking Python environment...
python --version
echo.
echo [2/2] Launching FastApi server on http://localhost:8000 ...
start "" http://localhost:8000
python server.py
pause
