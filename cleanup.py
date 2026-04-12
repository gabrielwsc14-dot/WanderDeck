#!/usr/bin/env python3
import os
from pathlib import Path

os.chdir(r"c:\Users\Gabriel Wander\Documents\WanderDeck")

files_to_delete = [
    "app_hub.py",
    "app_editor.py",
    "app_monitor.py",
]

for filename in files_to_delete:
    filepath = Path(filename)
    if filepath.exists():
        filepath.unlink()
        print(f"[OK] Deletado: {filename}")
    else:
        print(f"[AVISO] Nao encontrado: {filename}")

print("\n[OK] Feito!")
