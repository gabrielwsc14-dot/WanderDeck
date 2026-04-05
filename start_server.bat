@echo off
REM Script para iniciar o WanderDeck Server sem mostrar a janela de CMD

setlocal enabledelayedexpansion

REM Detecta o diretório do script
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

REM Inicia o servidor Python em background (sem janela visível)
start "" /B pythonw.exe start_server.py

REM Aguarda um pouco e abre o navegador
timeout /t 2 >nul

REM Tenta abrir a página no navegador padrão
start http://wanderdeck.local:5000

exit /b 0
