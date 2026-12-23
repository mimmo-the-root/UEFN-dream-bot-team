@echo off
rem Starts only the pipeline in the background (no console, no browser, no UEFN).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start-pipeline.ps1"
timeout /t 8
