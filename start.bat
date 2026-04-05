@echo off
REM ============================================================================
REM WanderDeck Pro — Script de Inicialização (Windows)
REM ============================================================================

setlocal enabledelayedexpansion

REM Cores (ANSI)
for /F %%A in ('echo prompt $H ^| cmd') do set "BS=%%A"

cls
echo.
echo ============================================================================
echo   WanderDeck Pro — Servidor PWA
echo ============================================================================
echo.

REM Verificar se Python está instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Python não encontrado. Instale Python 3.8+
    echo.
    echo Baixar: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Verificar se virtual environment existe
if not exist "venv" (
    echo [INFO] Criando ambiente virtual...
    python -m venv venv
)

REM Ativar virtual environment
call venv\Scripts\activate.bat

REM Instalar dependências
echo [INFO] Verificando dependências...
pip install -q -r requirements.txt

REM Iniciar servidor
echo.
echo [INFO] Iniciando servidor Flask...
echo.
echo   → Abra no seu celular: http://wanderdeck.local:5000
echo   → Ou use o IP: http://192.168.X.X:5000
echo.
echo   ⚠ Pressione Ctrl+C para parar o servidor
echo.

python app.py

pause
