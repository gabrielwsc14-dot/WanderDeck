# =============================================================================
# WanderDeck Pro — Editor de Configuração (PC)
# Autor: G. Wander
# Dependências: pip install pillow
# Execução:     python wanderdeck_config.py
# Nota PyInstaller: Compile com --onefile para usar como um único executável:
#   pyinstaller --onefile --windowed wanderdeck_config.py
# =============================================================================

import json
import os
import sys
import tkinter as tk
from tkinter import filedialog
import base64

try:
    import keyboard
    KEYBOARD_DISPONIVEL = True
except Exception:
    KEYBOARD_DISPONIVEL = False

# ─── CAMINHOS ────────────────────────────────────────────────────────────────
# BASE_DIR usa sys.executable quando rodando como .exe (frozen)
if getattr(sys, 'frozen', False):
    # Executável PyInstaller/py2exe
    BASE_DIR = os.path.dirname(sys.executable)
else:
    # Script Python normal
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_PATH = os.path.join(BASE_DIR, "config.json")

# ─── GRADE ───────────────────────────────────────────────────────────────────
GRID_ROWS     = 4
GRID_COLS     = 4
TOTAL_BUTTONS = GRID_ROWS * GRID_COLS   # 16 botões

# ─── PALETA ──────────────────────────────────────────────────────────────────
COR = dict(
    bg        = "#0f0f1a",
    surface   = "#1a1a2e",
    card      = "#16213e",
    card_on   = "#0f3460",
    card_hover= "#1a2a4a",
    accent    = "#e94560",
    accent2   = "#533483",
    text      = "#e0e0ff",
    muted     = "#555577",
    ok        = "#00d4aa",
    border    = "#2a2a4a",
    entry_bg  = "#0d0d1f",
)

# ─── CONFIG ──────────────────────────────────────────────────────────────────

def carregar_config():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"botoes": {str(i): {"nome": "", "atalho": "", "imagem": ""}
                       for i in range(TOTAL_BUTTONS)}}

def salvar_config(cfg):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

# ─── POPUP DE CONFIGURAÇÃO ───────────────────────────────────────────────────

class PopupBotao(tk.Toplevel):
    """Popup para editar nome, ícone e atalho de um botão."""

    _MOD = {
        "Control_L": "ctrl",  "Control_R": "ctrl",
        "Shift_L":   "shift", "Shift_R":   "shift",
        "Alt_L":     "alt",   "Alt_R":     "alt",
        "Super_L":   "win",   "Super_R":   "win",
    }
    _ORDEM = ["ctrl", "shift", "alt", "win"]

    def __init__(self, parent, idx, dados):
        super().__init__(parent)
        self.title(f"  Botão #{idx + 1}")
        self.configure(bg=COR["surface"])
        self.resizable(False, False)
        self.grab_set()

        self.resultado = None
        self.teclas    = set()
        self.listener  = None
        self.teclas_ativas = set()

        w, h = 430, 330
        self.geometry(f"{w}x{h}")
        self.update_idletasks()
        px = parent.winfo_x() + (parent.winfo_width()  - w) // 2
        py = parent.winfo_y() + (parent.winfo_height() - h) // 2
        self.geometry(f"+{px}+{py}")

        self._construir(dados)

    def _construir(self, d):
        # Faixa colorida no topo
        tk.Frame(self, bg=COR["accent"], height=4).pack(fill="x")

        corpo = tk.Frame(self, bg=COR["surface"], padx=22, pady=16)
        corpo.pack(fill="both", expand=True)

        # ── Nome ──────────────────────────────────────────────────────────
        self._label(corpo, "Nome do Botão")
        self.e_nome = self._entry(corpo)
        self.e_nome.insert(0, d.get("nome", ""))

        # ── Imagem ────────────────────────────────────────────────────────
        self._label(corpo, "Ícone (caminho da imagem)")
        row = tk.Frame(corpo, bg=COR["surface"])
        row.pack(fill="x", pady=(2, 12))
        self.var_img = tk.StringVar(value=d.get("imagem", ""))
        tk.Entry(row, textvariable=self.var_img,
                 bg=COR["entry_bg"], fg=COR["text"], insertbackground=COR["text"],
                 font=("Segoe UI", 10), relief="flat", bd=6).pack(side="left", fill="x", expand=True)
        tk.Button(row, text=" … ", bg=COR["accent2"], fg=COR["text"],
                  relief="flat", cursor="hand2", activebackground=COR["accent"],
                  command=self._pick_img).pack(side="left", padx=(6, 0))

        # ── Atalho ────────────────────────────────────────────────────────
        self._label(corpo, "Atalho — clique aqui e pressione as teclas")
        self.var_atalho = tk.StringVar(value=d.get("atalho", ""))
        self.e_atalho = tk.Entry(corpo, textvariable=self.var_atalho,
                                 bg="#1a1a3a", fg=COR["ok"],
                                 insertbackground=COR["ok"],
                                 font=("Consolas", 13, "bold"),
                                 relief="flat", bd=6, cursor="hand2")
        self.e_atalho.pack(fill="x", pady=(2, 16))
        self.e_atalho.bind("<FocusIn>",    self._iniciar_listener_global)
        self.e_atalho.bind("<FocusOut>",   self._parar_listener_global)

        # ── Botões ────────────────────────────────────────────────────────
        row_btn = tk.Frame(corpo, bg=COR["surface"])
        row_btn.pack()
        tk.Button(row_btn, text="  Salvar  ", fg=COR["ok"], bg="#003322",
                  font=("Segoe UI", 10, "bold"), relief="flat", cursor="hand2",
                  activebackground="#004433", padx=8, pady=5,
                  command=self._ok).pack(side="left", padx=8)
        tk.Button(row_btn, text=" Cancelar ", fg=COR["accent"], bg="#200010",
                  font=("Segoe UI", 10, "bold"), relief="flat", cursor="hand2",
                  activebackground="#2a0015", padx=8, pady=5,
                  command=self.destroy).pack(side="left", padx=8)

    def _label(self, p, txt):
        tk.Label(p, text=txt, bg=COR["surface"], fg=COR["muted"],
                 font=("Segoe UI", 8)).pack(anchor="w")

    def _entry(self, p, **kw):
        e = tk.Entry(p, bg=COR["entry_bg"], fg=COR["text"],
                     insertbackground=COR["text"],
                     font=("Segoe UI", 11), relief="flat", bd=6, **kw)
        e.pack(fill="x", pady=(2, 12))
        return e

    def _norm(self, sym):
        return self._MOD.get(sym, sym.lower())

    def _iniciar_listener_global(self, ev):
        """Inicia captura global de teclas (inclui Win e Alt)."""
        self.var_atalho.set("")
        self.teclas.clear()
        self.teclas_ativas.clear()
        
        if KEYBOARD_DISPONIVEL and self.listener is None:
            try:
                # Registra listener global que captura TODAS as teclas
                self.listener = keyboard.on_press(self._ao_pressionar_keyboard, suppress=True)
            except Exception:
                pass

    def _parar_listener_global(self, ev):
        """Para captura global de teclas."""
        if KEYBOARD_DISPONIVEL and self.listener is not None:
            try:
                keyboard.remove_handler(self.listener)
            except Exception:
                pass
            self.listener = None
        self.teclas_ativas.clear()

    def _ao_pressionar_keyboard(self, event):
        """Callback quando uma tecla é pressionada globalmente."""
        try:
            # Só processa se o campo de atalho estiver em foco
            if self.focus_get() != self.e_atalho:
                return
            
            key_name = event.name.lower()
            
            # Mapeamento de teclas especiais para o formato esperado
            if 'ctrl' in key_name:
                tecla = 'ctrl'
            elif 'shift' in key_name:
                tecla = 'shift'
            elif 'alt' in key_name or key_name == 'alt gr':
                tecla = 'alt'
            elif 'windows' in key_name or key_name == 'cmd':
                tecla = 'win'
            else:
                # Teclas comuns - só adiciona se tiver modificador
                if self.teclas_ativas:
                    tecla = key_name
                else:
                    return
            
            if tecla not in self.teclas_ativas:
                self.teclas_ativas.add(tecla)
                self.teclas = self.teclas_ativas.copy()
                self._montar()
        except:
            pass

    def _montar(self):
        mods = [k for k in self._ORDEM if k in self.teclas]
        rest = sorted(k for k in self.teclas if k not in self._ORDEM)
        self.var_atalho.set("+".join(mods + rest))

    def _pick_img(self):
        p = filedialog.askopenfilename(
            title="Escolher ícone",
            filetypes=[("Imagens", "*.png *.jpg *.jpeg *.gif *.bmp *.ico"), ("Todos", "*.*")])
        if p:
            try:
                # Ler a imagem e converter para base64
                with open(p, "rb") as f:
                    img_data = f.read()
                
                # Determinar o tipo de imagem pela extensão
                ext = os.path.splitext(p)[1].lower()
                mime_types = {
                    '.png': 'image/png',
                    '.jpg': 'image/jpeg',
                    '.jpeg': 'image/jpeg',
                    '.gif': 'image/gif',
                    '.bmp': 'image/bmp',
                    '.ico': 'image/x-icon',
                }
                mime_type = mime_types.get(ext, 'image/png')
                
                # Codificar em base64
                b64_string = base64.b64encode(img_data).decode('utf-8')
                data_uri = f"data:{mime_type};base64,{b64_string}"
                
                self.var_img.set(data_uri)
            except Exception as e:
                pass

    def _ok(self):
        self._parar_listener_global(None)
        self.resultado = {
            "nome":   self.e_nome.get().strip(),
            "atalho": self.var_atalho.get().strip(),
            "imagem": self.var_img.get().strip(),
        }
        self.destroy()

    def destroy(self):
        """Garante que o listener seja parado ao fechar."""
        if KEYBOARD_DISPONIVEL and self.listener is not None:
            try:
                keyboard.remove_handler(self.listener)
            except Exception:
                pass
            self.listener = None
        super().destroy()

# ─── JANELA PRINCIPAL ────────────────────────────────────────────────────────

class WanderDeckConfig(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("WanderDeck Pro — Configuração")
        self.configure(bg=COR["bg"])
        self.resizable(True, True)
        self.minsize(480, 440)

        self.cfg     = carregar_config()
        self.widgets = {}

        self._topo()
        self._grade()
        self._rodape()

        for i in range(TOTAL_BUTTONS):
            self._refresh(i)

        self.bind("<Control-s>", lambda _: self._salvar())

    # ── Barra do topo ─────────────────────────────────────────────────────

    def _topo(self):
        tk.Frame(self, bg=COR["accent"], height=3).pack(fill="x")

        header = tk.Frame(self, bg=COR["surface"], pady=10)
        header.pack(fill="x")

        tk.Label(header, text="WanderDeck Pro",
                 bg=COR["surface"], fg=COR["accent"],
                 font=("Segoe UI", 15, "bold")).pack(side="left", padx=14)
        tk.Label(header, text="Editor de Configuração",
                 bg=COR["surface"], fg=COR["muted"],
                 font=("Segoe UI", 9)).pack(side="left")

        tk.Button(header, text="💾  Salvar  (Ctrl+S)",
                  bg=COR["accent2"], fg=COR["text"],
                  font=("Segoe UI", 9, "bold"), relief="flat",
                  activebackground=COR["accent"], cursor="hand2",
                  padx=10, pady=4, command=self._salvar
                  ).pack(side="right", padx=14)

        tk.Frame(header, bg=COR["border"], height=1).pack(fill="x", side="bottom")

    # ── Grade 4×4 ─────────────────────────────────────────────────────────

    def _grade(self):
        wrap = tk.Frame(self, bg=COR["bg"], padx=10, pady=10)
        wrap.pack(fill="both", expand=True)

        for r in range(GRID_ROWS):
            wrap.rowconfigure(r, weight=1)
        for c in range(GRID_COLS):
            wrap.columnconfigure(c, weight=1)

        for i in range(TOTAL_BUTTONS):
            r, c = divmod(i, GRID_COLS)
            btn = tk.Button(
                wrap,
                text=f"#{i+1}", wraplength=100, justify="center",
                relief="flat", bd=0,
                bg=COR["card"], fg=COR["muted"],
                activebackground=COR["card_hover"],
                font=("Segoe UI", 9), cursor="hand2",
                command=lambda idx=i: self._editar(idx),
            )
            btn.grid(row=r, column=c, padx=6, pady=6, sticky="nsew")
            btn.bind("<Enter>", lambda e, b=btn, n=i: self._h_on(b, n))
            btn.bind("<Leave>", lambda e, b=btn, n=i: self._h_off(b, n))
            self.widgets[i] = btn

    # ── Rodapé ────────────────────────────────────────────────────────────

    def _rodape(self):
        rod = tk.Frame(self, bg=COR["surface"], pady=5)
        rod.pack(fill="x", side="bottom")
        tk.Frame(rod, bg=COR["border"], height=1).pack(fill="x")
        inner = tk.Frame(rod, bg=COR["surface"])
        inner.pack(fill="x", padx=12, pady=(4, 0))
        self.lbl_status = tk.Label(inner, text="Pronto",
                                   bg=COR["surface"], fg=COR["ok"],
                                   font=("Segoe UI", 9))
        self.lbl_status.pack(side="left")
        tk.Label(inner, text="Clique em um botão para configurar",
                 bg=COR["surface"], fg=COR["muted"],
                 font=("Segoe UI", 9)).pack(side="right")

    # ── Hover ─────────────────────────────────────────────────────────────

    def _h_on(self, btn, idx):
        tem = bool(self.cfg["botoes"].get(str(idx), {}).get("nome"))
        btn.config(bg=COR["card_on"] if tem else COR["card_hover"])

    def _h_off(self, btn, idx):
        tem = bool(self.cfg["botoes"].get(str(idx), {}).get("nome"))
        btn.config(bg=COR["card_on"] if tem else COR["card"])

    # ── Lógica ────────────────────────────────────────────────────────────

    def _editar(self, idx):
        popup = PopupBotao(self, idx, self.cfg["botoes"].get(str(idx), {}))
        self.wait_window(popup)
        if popup.resultado is not None:
            self.cfg["botoes"][str(idx)] = popup.resultado
            salvar_config(self.cfg)
            self._refresh(idx)
            self._status(f"Botão #{idx+1} salvo.")

    def _refresh(self, idx):
        d   = self.cfg["botoes"].get(str(idx), {})
        btn = self.widgets[idx]
        nome   = d.get("nome", "").strip()
        atalho = d.get("atalho", "").strip()
        if nome:
            btn.config(text=nome + (f"\n{atalho}" if atalho else ""),
                       fg=COR["text"], bg=COR["card_on"])
        else:
            btn.config(text=f"#{idx+1}", fg=COR["muted"], bg=COR["card"])

    def _salvar(self):
        salvar_config(self.cfg)
        self._status("Configuração salva com sucesso!")

    def _status(self, msg, cor=None):
        self.lbl_status.config(text=msg, fg=cor or COR["ok"])
        self.after(3000, lambda: self.lbl_status.config(text="Pronto", fg=COR["ok"]))


# ─── ENTRY POINT ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = WanderDeckConfig()
    app.mainloop()
