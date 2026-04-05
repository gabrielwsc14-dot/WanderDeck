@echo off
REM =============================================================================
REM WanderDeck Pro — Executar Servidor (sem terminal visível)
REM =============================================================================

REM Obter o diretório do script
cd /d "%~dp0"

REM Executar Python em background (sem janela de console)
pythonw app.py

REM Alternativa se pythonw não funcionar:
REM start "" wscript.js

exit /b 0
