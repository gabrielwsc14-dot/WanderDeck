#!/usr/bin/env python3
# =============================================================================
# WanderDeck Pro — Teste Rápido
# =============================================================================

import sys
import socket
from pathlib import Path

print("\n" + "="*60)
print("  WanderDeck Pro — Teste de Conectividade")
print("="*60 + "\n")

# Teste 1: Verificar Python
print("[1/5] Verificando Python...")
print(f"  ✓ Python {sys.version.split()[0]}")

# Teste 2: Verificar arquivos necessários
print("\n[2/5] Verificando arquivos...")
arquivos = [
    "app_hub.py",
    "app_editor.py",
    "app_monitor.py",
    "utils.py",
    "templates/hub.html",
    "templates/editor.html",
    "requirements.txt"
]
for arq in arquivos:
    if Path(arq).exists():
        print(f"  ✓ {arq}")
    else:
        print(f"  ✗ {arq} NÃO ENCONTRADO")

# Teste 3: Verificar importações
print("\n[3/5] Verificando dependências...")
deps = ["flask", "zeroconf", "psutil", "pyautogui"]
for dep in deps:
    try:
        __import__(dep)
        print(f"  ✓ {dep}")
    except ImportError:
        print(f"  ✗ {dep} NÃO INSTALADO")
        print(f"      Execute: python install_deps.bat")

# Teste 4: IP Local
print("\n[4/5] IP Local...")
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    ip = s.getsockname()[0]
    s.close()
    print(f"  ✓ {ip}")
except:
    print(f"  ✗ Não conseguiu obter IP")

# Teste 5: Testar porto
print("\n[5/5] Verificando portas...")
portas = {5000: "Hub", 5001: "Editor", 5002: "Monitor"}
for porta, nome in portas.items():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    resultado = sock.connect_ex(('127.0.0.1', porta))
    sock.close()
    
    if resultado == 0:
        print(f"  ⚠ Porta {porta} ({nome}) ESTÁ EM USO")
    else:
        print(f"  ✓ Porta {porta} ({nome}) disponível")

print("\n" + "="*60)
print("  Teste concluído!")
print("="*60 + "\n")

print("Próximo passo:")
print("  python start_all.bat\n")
