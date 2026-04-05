# =============================================================================
# WanderDeck Pro — Servidor Principal (com mDNS para acesso via URL personalizada)
# Acesso via: http://wanderdeck.local:5000 (qualquer rede: Wi-Fi, USB, Hotspot)
# =============================================================================

import json
import os
import sys
import base64
import socket
import logging
import threading
from pathlib import Path

# ─── CONFIGURAÇÕES ───────────────────────────────────────────────────────────
FLASK_PORT = 5000
MDNS_NAME = "wanderdeck"

# ─── CAMINHOS ───────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")

# Paths para sistemas (editor de botões)
EDITOR_SISTEMA_DIR = os.path.join(BASE_DIR, "sistemas", "editor_botoes")

# Se config.json estiver na raiz, mantém lá. Se não, cria em sistemas/editor_botoes
if os.path.exists(CONFIG_PATH):
    EDITOR_CONFIG = CONFIG_PATH
else:
    os.makedirs(os.path.join(EDITOR_SISTEMA_DIR, "config"), exist_ok=True)
    EDITOR_CONFIG = os.path.join(EDITOR_SISTEMA_DIR, "config", "config.json")

# ─── CONFIGURAÇÕES DO EDITOR ───────────────────────────────────────────────
GRID_ROWS = 4
GRID_COLS = 4
TOTAL_BUTTONS = GRID_ROWS * GRID_COLS

# ─── OBTER IP LOCAL E REGISTRAR mDNS ───────────────────────────────────────

def obter_ip_local():
    """Retorna o IP local do computador."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

def registrar_mdns():
    """Registra o servidor com mDNS (wanderdeck.local)."""
    try:
        from zeroconf import ServiceInfo, Zeroconf
        
        ip_local = obter_ip_local()
        
        # Registra o serviço mDNS
        info = ServiceInfo(
            "_http._tcp.local.",
            f"{MDNS_NAME}._http._tcp.local.",
            addresses=[socket.inet_aton(ip_local)],
            port=FLASK_PORT,
            properties={"path": "/"},
            server=f"{MDNS_NAME}.local.",
        )
        
        zeroconf = Zeroconf()
        zeroconf.register_service(info)
        
        return zeroconf, ip_local
    except Exception as e:
        return None, obter_ip_local()

# ─── HELPERS ───────────────────────────────────────────────────────────────

def carregar_config():
    """Carrega configuração do editor de botões."""
    if os.path.exists(EDITOR_CONFIG):
        with open(EDITOR_CONFIG, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"botoes": {str(i): {"nome": "", "atalho": "", "imagem": ""}
                       for i in range(TOTAL_BUTTONS)}}

def imagem_b64(valor):
    """Retorna imagem já em base64 ou converte se for caminho."""
    if not valor:
        return ""
    
    # Se já é base64 data URI, retorna direto
    if valor.startswith("data:"):
        return valor
    
    # Se é caminho de arquivo, tenta converter
    if os.path.exists(valor):
        try:
            with open(valor, "rb") as f:
                raw = f.read()
            ext = os.path.splitext(valor)[1].lower().lstrip(".") or "png"
            if ext == "jpg":
                ext = "jpeg"
            return f"data:image/{ext};base64,{base64.b64encode(raw).decode()}"
        except:
            return ""
    
    return ""

# ─── FLASK ───────────────────────────────────────────────────────────────

def criar_app():
    try:
        from flask import Flask, jsonify, abort, Response, request
        import pyautogui
    except ImportError as e:
        print(f"[ERRO] Dependência ausente: {e}")
        print("Execute: pip install flask pyautogui keyboard zeroconf")
        sys.exit(1)

    pyautogui.PAUSE = 0.05
    pyautogui.FAILSAFE = True

    app = Flask(__name__, static_folder=None, template_folder=None)
    logging.getLogger("werkzeug").setLevel(logging.ERROR)

    # ── Página principal (Editor de Botões) ────────────────────────────

    @app.route("/")
    def pagina_inicial():
        """Carrega página do editor de botões."""
        editor_templates = os.path.join(EDITOR_SISTEMA_DIR, "templates")
        html_path = os.path.join(editor_templates, "editor.html")
        
        if not os.path.exists(html_path):
            return f"""
            <!DOCTYPE html>
            <html>
            <head><title>Erro</title></head>
            <body style="background: #0f0f1a; color: #e0e0ff; font-family: sans-serif; padding: 40px;">
                <h1>⚠️ Arquivo não encontrado</h1>
                <p>editor.html não encontrado em: {html_path}</p>
                <p>Execute: python setup.py</p>
            </body>
            </html>
            """, 404
        
        with open(html_path, "r", encoding="utf-8") as f:
            return Response(f.read(), content_type="text/html; charset=utf-8")

    # ── Servir arquivos estáticos do editor ────────────────────────────

    @app.route("/static/<path:filename>")
    def static_editor(filename):
        """Serve arquivos estáticos do editor (CSS, JS)."""
        editor_static = os.path.join(EDITOR_SISTEMA_DIR, "static")
        file_path = os.path.join(editor_static, filename)
        
        if not os.path.exists(file_path) or ".." in filename:
            abort(404)
        
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        if filename.endswith(".css"):
            return Response(content, content_type="text/css")
        elif filename.endswith(".js"):
            return Response(content, content_type="application/javascript")
        else:
            return Response(content, content_type="text/plain")

    # ── API: Botões ────────────────────────────────────────────────────

    @app.route("/api/botoes")
    def api_botoes():
        """Retorna lista de botões configurados."""
        config = carregar_config()
        botoes = []
        for i in range(TOTAL_BUTTONS):
            d = config.get("botoes", {}).get(str(i), {})
            botoes.append({
                "id": i,
                "nome": d.get("nome", ""),
                "atalho": d.get("atalho", ""),
                "imagem": imagem_b64(d.get("imagem", ""))
            })
        return jsonify({"botoes": botoes})

    @app.route("/api/botoes/<int:bid>")
    def api_botao(bid):
        """Retorna dados de um botão específico."""
        if bid >= TOTAL_BUTTONS:
            abort(404)
        
        config = carregar_config()
        d = config.get("botoes", {}).get(str(bid), {})
        return jsonify({
            "id": bid,
            "nome": d.get("nome", ""),
            "atalho": d.get("atalho", ""),
            "imagem": imagem_b64(d.get("imagem", ""))
        })

    @app.route("/api/botoes/<int:bid>", methods=["POST"])
    def api_salvar_botao(bid):
        """Salva dados de um botão."""
        if bid >= TOTAL_BUTTONS:
            abort(404)
        
        data = request.get_json() or {}
        
        config = carregar_config()
        config["botoes"][str(bid)] = {
            "nome": data.get("nome", "").strip(),
            "atalho": data.get("atalho", "").strip(),
            "imagem": data.get("imagem", "").strip()
        }
        
        # Criar diretório se não existir
        os.makedirs(os.path.dirname(EDITOR_CONFIG), exist_ok=True)
        
        with open(EDITOR_CONFIG, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        
        return jsonify({"ok": True})

    # ── API: Ping ──────────────────────────────────────────────────────

    @app.route("/api/ping")
    def api_ping():
        return jsonify({"ok": True, "server": "WanderDeck"})

    # ── API: Executar atalho ───────────────────────────────────────────

    @app.route("/api/executar/<int:bid>", methods=["POST"])
    def api_executar(bid):
        """Executa um atalho de botão."""
        if bid >= TOTAL_BUTTONS:
            abort(404)
        
        config = carregar_config()
        dados = config.get("botoes", {}).get(str(bid))
        
        if not dados:
            abort(404)
        
        atalho = dados.get("atalho", "").strip()
        if not atalho:
            return jsonify({"ok": False, "erro": "Atalho não configurado"}), 400
        
        try:
            import pyautogui as pag
            teclas = [t.strip() for t in atalho.split("+") if t.strip()]
            pag.hotkey(*teclas)
            return jsonify({"ok": True, "atalho": atalho})
        except Exception as e:
            return jsonify({"ok": False, "erro": str(e)}), 500

    return app


# ─── ENTRY POINT ───────────────────────────────────────────────────────────

if __name__ == "__main__":
    try:
        app = criar_app()
    except ImportError as e:
        print(f"\n[ERRO] Dependência ausente: {e}\n")
        print("Por favor, instale as dependências:")
        print(f"  pip install -r requirements.txt\n")
        sys.exit(1)

    # Registra mDNS
    print("\n" + "="*70)
    print("  🎯 WanderDeck — Servidor de Botões")
    print("="*70)
    
    zeroconf = None
    ip_local = obter_ip_local()
    
    print(f"\n  Registrando mDNS...")
    zeroconf, ip_local = registrar_mdns()
    
    if zeroconf:
        print(f"  ✓ mDNS registrado com sucesso!")
        print(f"\n  🌐 Acesse via URL personalizada:")
        print(f"     http://{MDNS_NAME}.local:{FLASK_PORT}")
    else:
        print(f"  ⚠️  mDNS não disponível (zeroconf talvez não esteja instalado)")
    
    print(f"\n  📍 IP Local: {ip_local}")
    print(f"  ✓ Porta: {FLASK_PORT}")
    
    print(f"\n  🌐 Acesse também via IP:")
    print(f"     • PC Local:      http://localhost:{FLASK_PORT}")
    print(f"     • Outro PC:      http://{ip_local}:{FLASK_PORT}")
    print(f"     • Celular:       http://{ip_local}:{FLASK_PORT}")
    
    print(f"\n  💡 Funciona com:")
    print(f"     • Wi-Fi do Roteador (mDNS funciona 100%)")
    print(f"     • Hotspot do Computador (mDNS funciona 100%)")
    print(f"     • USB Tethering (use o IP como fallback)")
    
    print(f"\n  🛑 Pressione Ctrl+C para parar")
    print("="*70 + "\n")

    try:
        app.run(host="0.0.0.0", port=FLASK_PORT, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        print("\n\n✓ Servidor parado")
    except Exception as e:
        print(f"\n[ERRO] {e}")
    finally:
        if zeroconf:
            try:
                zeroconf.close()
            except:
                pass

