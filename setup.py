#!/usr/bin/env python3
# =============================================================================
# WanderDeck — Script de Migração/Setup
# Organiza a estrutura de pastas e move os arquivos para os locais corretos
# =============================================================================

import os
import shutil
import json
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
EDITOR_SISTEMA_DIR = BASE_DIR / "sistemas" / "editor_botoes"

def criar_estrutura():
    """Cria a estrutura correta de pastas."""
    
    pastas_necessarias = [
        EDITOR_SISTEMA_DIR / "static",
        EDITOR_SISTEMA_DIR / "templates",
        EDITOR_SISTEMA_DIR / "config",
    ]
    
    for pasta in pastas_necessarias:
        pasta.mkdir(parents=True, exist_ok=True)
        print(f"✓ Pasta criada/verificada: {pasta.relative_to(BASE_DIR)}")


def mover_config():
    """Move o config.json se necessário."""
    
    config_raiz = BASE_DIR / "config.json"
    config_destino = EDITOR_SISTEMA_DIR / "config" / "config.json"
    
    if config_raiz.exists() and not config_destino.exists():
        print(f"\n📦 Movendo config.json...")
        shutil.copy(config_raiz, config_destino)
        print(f"✓ config.json copiado para: {config_destino.relative_to(BASE_DIR)}")
    elif config_destino.exists():
        print(f"✓ config.json já está no local correto")
    else:
        print(f"✓ Nenhum config.json para migrar (será criado automaticamente)")


def validar_arquivos_estaticos():
    """Verifica e informa sobre arquivos estáticos."""
    
    static_dir = EDITOR_SISTEMA_DIR / "static"
    templates_dir = EDITOR_SISTEMA_DIR / "templates"
    
    arquivos_static = list(static_dir.glob("*"))
    arquivos_templates = list(templates_dir.glob("*"))
    
    print(f"\n📂 Arquivos de Sistema:")
    print(f"   Static: {len(arquivos_static)} arquivo(s)")
    print(f"   Templates: {len(arquivos_templates)} arquivo(s)")
    
    if len(arquivos_templates) == 0:
        print(f"\n⚠️  Aviso: Nenhum arquivo HTML encontrado em:")
        print(f"   {templates_dir.relative_to(BASE_DIR)}")
        print(f"\n   Copie editor.html para essa pasta manualmente, ou")
        print(f"   execute: copy templates\\editor.html sistemas\\editor_botoes\\templates\\")


def listar_arquivos_executaveis():
    """Lista os arquivos .py e .bat na raiz."""
    
    print(f"\n🎯 Arquivos Principais (Raiz do Projeto):")
    
    principais = [
        ("start_server.py", "🚀 Inicia o servidor Python"),
        ("start_server.bat", "💻 Inicia servidor (com interface)"),
        ("start_server.vbs", "🔇 Inicia servidor (silenciosamente)"),
        ("setup_autostart.bat", "⚙️  Configura inicialização automática"),
        ("wanderdeck_config.py", "🎛️  Configurador de atalhos"),
    ]
    
    for arquivo, descricao in principais:
        caminho = BASE_DIR / arquivo
        status = "✓" if caminho.exists() else "✗"
        print(f"   {status} {arquivo:<25} → {descricao}")


def main():
    print("\n" + "="*70)
    print("  🎯 WanderDeck — Setup/Migração")
    print("="*70)
    
    criar_estrutura()
    mover_config()
    validar_arquivos_estaticos()
    listar_arquivos_executaveis()
    
    print("\n" + "="*70)
    print("  ✅ Setup Concluído!")
    print("="*70)
    print("\n📝 Próximos passos:")
    print("   1. Execute: python start_server.py")
    print("   2. Abra: http://wanderdeck.local:5000")
    print("   3. Configure seus botões em: python wanderdeck_config.py")
    print("\n💡 Para mais informações, veja: GUIA_USO.md\n")


if __name__ == "__main__":
    main()
