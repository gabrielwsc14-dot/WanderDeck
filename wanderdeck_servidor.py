# =============================================================================
# WanderDeck Pro — Servidor Flask (PC)
# Autor: G. Wander
# Dependências: pip install flask pyautogui pillow
# Execução:     python wanderdeck_servidor.py
# Nota PyInstaller: Compile com --collect-all flask para que o executável
#                   funcione corretamente:
#   pyinstaller --onefile --collect-all flask wanderdeck_servidor.py
# =============================================================================

import json
import os
import sys
import base64
import socket
import logging

# ─── CAMINHOS ────────────────────────────────────────────────────────────────
# BASE_DIR usa sys.executable quando rodando como .exe (frozen)
if getattr(sys, 'frozen', False):
    # Executável PyInstaller/py2exe
    BASE_DIR = os.path.dirname(sys.executable)
else:
    # Script Python normal
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_PATH = os.path.join(BASE_DIR, "config.json")

# ─── CONFIGURAÇÕES ───────────────────────────────────────────────────────────
FLASK_PORT    = 5000          # Mude se a porta 5000 estiver em uso
GRID_ROWS     = 4
GRID_COLS     = 4
TOTAL_BUTTONS = GRID_ROWS * GRID_COLS   # 16 botões

# ─── HELPERS ─────────────────────────────────────────────────────────────────

def carregar_config():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"botoes": {str(i): {"nome": "", "atalho": "", "imagem": ""}
                       for i in range(TOTAL_BUTTONS)}}

def imagem_b64(caminho):
    """Converte imagem em data-URI base64. Retorna '' se falhar."""
    if not caminho or not os.path.exists(caminho):
        return ""
    try:
        with open(caminho, "rb") as f:
            raw = f.read()
        ext = os.path.splitext(caminho)[1].lower().lstrip(".") or "png"
        if ext == "jpg":
            ext = "jpeg"
        return f"data:image/{ext};base64,{base64.b64encode(raw).decode()}"
    except Exception:
        return ""

def listar_ips():
    """Retorna todos os IPs locais da máquina (Wi-Fi, LAN, USB, etc.)."""
    ips = []
    try:
        # Tenta pegar todos os endereços via getaddrinfo
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None):
            ip = info[4][0]
            if ip.startswith("127.") or ":" in ip:
                continue
            if ip not in ips:
                ips.append(ip)
    except Exception:
        pass
    # Fallback simples
    if not ips:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ips.append(s.getsockname()[0])
            s.close()
        except Exception:
            ips.append("127.0.0.1")
    return ips

# ─── HTML DA INTERFACE MOBILE ─────────────────────────────────────────────────
# String-template sem f-string para evitar conflito com chaves do CSS/JS.
# Os marcadores CARDS_HTML e GRID_COLS_VAL são substituídos em tempo de execução.

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
  <meta name="mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <meta name="theme-color" content="#0f0f1a">
  <title>WanderDeck Pro</title>
  <link rel="manifest" href="/manifest.json">
  <style>
    /* ── Reset ── */
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    :root {
      --bg:      #0f0f1a;
      --surface: #1a1a2e;
      --card:    #16213e;
      --accent:  #e94560;
      --accent2: #533483;
      --text:    #e0e0ff;
      --muted:   #555577;
      --ok:      #00d4aa;
      --danger:  #e94560;
      --border:  #2a2a4a;
      --cols:    GRID_COLS_VAL;
    }

    html, body {
      height: 100%;
      background: var(--bg);
      color: var(--text);
      font-family: 'Segoe UI', system-ui, sans-serif;
      overscroll-behavior: none;
      touch-action: manipulation;
    }

    /* ── Layout geral ── */
    body {
      display: flex;
      flex-direction: column;
      min-height: 100dvh;
      padding: 10px;
      gap: 10px;
    }

    /* ── Cabeçalho ── */
    header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      background: var(--surface);
      border-radius: 12px;
      padding: 10px 16px;
      border-top: 3px solid var(--accent);
    }
    header h1 {
      font-size: 1.1rem;
      color: var(--accent);
      letter-spacing: 1px;
    }
    #status-dot {
      width: 10px; height: 10px;
      border-radius: 50%;
      background: var(--muted);
      transition: background .4s;
    }
    #status-dot.online  { background: var(--ok);     box-shadow: 0 0 8px var(--ok); }
    #status-dot.offline { background: var(--danger); }

    /* ── Grade ── */
    #grade {
      display: grid;
      grid-template-columns: repeat(var(--cols), 1fr);
      gap: 8px;
      flex: 1;
    }

    /* ── Cada botão ── */
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      color: var(--text);
      cursor: pointer;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 6px;
      padding: 8px 4px;
      min-height: 90px;
      text-align: center;
      word-break: break-word;
      font-size: 0.72rem;
      font-weight: 600;
      transition: transform 0.08s ease, border-color 0.15s, background 0.15s;
      -webkit-tap-highlight-color: transparent;
      user-select: none;
    }
    .card img {
      max-width: 44px; max-height: 44px;
      object-fit: contain;
      border-radius: 6px;
    }
    .card:active {
      transform: scale(0.91);
      background: #1a2a4a;
    }

    /* ── Feedback visual após toque ── */
    .card.ok {
      background: #0a2a20;
      border-color: var(--ok);
      animation: pulseOk 0.4s ease;
    }
    .card.erro {
      background: #2a0a0a;
      border-color: var(--danger);
      animation: pulseErr 0.4s ease;
    }

    @keyframes pulseOk {
      0%   { box-shadow: 0 0 0   0   rgba(0,212,170,.7); }
      50%  { box-shadow: 0 0 16px 4px rgba(0,212,170,.5); }
      100% { box-shadow: 0 0 0   0   rgba(0,212,170,0);  }
    }
    @keyframes pulseErr {
      0%   { box-shadow: 0 0 0   0   rgba(233,69,96,.7); }
      50%  { box-shadow: 0 0 16px 4px rgba(233,69,96,.5); }
      100% { box-shadow: 0 0 0   0   rgba(233,69,96,0);  }
    }

    /* ── Rodapé ── */
    footer {
      text-align: center;
      font-size: 0.62rem;
      color: var(--muted);
      padding-bottom: 4px;
    }

    /* ── Responsivo: telas muito pequenas ── */
    @media (max-width: 360px) { :root { --cols: 3; } }
  </style>
</head>
<body>

  <header>
    <h1>WanderDeck Pro</h1>
    <span id="status-dot" title="Status da conexão"></span>
  </header>

  <div id="grade">
    CARDS_HTML
  </div>

  <footer id="rodape">Conectando…</footer>

  <script>
    // ── Ping de conectividade ──────────────────────────────────────────────
    const dot    = document.getElementById('status-dot');
    const rodape = document.getElementById('rodape');

    async function ping() {
      try {
        const r = await fetch('/api/ping', { cache: 'no-store' });
        if (r.ok) {
          dot.className    = 'online';
          rodape.textContent = 'Conectado ao PC — toque em um botão';
        } else { throw new Error(); }
      } catch {
        dot.className    = 'offline';
        rodape.textContent = 'PC desconectado — verifique a rede';
      }
    }

    ping();
    setInterval(ping, 8000);

    // ── Executar atalho ───────────────────────────────────────────────────
    async function executar(id, el) {
      el.classList.remove('ok', 'erro');
      try {
        const r = await fetch('/api/executar/' + id, { method: 'POST' });
        el.classList.add(r.ok ? 'ok' : 'erro');
      } catch {
        el.classList.add('erro');
      }
      setTimeout(() => el.classList.remove('ok', 'erro'), 700);
    }
  </script>
</body>
</html>"""

# ─── MANIFEST PWA ────────────────────────────────────────────────────────────

MANIFEST = {
    "name": "WanderDeck Pro",
    "short_name": "WanderDeck",
    "start_url": "/",
    "display": "standalone",
    "background_color": "#0f0f1a",
    "theme_color": "#e94560",
    "orientation": "portrait",
    "icons": [
        {"src": "/icon.png", "sizes": "192x192", "type": "image/png"},
    ]
}

# ─── FLASK ───────────────────────────────────────────────────────────────────

def criar_app():
    try:
        from flask import Flask, jsonify, abort, Response
        import pyautogui
    except ImportError as e:
        print(f"[ERRO] Dependência ausente: {e}")
        print("Execute: pip install flask pyautogui pillow")
        sys.exit(1)

    pyautogui.PAUSE    = 0.05
    pyautogui.FAILSAFE = True   # Mova o mouse ao canto sup-esq para parar em emergência

    app = Flask(__name__)
    logging.getLogger("werkzeug").setLevel(logging.ERROR)

    # ── Página mobile ────────────────────────────────────────────────────

    @app.route("/")
    def pagina_mobile():
        config = carregar_config()
        botoes = config.get("botoes", {})

        cards = ""
        for i in range(TOTAL_BUTTONS):
            d      = botoes.get(str(i), {})
            nome   = d.get("nome", "").strip() or f"Botão {i+1}"
            atalho = d.get("atalho", "").strip()
            img64  = imagem_b64(d.get("imagem", ""))
            title  = f'title="{atalho}"' if atalho else ""

            conteudo = (f'<img src="{img64}" alt="{nome}">'
                        if img64 else "") + f"<span>{nome}</span>"

            cards += (
                f'<button class="card" id="btn{i}" {title}'
                f' onclick="executar({i},this)">{conteudo}</button>\n'
            )

        html = (HTML_TEMPLATE
                .replace("GRID_COLS_VAL", str(GRID_COLS))
                .replace("CARDS_HTML", cards))
        return Response(html, content_type="text/html; charset=utf-8")

    # ── PWA manifest ────────────────────────────────────────────────────

    @app.route("/manifest.json")
    def manifest():
        from flask import jsonify
        return jsonify(MANIFEST)

    # ── Ping ─────────────────────────────────────────────────────────────

    @app.route("/api/ping")
    def ping():
        return jsonify({"ok": True, "server": "WanderDeck Pro"})

    # ── Executar atalho ──────────────────────────────────────────────────

    @app.route("/api/executar/<int:bid>", methods=["POST"])
    def executar(bid):
        config = carregar_config()
        dados  = config.get("botoes", {}).get(str(bid))

        if dados is None:
            abort(404)

        atalho = dados.get("atalho", "").strip()
        if not atalho:
            return jsonify({"ok": False, "erro": "Atalho não configurado"}), 400

        try:
            teclas = [t.strip() for t in atalho.split("+") if t.strip()]
            pyautogui.hotkey(*teclas)
            return jsonify({"ok": True, "atalho": atalho})
        except Exception as e:
            return jsonify({"ok": False, "erro": str(e)}), 500

    # ── Config (debug) ───────────────────────────────────────────────────

    @app.route("/api/config")
    def ver_config():
        return jsonify(carregar_config())

    return app


# ─── ENTRY POINT ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Verifica dependências
    faltando = []
    for pkg in ("flask", "pyautogui", "PIL"):
        try:
            __import__(pkg)
        except ImportError:
            faltando.append("pillow" if pkg == "PIL" else pkg)

    if faltando:
        print(f"Instale as dependências: pip install {' '.join(faltando)}")
        sys.exit(1)

    app = criar_app()

    ips = listar_ips()

    print("=" * 60)
    print("  WanderDeck Pro — Servidor")
    print("=" * 60)
    print(f"\n  Porta: {FLASK_PORT}")
    print("\n  Endereços disponíveis:")
    for ip in ips:
        print(f"    → http://{ip}:{FLASK_PORT}")
    print("\n  Abra qualquer um desses endereços no navegador do celular.")
    print("  Para instalar como app: menu do Chrome → 'Adicionar à tela inicial'")
    print("\n  Ctrl+C para parar.\n")
    print("=" * 60)

    # host="0.0.0.0" aceita conexões de qualquer interface (Wi-Fi, LAN, USB)
    app.run(host="0.0.0.0", port=FLASK_PORT, debug=False, use_reloader=False)
