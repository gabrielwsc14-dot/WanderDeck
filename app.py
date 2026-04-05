# =============================================================================
# WanderDeck Pro — Servidor PWA com Flask + mDNS
# Autor: G. Wander
# Dependências: pip install flask zeroconf pyautogui
# Execução: python app.py
# Acesso: http://wanderdeck.local:5000 (celular na mesma rede)
# =============================================================================

import json
import os
import sys
import logging
import threading
from pathlib import Path

# ─── CONFIGURAÇÃO DO PROJETO ─────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent
CONFIG_PATH = BASE_DIR / "config.json"
FLASK_PORT = 5000

# Tamanho da grade de botões
GRID_ROWS = 8
GRID_COLS = 2
TOTAL_BUTTONS = GRID_ROWS * GRID_COLS  # 16 botões

# ─── HELPERS ──────────────────────────────────────────────────────────────────

def carregar_config():
    """Carrega config.json ou retorna estrutura padrão."""
    if CONFIG_PATH.exists():
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[AVISO] Erro ao carregar config: {e}")
    
    return {
        "botoes": {
            str(i): {"nome": "", "atalho": "", "imagem": ""}
            for i in range(TOTAL_BUTTONS)
        }
    }

def salvar_config(config):
    """Salva configuração no config.json."""
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[ERRO] Ao salvar config: {e}")

# ─── IMPORTAR COMANDOS ───────────────────────────────────────────────────────

try:
    from comandos import executar_comando
except ImportError:
    print("[AVISO] comandos.py não encontrado. Criar estrutura básica...")
    
    def executar_comando(atalho):
        """Fallback: executa atalho com pyautogui."""
        try:
            import pyautogui
            pyautogui.PAUSE = 0.05
            teclas = [t.strip() for t in atalho.split("+") if t.strip()]
            pyautogui.hotkey(*teclas)
            return True, f"Atalho executado: {atalho}"
        except Exception as e:
            return False, str(e)

# ─── CRIAR APP FLASK ─────────────────────────────────────────────────────────

def criar_app_flask():
    """Cria e configura a aplicação Flask."""
    try:
        from flask import Flask, render_template, jsonify, abort, request
    except ImportError:
        print("[ERRO] Flask não instalado. Execute: pip install flask")
        sys.exit(1)

    app = Flask(__name__, template_folder=str(BASE_DIR / "templates"))

    # Silencia logs do Werkzeug
    logging.getLogger("werkzeug").setLevel(logging.ERROR)

    # ─── ROTAS ───────────────────────────────────────────────────────────

    @app.route("/")
    def index():
        """Serve a página inicial (PWA)."""
        return render_template("index.html", total_buttons=TOTAL_BUTTONS)

    @app.route("/api/config", methods=["GET"])
    def get_config():
        """Retorna a configuração atual dos botões."""
        config = carregar_config()
        botoes = config.get("botoes", {})
        
        # Processa as imagens para base64 se necessário
        result = []
        for i in range(TOTAL_BUTTONS):
            dados = botoes.get(str(i), {})
            result.append({
                "id": i,
                "nome": dados.get("nome", ""),
                "atalho": dados.get("atalho", ""),
                "imagem": dados.get("imagem", "")
            })
        
        return jsonify({"botoes": result})

    @app.route("/api/executar/<int:botao_id>", methods=["POST"])
    def executar_botao(botao_id):
        """Executa o comando configurado para um botão."""
        if botao_id < 0 or botao_id >= TOTAL_BUTTONS:
            abort(404)

        config = carregar_config()
        dados = config.get("botoes", {}).get(str(botao_id))

        if not dados:
            abort(404)

        atalho = dados.get("atalho", "").strip()
        if not atalho:
            return jsonify({"ok": False, "erro": "Atalho não configurado"}), 400

        try:
            sucesso, mensagem = executar_comando(atalho)
            if sucesso:
                return jsonify({"ok": True, "atalho": atalho, "msg": mensagem})
            else:
                return jsonify({"ok": False, "erro": mensagem}), 500
        except Exception as e:
            return jsonify({"ok": False, "erro": str(e)}), 500

    @app.route("/api/ping", methods=["GET"])
    def ping():
        """Verifica conectividade e retorna status do servidor."""
        return jsonify({"ok": True, "server": "WanderDeck Pro", "version": "2.0"})

    @app.route("/editor")
    def editor():
        """Serve a página de editor de botões."""
        return render_template("editor.html", total_buttons=TOTAL_BUTTONS)

    @app.route("/api/botoes", methods=["GET"])
    def get_botoes():
        """Retorna lista de todos os botões para edição."""
        config = carregar_config()
        botoes = config.get("botoes", {})
        
        result = []
        for i in range(TOTAL_BUTTONS):
            dados = botoes.get(str(i), {})
            result.append({
                "id": i,
                "nome": dados.get("nome", ""),
                "atalho": dados.get("atalho", ""),
                "imagem": dados.get("imagem", "")
            })
        
        return jsonify({"botoes": result})

    @app.route("/api/botoes/<int:botao_id>", methods=["GET"])
    def get_botao(botao_id):
        """Retorna dados de um botão específico."""
        if botao_id < 0 or botao_id >= TOTAL_BUTTONS:
            abort(404)

        config = carregar_config()
        dados = config.get("botoes", {}).get(str(botao_id), {})

        return jsonify({
            "id": botao_id,
            "nome": dados.get("nome", ""),
            "atalho": dados.get("atalho", ""),
            "imagem": dados.get("imagem", "")
        })

    @app.route("/api/botoes/<int:botao_id>", methods=["POST"])
    def atualizar_botao(botao_id):
        """Atualiza um botão com novos dados."""
        if botao_id < 0 or botao_id >= TOTAL_BUTTONS:
            abort(404)

        try:
            dados = request.get_json()
            config = carregar_config()

            if "botoes" not in config:
                config["botoes"] = {}

            config["botoes"][str(botao_id)] = {
                "nome": dados.get("nome", "").strip(),
                "atalho": dados.get("atalho", "").strip(),
                "imagem": dados.get("imagem", "").strip()
            }

            salvar_config(config)

            return jsonify({
                "ok": True,
                "id": botao_id,
                "mensagem": f"Botão {botao_id} atualizado com sucesso"
            })

        except Exception as e:
            return jsonify({"ok": False, "erro": str(e)}), 500

    @app.route("/manifest.json")
    def manifest():
        """Retorna o manifesto PWA."""
        manifest_data = {
            "name": "WanderDeck Pro",
            "short_name": "WanderDeck",
            "start_url": "/",
            "display": "standalone",
            "background_color": "#0f0f1a",
            "theme_color": "#00d4aa",
            "orientation": "portrait-primary",
            "icons": [
                {
                    "src": "/static/icon-192.png",
                    "sizes": "192x192",
                    "type": "image/png",
                    "purpose": "any"
                },
                {
                    "src": "/static/icon-512.png",
                    "sizes": "512x512",
                    "type": "image/png",
                    "purpose": "any"
                }
            ],
            "scope": "/",
            "shortcuts": []
        }
        return jsonify(manifest_data)

    return app

# ─── REGISTAR MDNS (ZEROCONF) ────────────────────────────────────────────────

def registrar_mdns():
    """Registra o servidor na rede usando mDNS (wanderdeck.local)."""
    try:
        from zeroconf import ServiceInfo, Zeroconf
        import socket
        
        # Obter IP local
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip_local = s.getsockname()[0]
        s.close()
        
        # Criar serviço mDNS
        info = ServiceInfo(
            "_http._tcp.local.",
            "WanderDeck Pro._http._tcp.local.",
            addresses=[socket.inet_aton(ip_local)],
            port=FLASK_PORT,
            properties={
                "path": "/",
                "description": "WanderDeck PWA Control Panel"
            },
            server="wanderdeck.local."
        )
        
        zeroconf = Zeroconf()
        zeroconf.register_service(info)
        
        print(f"✓ mDNS registrado: http://wanderdeck.local:{FLASK_PORT}")
        print(f"  IP local: http://{ip_local}:{FLASK_PORT}")
        
        return zeroconf
        
    except ImportError:
        print("[AVISO] zeroconf não instalado. mDNS desativado.")
        print("  Execute: pip install zeroconf")
        return None
    except Exception as e:
        print(f"[AVISO] Erro ao registrar mDNS: {e}")
        return None

# ─── PONTO DE ENTRADA ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Verifica dependências
    faltando = []
    for pkg in ("flask", "pyautogui"):
        try:
            __import__(pkg)
        except ImportError:
            faltando.append(pkg)

    if faltando:
        print(f"[ERRO] Dependências ausentes. Instale com:")
        print(f"  pip install {' '.join(faltando)}")
        sys.exit(1)

    print("\n" + "="*60)
    print("  WanderDeck Pro — Servidor PWA")
    print("="*60)

    # Registra mDNS em thread separada
    zeroconf_instance = registrar_mdns()

    # Cria e inicia o servidor Flask
    app = criar_app_flask()

    try:
        print(f"\n▸ Iniciando servidor na porta {FLASK_PORT}...")
        print(f"▸ Abra no seu celular: http://wanderdeck.local:{FLASK_PORT}")
        print(f"\n⚠ Para parar o servidor: Pressione Ctrl+C\n")
        app.run(host="0.0.0.0", port=FLASK_PORT, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        print("\n\n⊗ Encerrando servidor...")
        if zeroconf_instance:
            zeroconf_instance.close()
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERRO] Falha ao iniciar servidor: {e}")
        sys.exit(1)
