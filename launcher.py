#!/usr/bin/env python3
# =============================================================================
# WanderDeck Pro — Launcher Principal (Gera .exe via PyInstaller)
# Este arquivo inicia todos os servidores do WanderDeck automaticamente
# =============================================================================

import os
import sys
import subprocess
import time
import threading
from pathlib import Path

def main():
    """Inicia todos os servidores do WanderDeck."""
    
    BASE_DIR = Path(__file__).parent
    
    print("\n" + "="*70)
    print("  WanderDeck Pro — Iniciador Principal")
    print("="*70 + "\n")
    
    # Checar se os arquivos necessários existem
    arquivos_necessarios = [
        'app_hub.py',
        'app_editor.py', 
        'app_monitor.py',
        'requirements.txt'
    ]
    
    for arquivo in arquivos_necessarios:
        caminho = BASE_DIR / arquivo
        if not caminho.exists():
            print(f"[ERRO] Arquivo não encontrado: {arquivo}")
            input("Pressione Enter para sair...")
            sys.exit(1)
    
    print("[✓] Todos os arquivos encontrados\n")
    
    # Verificar e instalar dependências
    print("[*] Instalando dependências...")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "--quiet", "-r", "requirements.txt"],
            capture_output=True,
            timeout=60
        )
        if result.returncode != 0:
            print("[!] Instalando pacotes individuais...")
            packages = ["flask", "zeroconf", "psutil", "pyautogui"]
            for pkg in packages:
                subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", pkg], timeout=30)
    except Exception as e:
        print(f"[AVISO] Erro ao instalar: {e}")
    
    print("[✓] Dependências OK\n")
    
    # Iniciar os servidores
    print("[*] Iniciando servidores...")
    print("-" * 70 + "\n")
    
    processes = []
    
    try:
        # Iniciar Hub
        print("[1/3] Iniciando Hub (porta 5000)...")
        p1 = subprocess.Popen([sys.executable, "app_hub.py"], cwd=str(BASE_DIR))
        processes.append(p1)
        time.sleep(2)
        
        # Iniciar Editor
        print("[2/3] Iniciando Editor (porta 5001)...")
        p2 = subprocess.Popen([sys.executable, "app_editor.py"], cwd=str(BASE_DIR))
        processes.append(p2)
        time.sleep(2)
        
        # Iniciar Monitor
        print("[3/3] Iniciando Monitor (porta 5002)...")
        p3 = subprocess.Popen([sys.executable, "app_monitor.py"], cwd=str(BASE_DIR))
        processes.append(p3)
        time.sleep(2)
        
        print("\n" + "="*70)
        print("  ✓ TODOS OS SERVIDORES INICIADOS COM SUCESSO!")
        print("="*70 + "\n")
        
        print("  🌐 ACESSE EM SEU NAVEGADOR:")
        print("     • http://hub.local:5000     (Hub Central)")
        print("     • http://editor.local:5001  (Editor de Botões)")
        print("     • http://monitor.local:5002 (Monitor do PC)\n")
        
        import socket
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            print("  💻 OU USE O IP DIRETO:")
            print(f"     • http://{ip}:5000")
            print(f"     • http://{ip}:5001")
            print(f"     • http://{ip}:5002\n")
        except:
            pass
        
        print("  🎯 PARA PARAR:")
        print("     Feche esta janela ou pressione Ctrl+C\n")
        print("="*70 + "\n")
        
        # Aguardar que os processos terminem
        for p in processes:
            p.wait()
    
    except KeyboardInterrupt:
        print("\n\n[*] Encerrando servidores...")
        for p in processes:
            try:
                p.terminate()
                p.wait(timeout=5)
            except:
                p.kill()
        print("[✓] Servidores encerrados")
        sys.exit(0)
    
    except Exception as e:
        print(f"\n[ERRO] {e}")
        for p in processes:
            try:
                p.kill()
            except:
                pass
        sys.exit(1)

if __name__ == "__main__":
    main()
