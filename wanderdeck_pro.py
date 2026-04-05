# =============================================================================
# WanderDeck Pro - Sistema de Automacao de Teclado via Celular
# Autor: G. Wander
# =============================================================================
# DEPENDENCIAS: pip install flask pyautogui pillow
# EXECUCAO: python wanderdeck_pro.py
# =============================================================================

import json
import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import base64

# ─── CONFIGURACAO GLOBAL ────────────────────────────────────────────────────
# BASE_DIR usa sys.executable quando rodando como .exe (frozen)
if getattr(sys, 'frozen', False):
    # Executável PyInstaller/py2exe
    BASE_DIR = os.path.dirname(sys.executable)
else:
    # Script Python normal
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_PATH = os.path.join(BASE_DIR, "config.json")

# Porta do servidor Flask (altere se a porta 5000 estiver em uso)
FLASK_PORT = 5000

# Tamanho da grade de botoes
GRID_ROWS = 4
GRID_COLS = 8
TOTAL_BUTTONS = GRID_ROWS * GRID_COLS  # 32 botoes

# ─── UTILITARIOS DE CONFIGURACAO ────────────────────────────────────────────

def carregar_config():
    """Carrega o config.json. Se nao existir, retorna estrutura padrao."""
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    # Estrutura padrao com 32 botoes vazios
    return {"botoes": {str(i): {"nome": "", "atalho": "", "imagem": ""} for i in range(TOTAL_BUTTONS)}}

def salvar_config(config):
    """Salva o dicionario de configuracao no config.json."""
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

def imagem_para_base64(caminho):
    if not caminho or not os.path.exists(caminho):
        return ""
    try:
        with open(caminho, "rb") as f:
            dados = f.read()
        ext = os.path.splitext(caminho)[1].lower().replace(".", "") or "png"
        return f"data:image/{ext};base64,{base64.b64encode(dados).decode()}"
    except:
        return ""

# ─── POPUP DE CONFIGURACAO DE BOTAO ─────────────────────────────────────────

class PopupConfigurarBotao(tk.Toplevel):
    """Janela popup para editar nome, imagem e atalho de um botao."""

    def __init__(self, parent, botao_id, dados_atuais):
        super().__init__(parent)
        self.title(f"Configurar Botão #{botao_id + 1}")
        self.resizable(False, False)
        self.grab_set()  # Bloqueia a janela principal enquanto popup esta aberto

        self.botao_id = botao_id
        self.resultado = None
        self.teclas_pressionadas = set()

        # Centraliza o popup
        self.geometry("380x300")
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - 190
        y = parent.winfo_y() + (parent.winfo_height() // 2) - 150
        self.geometry(f"+{x}+{y}")

        self._construir_ui(dados_atuais)

    def _construir_ui(self, dados):
        pad = {"padx": 10, "pady": 5}

        # ── Nome ──
        tk.Label(self, text="Nome do Botão:", anchor="w").pack(fill="x", **pad)
        self.entry_nome = tk.Entry(self, font=("Segoe UI", 11))
        self.entry_nome.insert(0, dados.get("nome", ""))
        self.entry_nome.pack(fill="x", **pad)

        # ── Imagem ──
        tk.Label(self, text="Ícone (imagem):", anchor="w").pack(fill="x", **pad)
        frame_img = tk.Frame(self)
        frame_img.pack(fill="x", padx=10)
        self.var_imagem = tk.StringVar(value=dados.get("imagem", ""))
        self.entry_img = tk.Entry(frame_img, textvariable=self.var_imagem, font=("Segoe UI", 9))
        self.entry_img.pack(side="left", fill="x", expand=True)
        tk.Button(frame_img, text="...", width=3, command=self._escolher_imagem).pack(side="left", padx=(4, 0))

        # ── Atalho ──
        tk.Label(self, text="Atalho de Teclado (clique e pressione):", anchor="w").pack(fill="x", **pad)
        self.var_atalho = tk.StringVar(value=dados.get("atalho", ""))
        self.entry_atalho = tk.Entry(self, textvariable=self.var_atalho, font=("Segoe UI", 11),
                                     bg="#fffbe6", cursor="hand2")
        self.entry_atalho.pack(fill="x", **pad)
        self.entry_atalho.bind("<FocusIn>",  lambda e: self.var_atalho.set(""))
        self.entry_atalho.bind("<KeyPress>", self._capturar_tecla)
        self.entry_atalho.bind("<KeyRelease>", self._liberar_tecla)

        # ── Botoes OK / Cancelar ──
        frame_btn = tk.Frame(self)
        frame_btn.pack(pady=12)
        tk.Button(frame_btn, text="  OK  ", width=10, bg="#4CAF50", fg="white",
                  font=("Segoe UI", 10, "bold"), command=self._ok).pack(side="left", padx=8)
        tk.Button(frame_btn, text="Cancelar", width=10, command=self.destroy).pack(side="left", padx=8)

    def _escolher_imagem(self):
        caminho = filedialog.askopenfilename(
            title="Escolher ícone",
            # Altere os tipos de arquivo aceitos conforme necessario
            filetypes=[("Imagens", "*.png *.jpg *.jpeg *.gif *.bmp *.ico"), ("Todos", "*.*")]
        )
        if caminho:
            self.var_imagem.set(caminho)

    def _capturar_tecla(self, event):
        """Detecta teclas pressionadas e monta a string do atalho."""
        tecla = event.keysym
        # Normaliza nomes de teclas modificadoras
        mapa = {"Control_L": "ctrl", "Control_R": "ctrl",
                "Shift_L": "shift", "Shift_R": "shift",
                "Alt_L": "alt", "Alt_R": "alt",
                "Super_L": "win", "Super_R": "win"}
        tecla = mapa.get(tecla, tecla.lower())
        self.teclas_pressionadas.add(tecla)
        # Ordem: modificadores primeiro
        ordem = ["ctrl", "shift", "alt", "win"]
        modificadores = [t for t in ordem if t in self.teclas_pressionadas]
        normais = [t for t in self.teclas_pressionadas if t not in ordem]
        combo = "+".join(modificadores + normais)
        self.var_atalho.set(combo)
        return "break"  # Impede que a tecla seja digitada no campo

    def _liberar_tecla(self, event):
        tecla = event.keysym
        mapa = {"Control_L": "ctrl", "Control_R": "ctrl",
                "Shift_L": "shift", "Shift_R": "shift",
                "Alt_L": "alt", "Alt_R": "alt",
                "Super_L": "win", "Super_R": "win"}
        tecla = mapa.get(tecla, tecla.lower())
        self.teclas_pressionadas.discard(tecla)

    def _ok(self):
        self.resultado = {
            "nome": self.entry_nome.get().strip(),
            "atalho": self.var_atalho.get().strip(),
            "imagem": self.var_imagem.get().strip(),
        }
        self.destroy()

# ─── INTERFACE GRAFICA PRINCIPAL (TKINTER) ───────────────────────────────────

class WanderDeckApp(tk.Tk):
    """Janela principal com a grade de 4x8 botoes."""

    def __init__(self):
        super().__init__()
        self.title("WanderDeck Pro — Painel de Controle")
        self.resizable(True, True)
        self.configure(bg="#1e1e2e")

        self.config_dados = carregar_config()
        self.botoes_widgets = {}

        self._construir_menu()
        self._construir_grade()
        self._construir_rodape()

        # Atualiza visual de todos os botoes ao iniciar
        for i in range(TOTAL_BUTTONS):
            self._atualizar_visual_botao(i)

    def _construir_menu(self):
        menu = tk.Menu(self)
        self.config(menu=menu)
        m_arquivo = tk.Menu(menu, tearoff=0)
        menu.add_cascade(label="Arquivo", menu=m_arquivo)
        m_arquivo.add_command(label="Salvar Configuração", command=self._salvar, accelerator="Ctrl+S")
        m_arquivo.add_separator()
        m_arquivo.add_command(label="Sair", command=self.quit)
        self.bind("<Control-s>", lambda e: self._salvar())

    def _construir_grade(self):
        frame = tk.Frame(self, bg="#1e1e2e", padx=8, pady=8)
        frame.pack(fill="both", expand=True)

        for linha in range(GRID_ROWS):
            frame.rowconfigure(linha, weight=1)
        for col in range(GRID_COLS):
            frame.columnconfigure(col, weight=1)

        for i in range(TOTAL_BUTTONS):
            linha = i // GRID_COLS
            col = i % GRID_COLS
            btn = tk.Button(
                frame,
                text=f"#{i+1}",
                wraplength=70,
                justify="center",
                width=9,
                height=4,
                relief="raised",
                bd=2,
                bg="#313244",
                fg="#cdd6f4",
                activebackground="#45475a",
                font=("Segoe UI", 8),
                cursor="hand2",
                command=lambda idx=i: self._abrir_popup(idx)
            )
            btn.grid(row=linha, column=col, padx=3, pady=3, sticky="nsew")
            self.botoes_widgets[i] = btn

    def _construir_rodape(self):
        frame = tk.Frame(self, bg="#181825", pady=4)
        frame.pack(fill="x", side="bottom")
        self.label_status = tk.Label(frame, text="Servidor: iniciando...",
                                     bg="#181825", fg="#a6e3a1", font=("Segoe UI", 9))
        self.label_status.pack(side="left", padx=10)
        tk.Label(frame, text="Toque em um botão para configurar",
                 bg="#181825", fg="#6c7086", font=("Segoe UI", 9)).pack(side="right", padx=10)

    def _abrir_popup(self, idx):
        dados = self.config_dados["botoes"].get(str(idx), {})
        popup = PopupConfigurarBotao(self, idx, dados)
        self.wait_window(popup)
        if popup.resultado is not None:
            self.config_dados["botoes"][str(idx)] = popup.resultado
            salvar_config(self.config_dados)
            self._atualizar_visual_botao(idx)

    def _atualizar_visual_botao(self, idx):
        dados = self.config_dados["botoes"].get(str(idx), {})
        nome = dados.get("nome", "").strip()
        atalho = dados.get("atalho", "").strip()
        btn = self.botoes_widgets[idx]

        if nome:
            texto = nome
            if atalho:
                texto += f"\n[{atalho}]"
            btn.config(text=texto, bg="#45475a", fg="#cdd6f4")
        else:
            btn.config(text=f"#{idx+1}", bg="#313244", fg="#585b70")

    def _salvar(self):
        salvar_config(self.config_dados)
        self.label_status.config(text="Configuração salva!", fg="#a6e3a1")
        self.after(2000, lambda: self.label_status.config(
            text=f"Servidor: http://localhost:{FLASK_PORT}", fg="#a6e3a1"))

    def definir_status_servidor(self, texto, cor="#a6e3a1"):
        self.label_status.config(text=texto, fg=cor)

# ─── SERVIDOR FLASK (BACKEND) ─────────────────────────────────────────────────

def criar_app_flask():
    """Cria e retorna a aplicacao Flask com todas as rotas."""
    try:
        from flask import Flask, jsonify, abort
        import pyautogui
    except ImportError as e:
        print(f"[ERRO] Dependencia ausente: {e}")
        print("Execute: pip install flask pyautogui pillow")
        sys.exit(1)

    # Desativa a pausa de seguranca do pyautogui (opcional — mais rapido)
    pyautogui.PAUSE = 0.05
    pyautogui.FAILSAFE = True  # Mova o mouse ao canto superior esquerdo para parar

    app = Flask(__name__, static_folder=None)

    # Silencia logs do Flask no terminal para manter a saida limpa
    import logging
    log = logging.getLogger("werkzeug")
    log.setLevel(logging.ERROR)

    @app.route("/")
    def pagina_mobile():
        """Serve a interface HTML para o celular."""
        config = carregar_config()
        botoes = config.get("botoes", {})

        # Gera os cards HTML dinamicamente a partir do config.json
        cards_html = ""
        for i in range(TOTAL_BUTTONS):
            try:
                dados = botoes.get(str(i), {})
                nome = dados.get("nome", "").strip() or f"Botão {i+1}"
                imagem_b64 = imagem_para_base64(dados.get("imagem", ""))
                atalho = dados.get("atalho", "").strip()
                titulo = f'title="{atalho}"' if atalho else ""
                if imagem_b64:
                    conteudo = f'<img src="{imagem_b64}" alt="{nome}"><span>{nome}</span>'
                else:
                    conteudo = f'<span class="sem-img">{nome}</span>'
                cards_html += f'''
                <button class="card" id="btn{i}" {titulo}
                        onclick="executar({i}, this)">
                  {conteudo}
                </button>'''
            except Exception:
                continue  # Se um botão falhar, ignora e vai para o próximo

        html = """<!DOCTYPE html>
<html lang='pt-BR'>
<head>
    <meta charset='UTF-8'>
    <meta name='viewport' content='width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no'>
    <title>WanderDeck Pro</title>
    <style>
        /* ── Reset e base ── */
        *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
        :root {{
            --bg: #1e1e2e; --surface: #313244; --accent: #89b4fa;
            --text: #cdd6f4; --success: #a6e3a1; --danger: #f38ba8;
            --cols: {{GRID_COLS}};
        }}
        body {{
            background: var(--bg); color: var(--text);
            font-family: 'Segoe UI', system-ui, sans-serif;
            min-height: 100dvh; padding: 8px;
            /* Evita zoom acidental no iOS ao tocar dois dedos */
            touch-action: manipulation;
        }}
        h1 {{
            text-align: center; font-size: 1rem; padding: 6px 0 10px;
            color: var(--accent); letter-spacing: 1px;
        }}
        /* ── Grade responsiva ── */
        #grade {{
            display: grid;
            grid-template-columns: repeat(var(--cols), 1fr);
            gap: 6px;
        }}
        /* ── Cada botao ── */
        .card {{
            background: var(--surface);
            border: 1px solid #45475a;
            border-radius: 8px;
            color: var(--text);
            cursor: pointer;
            display: flex; flex-direction: column;
            align-items: center; justify-content: center;
            font-size: 0.65rem;
            gap: 4px;
            min-height: 72px;
            padding: 4px;
            transition: background 0.1s, transform 0.08s;
            -webkit-tap-highlight-color: transparent;
            word-break: break-word; text-align: center;
        }}
        .card img {{
            max-width: 36px; max-height: 36px;
            object-fit: contain; border-radius: 4px;
        }}
        .card .sem-img {{
            font-size: 0.7rem; font-weight: 600;
        }}
        .card:active {{ background: #45475a; transform: scale(0.94); }}
        .card.ok    {{ background: #1e3a2f; border-color: var(--success); }}
        .card.erro  {{ background: #3a1e1e; border-color: var(--danger); }}
        /* ── Rodape ── */
        footer {{
            text-align: center; font-size: 0.65rem;
            color: #585b70; margin-top: 10px;
        }}
        /* ── Telas menores: reduz colunas ── */
        @media (max-width: 480px) {{
            :root {{ --cols: 4; }}
        }}
        @media (max-width: 320px) {{
            :root {{ --cols: 3; }}
        }}
    </style>
</head>
<body>
    <h1>WanderDeck Pro</h1>
    <div id='grade'>
        {{cards_html}}
    </div>
    <footer>Toque em um botão para executar o atalho</footer>

    <script>
        // Envia o comando para o PC via fetch
        async function executar(id, el) {{
            el.classList.remove('ok', 'erro');
            try {{
                const r = await fetch('/api/executar/' + id, {{ method: 'POST' }});
                el.classList.add(r.ok ? 'ok' : 'erro');
            }} catch(e) {{
                el.classList.add('erro');
            }}
            // Remove o feedback visual apos 600ms
            setTimeout(() => el.classList.remove('ok', 'erro'), 600);
        }}
    </script>
</body>
</html>"""
        # Substitui as variáveis do HTML manualmente
        html = html.replace("{{GRID_COLS}}", str(GRID_COLS)).replace("{{cards_html}}", cards_html)
        return html, 200, {"Content-Type": "text/html; charset=utf-8"}

    @app.route("/api/executar/<int:botao_id>", methods=["POST"])
    def executar_atalho(botao_id):
        """Recebe o ID do botao e dispara o atalho configurado."""
        config = carregar_config()
        dados = config.get("botoes", {}).get(str(botao_id))

        if dados is None:
            abort(404, description="Botão não encontrado")

        atalho = dados.get("atalho", "").strip()
        if not atalho:
            return jsonify({"ok": False, "erro": "Nenhum atalho configurado"}), 400

        try:
            # Converte "ctrl+shift+s" -> ["ctrl", "shift", "s"] para pyautogui
            teclas = [t.strip() for t in atalho.split("+") if t.strip()]
            pyautogui.hotkey(*teclas)
            return jsonify({"ok": True, "atalho": atalho})
        except Exception as e:
            return jsonify({"ok": False, "erro": str(e)}), 500

    @app.route("/api/config", methods=["GET"])
    def obter_config():
        """Retorna o config.json atual (util para debug)."""
        return jsonify(carregar_config())

    return app


def iniciar_flask(app_tk):
    """Inicia o servidor Flask em uma thread separada (nao bloqueia a UI)."""
    try:
        from flask import Flask
        app_flask = criar_app_flask()

        def _run():
            # host="0.0.0.0" permite acesso pelo celular na mesma rede
            app_flask.run(host="0.0.0.0", port=FLASK_PORT, debug=False, use_reloader=False)

        t = threading.Thread(target=_run, daemon=True)
        t.start()

        # Atualiza o status na UI apos o servidor subir
        import socket
        ip = socket.gethostbyname(socket.gethostname())
        app_tk.after(1500, lambda: app_tk.definir_status_servidor(
            f"Servidor ativo → http://{ip}:{FLASK_PORT}", "#a6e3a1"))

    except Exception as e:
        app_tk.after(0, lambda: app_tk.definir_status_servidor(
            f"Erro no servidor: {e}", "#f38ba8"))


# ─── PONTO DE ENTRADA ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Verifica dependencias antes de iniciar
    pacotes_faltando = []
    for pkg in ("flask", "pyautogui", "PIL"):
        try:
            __import__(pkg)
        except ImportError:
            pacotes_faltando.append(pkg.replace("PIL", "pillow"))

    if pacotes_faltando:
        print("=" * 50)
        print("DEPENDENCIAS AUSENTES. Instale com:")
        print(f"  pip install {' '.join(pacotes_faltando)}")
        print("=" * 50)
        sys.exit(1)

    app = WanderDeckApp()
    iniciar_flask(app)
    app.mainloop()
