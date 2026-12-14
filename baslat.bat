@echo off
rem LIN baslatici (Windows): cift tiklayin veya komut satirindan calistirin.
cd /d "%~dp0"
set "LIN_PY=python"
where py >nul 2>nul && set "LIN_PY=py -3"
%LIN_PY% baslat.py %*
if errorlevel 1 pause
