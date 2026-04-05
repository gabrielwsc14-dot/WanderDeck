@echo off
REM Script para adicionar WanderDeck Server à inicialização automática do Windows

setlocal enabledelayedexpansion

REM Detecta o diretório
set SCRIPT_DIR=%~dp0
set STARTUP_SHORTCUT=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\WanderDeck Server.lnk

echo.
echo ========================================
echo  WanderDeck — Configurar Inicialização
echo ========================================
echo.

REM Verifica permissões de administrador
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠ Este script precisa ser executado como ADMINISTRADOR
    echo.
    echo Clique com botão direito em "cmd" e selecione "Executar como administrador"
    echo Depois execute novamente este arquivo.
    echo.
    pause
    exit /b 1
)

echo ✓ Permissões de administrador detectadas
echo.

REM Cria atalho VBS na pasta Iniciar
echo Criando atalho na pasta de Inicialização...

REM Código VBS para criar atalho
(
echo Set objShell = CreateObject("WScript.Shell"^)
echo Set objFSO = CreateObject("Scripting.FileSystemObject"^)
echo.
echo strScriptDir = "%SCRIPT_DIR%"
echo strShortcutPath = "%STARTUP_SHORTCUT%"
echo.
echo Set objLink = objShell.CreateShortcut(strShortcutPath^)
echo objLink.TargetPath = strScriptDir ^& "start_server.vbs"
echo objLink.WorkingDirectory = strScriptDir
echo objLink.IconLocation = strScriptDir ^& "start_server.vbs,0"
echo objLink.Description = "Inicia WanderDeck Server silenciosamente"
echo objLink.Save
echo.
echo MsgBox "✓ WanderDeck Server será iniciado automaticamente na próxima inicialização do Windows", vbInformation
) > temp_create_shortcut.vbs

cscript.exe temp_create_shortcut.vbs
del temp_create_shortcut.vbs

echo.
echo ✓ Configuração concluída!
echo.
echo O WanderDeck Server será iniciado automaticamente sempre que você ligar o computador.
echo.
echo Para desativar:
echo  1. Pressione Win + R
echo  2. Digite: shell:startup
echo  3. Delete o atalho "WanderDeck Server"
echo.
pause
