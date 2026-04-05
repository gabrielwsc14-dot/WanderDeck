REM Script VBS para iniciar WanderDeck Server silenciosamente no Windows

Set objShell = CreateObject("WScript.Shell")
Set objFSO = CreateObject("Scripting.FileSystemObject")

REM Diretório do script
strScriptDir = objFSO.GetParentFolderName(WScript.ScriptFullName)

REM Caminho do Python
strPython = "pythonw.exe"

REM Arquivo a executar
strScript = strScriptDir & "\start_server.py"

REM Muda para o diretório do projeto
objShell.CurrentDirectory = strScriptDir

REM Executa o servidor em background (0 = esconderjanela, True = aguarda)
objShell.Run strPython & " " & strScript, 0, True

REM Abre o navegador após 2 segundos
WScript.Sleep 2000
objShell.Run "start http://wanderdeck.local:5000", 0, False
