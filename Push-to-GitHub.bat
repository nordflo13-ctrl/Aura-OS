@echo off
title AuraOS zu GitHub hochladen
cd /d "%~dp0"
echo Lade AuraOS zu GitHub hoch...
echo (Falls ein GitHub-Anmeldefenster erscheint, bitte dort anmelden.)
echo.
git push -u origin main
echo.
echo Wenn oben kein Fehler steht, ist alles hochgeladen!
echo Oeffne jetzt: https://github.com/nordflo13-ctrl/Aura-OS/actions
pause
