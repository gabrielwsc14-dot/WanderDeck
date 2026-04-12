@echo off
REM =============================================================================
REM WanderDeck Pro — Instalar Dependências (Execute UM A VEZ)
REM =============================================================================

echo.
echo ============================================================================
echo  Instalando Dependências Python
echo ============================================================================
echo.

python -m pip install --upgrade pip >nul 2>&1

echo [*] Instalando Flask...
python -m pip install flask

echo [*] Instalando Zeroconf (mDNS)...
python -m pip install zeroconf

echo [*] Instalando Psutil (monitoramento)...
python -m pip install psutil

echo [*] Instalando PyAutoGUI...
python -m pip install pyautogui

echo.
echo ============================================================================
echo  [OK] Todas as dependências instaladas!
echo ============================================================================
echo.
echo Agora você pode executar: start_all.bat
echo.
pause
