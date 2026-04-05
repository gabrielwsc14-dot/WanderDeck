# =============================================================================
# WanderDeck Pro — Controlador de Comandos
# Autor: G. Wander
# Descrição: Módulo responsável pela execução segura de comandos e atalhos
# Dependências: pyautogui, subprocess
# =============================================================================

import subprocess
import os
import sys
import logging
from pathlib import Path

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ─── DICIONÁRIO DE ATALHOS ESPECIAIS ──────────────────────────────────────────
# Use este dicionário para mapear atalhos especiais ou programas comuns

PROGRAMAS_COMUNS = {
    "notepad": "notepad.exe",
    "calc": "calc.exe",
    "paint": "mspaint.exe",
    "chrome": "chrome.exe",
    "firefox": "firefox.exe",
    "edge": "msedge.exe",
    "vscode": "code.exe",
    "explorer": "explorer.exe",
    "cmd": "cmd.exe",
    "powershell": "powershell.exe",
    "wordpad": "write.exe",
}

# ─── EXECUTAR COMANDO GENÉRICO ────────────────────────────────────────────────

def executar_comando(atalho: str):
    """
    Executa um comando. Pode ser:
    1. Um atalho de teclado: "ctrl+shift+s", "alt+f4", "win+d"
    2. Um programa: "chrome", "notepad", ou caminho absoluto "C:\\Program Files\\..."
    3. Um programa com argumentos: "chrome https://google.com"
    
    Retorna: (sucesso: bool, mensagem: str)
    """
    
    if not atalho or not isinstance(atalho, str):
        return False, "Atalho vazio ou inválido"

    atalho = atalho.strip()
    
    # ─── DETECTAR TIPO DE COMANDO ─────────────────────────────────────────
    
    # Se contém "+", é um atalho de teclado
    if "+" in atalho:
        return _executar_atalho_teclado(atalho)
    
    # Se não contém "/", "\", ".", é um nome de programa comum
    elif not any(c in atalho for c in ['/', '\\', '.']):
        return _executar_programa_comum(atalho)
    
    # Caso contrário, é um caminho ou programa
    else:
        return _executar_programa_direto(atalho)

# ─── ATALHOS DE TECLADO ───────────────────────────────────────────────────────

def _executar_atalho_teclado(atalho: str):
    """Executa um atalho de teclado usando pyautogui."""
    try:
        import pyautogui
        
        # Configurar pyautogui para ser rápido e seguro
        pyautogui.PAUSE = 0.05
        pyautogui.FAILSAFE = True  # Move mouse ao canto superior esquerdo para parar
        
        # Normalizar e dividir as teclas
        teclas = [t.strip().lower() for t in atalho.split("+") if t.strip()]
        
        if not teclas:
            return False, "Nenhuma tecla válida no atalho"
        
        # Mapear teclas especiais (case-insensitive)
        mapa_teclado = {
            "control": "ctrl",
            "alt": "alt",
            "shift": "shift",
            "super": "win",
            "meta": "win",
            "windows": "win",
        }
        
        teclas_normalizadas = []
        for t in teclas:
            teclas_normalizadas.append(mapa_teclado.get(t, t))
        
        # Executar o hotkey
        pyautogui.hotkey(*teclas_normalizadas)
        logger.info(f"Atalho executado: {atalho}")
        return True, f"Atalho executor: {atalho}"
        
    except Exception as e:
        logger.error(f"Erro ao executar atalho '{atalho}': {e}")
        return False, f"Erro no atalho: {str(e)}"

# ─── PROGRAMAS COMUNS ────────────────────────────────────────────────────────

def _executar_programa_comum(nome: str):
    """Abre um programa comum usando seu nome (sem caminho)."""
    try:
        programa = PROGRAMAS_COMUNS.get(nome.lower(), nome)
        
        # Tentar encontrar o programa no PATH do Windows
        resultado = subprocess.Popen(
            programa,
            shell=False,  # Seguro (não executa comandos do shell)
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
        )
        
        logger.info(f"Programa iniciado: {programa}")
        return True, f"Programa aberto: {programa}"
        
    except FileNotFoundError:
        logger.warning(f"Programa não encontrado no PATH: {nome}")
        return False, f"Programa não encontrado: {nome}"
    except Exception as e:
        logger.error(f"Erro ao abrir programa '{nome}': {e}")
        return False, f"Erro ao abrir: {str(e)}"

# ─── PROGRAMAS COM CAMINHO ABSOLUTO ───────────────────────────────────────────

def _executar_programa_direto(comando: str):
    """Executa um programa usando caminho direto ou com argumentos."""
    try:
        # Se contém aspas, respeita o comando como está
        # Usado para abrir arquivos ou URL com seus programas padrão
        if comando.startswith("http://") or comando.startswith("https://"):
            # Para URLs, abre com o navegador padrão
            subprocess.Popen(
                comando,
                shell=True,  # Necessário para URLs no Windows
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            logger.info(f"URL aberta: {comando}")
            return True, f"URL aberta: {comando}"
        
        else:
            # Verificar se é um caminho válido
            partes = comando.split(maxsplit=1)
            programa = partes[0]
            args = partes[1] if len(partes) > 1 else ""
            
            if not os.path.exists(programa) and not os.path.isfile(programa):
                # Tentar usar shell=True como fallback seguro
                subprocess.Popen(
                    comando,
                    shell=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
                )
            else:
                # Caminho válido, executar diretamente
                cmd_list = [programa] + (args.split() if args else [])
                subprocess.Popen(
                    cmd_list,
                    shell=False,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
                )
            
            logger.info(f"Comando executado: {comando}")
            return True, f"Comando executado: {comando}"
        
    except Exception as e:
        logger.error(f"Erro ao executar comando '{comando}': {e}")
        return False, f"Erro: {str(e)}"

# ─── FUNÇÕES AUXILIARES PARA MACROS ───────────────────────────────────────────

def abrir_pasta(caminho: str):
    """Abre uma pasta no explorador do Windows."""
    try:
        if not os.path.isdir(caminho):
            return False, f"Pasta não existe: {caminho}"
        
        subprocess.Popen(
            f'explorer "{caminho}"',
            shell=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        logger.info(f"Pasta aberta: {caminho}")
        return True, f"Pasta aberta: {caminho}"
    except Exception as e:
        return False, str(e)

def abrir_url(url: str):
    """Abre uma URL no navegador padrão."""
    try:
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        
        subprocess.Popen(
            url,
            shell=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        logger.info(f"URL aberta: {url}")
        return True, f"URL aberta: {url}"
    except Exception as e:
        return False, str(e)

def volume_mais():
    """Aumenta volume."""
    try:
        import pyautogui
        pyautogui.press("volumeup")
        return True, "Volume aumentado"
    except Exception as e:
        return False, str(e)

def volume_menos():
    """Diminui volume."""
    try:
        import pyautogui
        pyautogui.press("volumedown")
        return True, "Volume diminuído"
    except Exception as e:
        return False, str(e)

def volume_mudo():
    """Ativa/Desativa mudo."""
    try:
        import pyautogui
        pyautogui.press("mute")
        return True, "Mudo ativado/desativado"
    except Exception as e:
        return False, str(e)

def media_play_pause():
    """Play/Pause de mídia."""
    try:
        import pyautogui
        pyautogui.press("playpause")
        return True, "Play/Pause acionado"
    except Exception as e:
        return False, str(e)

def media_proximo():
    """Próxima mídia."""
    try:
        import pyautogui
        pyautogui.press("nexttrack")
        return True, "Próxima faixa"
    except Exception as e:
        return False, str(e)

def media_anterior():
    """Mídia anterior."""
    try:
        import pyautogui
        pyautogui.press("prevtrack")
        return True, "Faixa anterior"
    except Exception as e:
        return False, str(e)

# ─── TESTE ───────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Testes rápidos (descomente para testar)
    print("Módulo comandos.py carregado com sucesso!")
    
    # Teste 1: Atalho de teclado
    # sucesso, msg = executar_comando("ctrl+c")
    # print(f"Teste atalho: {sucesso} - {msg}")
