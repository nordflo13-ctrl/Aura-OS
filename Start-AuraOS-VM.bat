@echo off
title AuraOS VirtualBox Starter
cd /d "%~dp0"
powershell -ExecutionPolicy Bypass -File "%~dp0windows\setup-vm.ps1"
pause
