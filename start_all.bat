@echo off
REM =============================================================================
REM WanderDeck Pro — Iniciar Todos os Servidores
REM =============================================================================

setlocal enabledelayedexpansion
cd /d "%~dp0"

echo.
echo ============================================================================
echo  WanderDeck Pro — Iniciando Todos os Servidores
echo ============================================================================
echo.

REM Verificar se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado. Instale Python 3.8+
    echo        https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Instalar dependencias
echo [*] Verificando dependencias...
python -m pip install --quiet -r requirements.txt 2>nul
if errorlevel 1 (
    echo [!] Instalando dependencias...
    python -m pip install flask zeroconf psutil pyautogui
)

echo.
echo [OK] Dependencias OK
echo.

REM Iniciar os três servidores em paralelo
echo [*] Iniciando servidores...
echo.

start "WanderDeck Hub (Porta 5000)" python app_hub.py
timeout /t 1 /nobreak

start "WanderDeck Editor (Porta 5001)" python app_editor.py
timeout /t 1 /nobreak

start "WanderDeck Monitor (Porta 5002)" python app_monitor.py
timeout /t 1 /nobreak

echo.
echo ============================================================================
echo  OK TODOS OS SERVIDORES INICIADOS!
echo ============================================================================
echo.
echo  Acesse via mDNS (.local):
echo     * Hub:      http://hub.local:5000
echo     * Editor:   http://editor.local:5001
echo     * Monitor:  http://monitor.local:5002
echo.
echo  Ou via IP direto:
echo     * Abra uma aba do navegador
echo     * Digite: http://SEU_IP:5000
echo     * (Encontre seu IP digitando: ipconfig)
echo.
echo  Para parar: Feche as janelas dos servidores
echo.
echo ============================================================================
echo.

pause
