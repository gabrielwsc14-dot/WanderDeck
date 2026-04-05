# =============================================================================
# WanderDeck Pro — Capturador de Atalhos (CLI)
# Permite capturar atalhos direto na linha de comando
# Autor: G. Wander
# Execução: python capturador_atalhos.py
# =============================================================================

import json
import keyboard
import time
from pathlib import Path

BASE_DIR = Path(__file__).parent
CONFIG_PATH = BASE_DIR / "config.json"
TOTAL_BUTTONS = 16

# ─── HELPERS ──────────────────────────────────────────────────────────────────

def carregar_config():
    """Carrega config.json."""
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "botoes": {
            str(i): {"nome": "", "atalho": "", "imagem": ""}
            for i in range(TOTAL_BUTTONS)
        }
    }

def salvar_config(config):
    """Salva config.json."""
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    print("✓ Config salvo!")

def limpar_tela():
    """Limpa a tela do terminal."""
    import os
    os.system("cls" if os.name == "nt" else "clear")

# ─── MENU PRINCIPAL ───────────────────────────────────────────────────────────

def menu_principal():
    """Menu principal do capturador."""
    config = carregar_config()
    
    while True:
        limpar_tela()
        print("\n" + "="*60)
        print("  WanderDeck Pro — Capturador de Atalhos")
        print("="*60)
        
        print("\n1. Capturar atalho para um botão")
        print("2. Listar todos os botões")
        print("3. Editar botão")
        print("4. Limpar botão")
        print("5. Sair")
        
        opcao = input("\nEscolha uma opção (1-5): ").strip()
        
        if opcao == "1":
            capturar_atalho(config)
        elif opcao == "2":
            listar_botoes(config)
        elif opcao == "3":
            editar_botao(config)
        elif opcao == "4":
            limpar_botao(config)
        elif opcao == "5":
            print("\n👋 Até logo!")
            break
        else:
            print("\n❌ Opção inválida!")
            time.sleep(1)

# ─── CAPTURAR ATALHO ───────────────────────────────────────────────────────────

def capturar_atalho(config):
    """Captura um atalho do teclado."""
    limpar_tela()
    print("\n" + "="*60)
    print("  CAPTURADOR DE ATALHOS")
    print("="*60)
    
    # Selecionar botão
    print("\nQual botão você quer programar? (0-15)")
    try:
        botao_id = int(input("ID do botão: ").strip())
        if botao_id < 0 or botao_id >= TOTAL_BUTTONS:
            print("❌ ID inválido!")
            time.sleep(2)
            return
    except ValueError:
        print("❌ ID deve ser um número!")
        time.sleep(2)
        return
    
    # Pedir dados do botão
    print(f"\nProgramando botão {botao_id}:")
    
    nome = input("Nome do botão (máx. 20): ").strip()[:20]
    if not nome:
        print("❌ Nome é obrigatório!")
        time.sleep(2)
        return
    
    icon = input("Ícone/Emoji (máx. 30) [opcional]: ").strip()[:30]
    
    # Capturar atalho
    print("\n🎯 Pressione o atalho desejado...")
    print("(ex: Ctrl+Shift+S, Alt+F4, Win+D, ou apenas uma tecla)")
    print("\nEsperando teclas (máx. 5 segundos)...")
    
    atalho = capturar_combinacao_teclado()
    
    if not atalho:
        print("❌ Nenhuma tecla capturada!")
        time.sleep(2)
        return
    
    print(f"\n✓ Capturado: {atalho}")
    
    # Confirmar
    confirmar = input("\nSalvar este atalho? (s/n): ").strip().lower()
    
    if confirmar == "s":
        config["botoes"][str(botao_id)] = {
            "nome": nome,
            "atalho": atalho,
            "imagem": icon
        }
        salvar_config(config)
        print(f"\n✓ Botão {botao_id} programado com sucesso!")
        input("Pressione Enter para continuar...")
    else:
        print("\n❌ Cancelado!")
        time.sleep(1)

# ─── CAPTURAR COMBINAÇÃO DE TECLAS ────────────────────────────────────────────

def capturar_combinacao_teclado():
    """Captura uma combinação de teclas usando biblioteca 'keyboard'."""
    try:
        # Usar hotkey listener da biblioteca keyboard
        atalho = keyboard.read_hotkey()
        
        # Normalizar para formato wanderdeck (ctrl+shift+s)
        atalho = atalho.replace("windows", "win")
        atalho = atalho.replace("cmd", "ctrl")  # Windows
        
        return atalho
    except Exception as e:
        print(f"Erro ao capturar: {e}")
        return None

# ─── LISTAR BOTÕES ────────────────────────────────────────────────────────────

def listar_botoes(config):
    """Lista todos os botões cadastrados."""
    limpar_tela()
    print("\n" + "="*60)
    print("  BOTÕES CADASTRADOS")
    print("="*60)
    
    botoes_preenchidos = 0
    
    for i in range(TOTAL_BUTTONS):
        dados = config["botoes"].get(str(i), {})
        nome = dados.get("nome", "")
        atalho = dados.get("atalho", "")
        icon = dados.get("imagem", "")
        
        if nome:
            botoes_preenchidos += 1
            print(f"\n[{i:2d}] {icon or '📌'} {nome}")
            print(f"     Atalho: {atalho or '(não configurado)'}")
    
    if botoes_preenchidos == 0:
        print("\n(Nenhum botão cadastrado)")
    else:
        print(f"\n\nTotal: {botoes_preenchidos}/{TOTAL_BUTTONS} botões")
    
    input("\nPressione Enter para voltar...")

# ─── EDITAR BOTÃO ─────────────────────────────────────────────────────────────

def editar_botao(config):
    """Edita um botão existente."""
    limpar_tela()
    print("\n" + "="*60)
    print("  EDITAR BOTÃO")
    print("="*60)
    
    print("\nQual botão você quer editar? (0-15)")
    try:
        botao_id = int(input("ID do botão: ").strip())
        if botao_id < 0 or botao_id >= TOTAL_BUTTONS:
            print("❌ ID inválido!")
            time.sleep(2)
            return
    except ValueError:
        print("❌ ID deve ser um número!")
        time.sleep(2)
        return
    
    dados = config["botoes"].get(str(botao_id), {})
    
    print(f"\nEditando botão {botao_id}:")
    print(f"Nome atual: {dados.get('nome', '(vazio)')}")
    print(f"Atalho atual: {dados.get('atalho', '(vazio)')}")
    print(f"Ícone atual: {dados.get('imagem', '(vazio)')}")
    
    print("\nO que você quer editar?")
    print("1. Nome")
    print("2. Atalho (capturar novo)")
    print("3. Ícone")
    print("4. Tudo")
    
    opcao = input("\nEscolha (1-4): ").strip()
    
    if opcao in ["1", "4"]:
        nome = input("Novo nome (máx. 20): ").strip()[:20]
        if nome:
            dados["nome"] = nome
    
    if opcao in ["2", "4"]:
        print("\n🎯 Pressione o novo atalho...")
        atalho = capturar_combinacao_teclado()
        if atalho:
            dados["atalho"] = atalho
            print(f"✓ Novo atalho: {atalho}")
    
    if opcao in ["3", "4"]:
        icon = input("Novo ícone (máx. 30): ").strip()[:30]
        if icon:
            dados["imagem"] = icon
    
    config["botoes"][str(botao_id)] = dados
    salvar_config(config)
    print(f"\n✓ Botão {botao_id} atualizado!")
    input("Pressione Enter para continuar...")

# ─── LIMPAR BOTÃO ─────────────────────────────────────────────────────────────

def limpar_botao(config):
    """Limpa um botão."""
    limpar_tela()
    print("\n" + "="*60)
    print("  LIMPAR BOTÃO")
    print("="*60)
    
    print("\nQual botão você quer limpar? (0-15)")
    try:
        botao_id = int(input("ID do botão: ").strip())
        if botao_id < 0 or botao_id >= TOTAL_BUTTONS:
            print("❌ ID inválido!")
            time.sleep(2)
            return
    except ValueError:
        print("❌ ID deve ser um número!")
        time.sleep(2)
        return
    
    confirmar = input(f"\nTem certeza que quer limpar botão {botao_id}? (s/n): ").strip().lower()
    
    if confirmar == "s":
        config["botoes"][str(botao_id)] = {"nome": "", "atalho": "", "imagem": ""}
        salvar_config(config)
        print(f"\n✓ Botão {botao_id} limpo!")
        input("Pressione Enter para continuar...")
    else:
        print("\n❌ Cancelado!")
        time.sleep(1)

# ─── PONTO DE ENTRADA ──────────────────────────────────────────────────────────

if __name__ == "__main__":
    try:
        # Verificar se 'keyboard' está instalada
        import keyboard
    except ImportError:
        print("❌ Biblioteca 'keyboard' não instalada!")
        print("Instale com: pip install keyboard")
        exit(1)
    
    try:
        menu_principal()
    except KeyboardInterrupt:
        print("\n\n👋 Interrompido!")
        exit(0)
