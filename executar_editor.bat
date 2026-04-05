@echo off
REM =============================================================================
REM WanderDeck Pro — Executar Editor Desktop (sem terminal visível)
REM =============================================================================

REM Obter o diretório do script
cd /d "%~dp0"

REM Executar Python em background (sem janela de console)
pythonw wanderdeck_editor.py

REM Alternativa se pythonw não funcionar:
REM start "" python wanderdeck_editor.py

exit /b 0
