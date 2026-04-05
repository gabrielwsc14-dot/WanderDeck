# =============================================================================
# WanderDeck Pro — Editor Desktop (Tkinter)
# Interface local para programar botões sem precisar do servidor web
# Autor: G. Wander
# Execução: python wanderdeck_editor.py
# =============================================================================

import json
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
import threading
import time

# ─── CONFIGURAÇÃO ────────────────────────────────────────────────────────────

BASE_DIR = Path(__file__).parent
CONFIG_PATH = BASE_DIR / "config.json"
TOTAL_BUTTONS = 8 * 2  # 16 botões em 8x2

# ─── CORES E TEMAS ───────────────────────────────────────────────────────────

COLORS = {
    "bg": "#0f0f1a",
    "surface": "#1a1a2e",
    "accent": "#00d4aa",
    "accent_green": "#1ade88",
    "danger": "#e94560",
    "text_primary": "#e0e0ff",
    "text_secondary": "#a0a0d0",
    "text_muted": "#707090",
}

# ─── HELPERS ──────────────────────────────────────────────────────────────────

def carregar_config():
    """Carrega config.json."""
    if CONFIG_PATH.exists():
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"Erro ao carregar: {e}")
    
    return {
        "botoes": {
            str(i): {"nome": "", "atalho": "", "imagem": ""}
            for i in range(TOTAL_BUTTONS)
        }
    }

def salvar_config(config):
    """Salva config.json."""
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"Erro ao salvar: {e}")
        return False

# ─── APLICAÇÃO TKINTER ───────────────────────────────────────────────────────

class WanderDeckEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("WanderDeck Pro — Editor de Botões")
        self.root.geometry("900x700")
        self.root.configure(bg=COLORS["bg"])
        
        # Config do root para cores em tema escuro
        self.root.tk_setPalette(
            background=COLORS["bg"],
            foreground=COLORS["text_primary"],
            activeBackground=COLORS["surface"],
            activeForeground=COLORS["accent"]
        )
        
        self.config = carregar_config()
        self.botao_atual = 0
        self.capturando = False
        self.teclasCapturadas = []
        
        self.criar_interface()
        self.carregar_botao(0)
        
    def criar_interface(self):
        """Cria a interface gráfica."""
        # ─── FRAME PRINCIPAL ───────────────────────────────────────────────
        
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # ─── COLUNA ESQUERDA: GRADE DE BOTÕES ─────────────────────────────
        
        left_frame = ttk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        
        titulo_botoes = ttk.Label(left_frame, text="BOTÕES", foreground=COLORS["accent"])
        titulo_botoes.pack(pady=(0, 10))
        
        # Canvas com scrollbar para a grade
        canvas_frame = ttk.Frame(left_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(canvas_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.canvas = tk.Canvas(
            canvas_frame,
            bg=COLORS["surface"],
            highlightthickness=0,
            yscrollcommand=scrollbar.set,
            height=400,
            width=200
        )
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.canvas.yview)
        
        # Frame dentro do canvas para os botões
        self.button_frame = ttk.Frame(self.canvas)
        self.canvas_window = self.canvas.create_window(0, 0, window=self.button_frame, anchor=tk.NW)
        
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width))
        
        # Criar botões na grade
        self.button_widgets = []
        for i in range(TOTAL_BUTTONS):
            btn = tk.Button(
                self.button_frame,
                text=f"{i}\n📌",
                width=8,
                height=4,
                bg=COLORS["surface"],
                fg=COLORS["text_secondary"],
                activebackground=COLORS["accent"],
                command=lambda idx=i: self.selecionar_botao(idx)
            )
            btn.grid(row=i//2, column=i%2, padx=2, pady=2, sticky="nsew")
            self.button_widgets.append(btn)
        
        # Atualizar scroll region
        self.button_frame.update_idletasks()
        self.canvas.config(scrollregion=self.canvas.bbox("all"))
        
        # ─── COLUNA DIREITA: FORMULÁRIO ───────────────────────────────────
        
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        titulo_form = ttk.Label(right_frame, text="EDITAR BOTÃO", foreground=COLORS["accent"])
        titulo_form.pack(pady=(0, 10))
        
        # ─── Campo: ID ─────────────────────────────────────────────────────
        
        ttk.Label(right_frame, text="ID do Botão:").pack(anchor=tk.W)
        self.id_var = tk.StringVar()
        ttk.Entry(right_frame, textvariable=self.id_var, state="readonly", width=40).pack(fill=tk.X, pady=(0, 10))
        
        # ─── Campo: Nome ───────────────────────────────────────────────────
        
        ttk.Label(right_frame, text="Nome (máx. 20 caracteres):").pack(anchor=tk.W)
        self.name_var = tk.StringVar()
        name_entry = ttk.Entry(right_frame, textvariable=self.name_var, width=40)
        name_entry.pack(fill=tk.X, pady=(0, 10))
        name_entry.bind("<KeyRelease>", lambda e: self.atualizar_preview())
        
        # ─── Campo: Atalho ────────────────────────────────────────────────
        
        ttk.Label(right_frame, text="Atalho de Teclado:").pack(anchor=tk.W)
        
        hotkey_frame = ttk.Frame(right_frame)
        hotkey_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.hotkey_var = tk.StringVar()
        hotkey_entry = ttk.Entry(hotkey_frame, textvariable=self.hotkey_var, width=25, state="readonly")
        hotkey_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        self.capture_btn = tk.Button(
            hotkey_frame,
            text="🎯 Capturar",
            width=15,
            bg=COLORS["accent"],
            fg=COLORS["bg"],
            activebackground=COLORS["accent_green"],
            command=self.iniciar_captura
        )
        self.capture_btn.pack(side=tk.LEFT)
        
        # Status de captura
        self.capture_status = tk.StringVar(value="Pronto para capturar")
        ttk.Label(right_frame, textvariable=self.capture_status, foreground=COLORS["text_muted"]).pack(anchor=tk.W, pady=(0, 10))
        
        # ─── Campo: Ícone ─────────────────────────────────────────────────
        
        ttk.Label(right_frame, text="Ícone/Emoji (máx. 30 caracteres):").pack(anchor=tk.W)
        self.icon_var = tk.StringVar()
        icon_entry = ttk.Entry(right_frame, textvariable=self.icon_var, width=40)
        icon_entry.pack(fill=tk.X, pady=(0, 10))
        icon_entry.bind("<KeyRelease>", lambda e: self.atualizar_preview())
        
        # ─── Preview ────────────────────────────────────────────────────────
        
        ttk.Label(right_frame, text="Preview:", foreground=COLORS["accent"]).pack(anchor=tk.W, pady=(10, 5))
        
        preview_frame = tk.Frame(right_frame, bg=COLORS["surface"], height=100)
        preview_frame.pack(fill=tk.X, pady=(0, 10), padx=5, ipady=20)
        
        self.preview_icon = tk.Label(preview_frame, text="📌", font=("Arial", 32), bg=COLORS["surface"], fg=COLORS["text_primary"])
        self.preview_icon.pack()
        
        self.preview_name = tk.Label(preview_frame, text="Novo Botão", font=("Arial", 10), bg=COLORS["surface"], fg=COLORS["text_secondary"])
        self.preview_name.pack()
        
        # ─── Botões de Ação ────────────────────────────────────────────────
        
        button_frame = ttk.Frame(right_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        save_btn = tk.Button(
            button_frame,
            text="💾 Salvar Botão",
            bg=COLORS["accent"],
            fg=COLORS["bg"],
            activebackground=COLORS["accent_green"],
            command=self.salvar_botao,
            width=15
        )
        save_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        clear_btn = tk.Button(
            button_frame,
            text="🗑️  Limpar",
            bg=COLORS["surface"],
            fg=COLORS["danger"],
            activebackground=COLORS["danger"],
            command=self.limpar_formulario,
            width=15
        )
        clear_btn.pack(side=tk.LEFT)
        
        # ─── Botão Global: Salvar Tudo ────────────────────────────────────
        
        save_all_btn = tk.Button(
            main_frame,
            text="✅ Salvar Todas as Alterações",
            bg=COLORS["accent_green"],
            fg=COLORS["bg"],
            activebackground=COLORS["accent"],
            command=self.salvar_tudo,
            width=40,
            height=2
        )
        save_all_btn.pack(Side=tk.BOTTOM, pady=10, ipady=5)
    
    def selecionar_botao(self, idx):
        """Seleciona um botão e carrega seus dados."""
        self.botao_atual = idx
        
        # Atualizar visual
        for i, btn in enumerate(self.button_widgets):
            if i == idx:
                btn.config(bg=COLORS["accent"], fg=COLORS["bg"])
            else:
                btn.config(bg=COLORS["surface"], fg=COLORS["text_secondary"])
        
        self.carregar_botao(idx)
    
    def carregar_botao(self, idx):
        """Carrega dados de um botão no formulário."""
        dados = self.config["botoes"].get(str(idx), {})
        
        self.id_var.set(str(idx))
        self.name_var.set(dados.get("nome", ""))
        self.hotkey_var.set(dados.get("atalho", ""))
        self.icon_var.set(dados.get("imagem", ""))
        
        self.capture_status.set("Pronto para capturar")
        self.capturando = False
        
        self.atualizar_preview()
    
    def atualizar_preview(self):
        """Atualiza o preview do botão."""
        nome = self.name_var.get() or "Novo Botão"
        icon = self.icon_var.get() or "📌"
        
        self.preview_name.config(text=nome)
        self.preview_icon.config(text=icon)
    
    def iniciar_captura(self):
        """Inicia a captura de teclas."""
        if self.capturando:
            return
        
        self.capturando = True
        self.teclasCapturadas = []
        
        self.capture_btn.config(
            text="🛑 Capturando...",
            bg=COLORS["danger"],
            state=tk.DISABLED
        )
        self.capture_status.set("Pressione as teclas desejadas...")
        
        # Vincular eventos de teclado na janela raiz
        self.root.bind("<KeyPress>", self.manipular_tecla_captura, add="+")
        
        # Timeout de 5 segundos
        self.root.after(5000, self.finalizar_captura)
    
    def manipular_tecla_captura(self, event):
        """Manipula teclas durante captura."""
        if not self.capturando:
            return "break"
        
        # Mapeamento de teclas especiais
        tecla_map = {
            "Control_L": "ctrl",
            "Control_R": "ctrl",
            "Shift_L": "shift",
            "Shift_R": "shift",
            "Alt_L": "alt",
            "Alt_R": "alt",
            "Super_L": "win",
            "Super_R": "win",
            "space": "space",
            "Return": "return",
            "BackSpace": "backspace",
            "Delete": "delete",
            "Tab": "tab",
            "Escape": "escape",
            "Home": "home",
            "End": "end",
            "Page_Up": "pageup",
            "Page_Down": "pagedown",
            "Up": "up",
            "Down": "down",
            "Left": "left",
            "Right": "right",
            "F1": "f1", "F2": "f2", "F3": "f3", "F4": "f4",
            "F5": "f5", "F6": "f6", "F7": "f7", "F8": "f8",
            "F9": "f9", "F10": "f10", "F11": "f11", "F12": "f12",
        }
        
        # Resetar teclas capturadas a cada evento
        self.teclasCapturadas = []
        
        # Adicionar modificadores
        if event.state & 0x4:  # Ctrl
            self.teclasCapturadas.append("ctrl")
        if event.state & 0x1:  # Shift
            self.teclasCapturadas.append("shift")
        if event.state & 0x8:  # Alt
            self.teclasCapturadas.append("alt")
        
        # Adicionar tecla pressionada
        tecla = tecla_map.get(event.keysym, event.keysym.lower())
        
        # Se não for apenas modificador, finalizar captura
        if tecla not in ["control_l", "control_r", "shift_l", "shift_r", "alt_l", "alt_r", "super_l", "super_r"]:
            self.teclasCapturadas.append(tecla)
            self.finalizar_captura()
        else:
            # Mostrar status
            atalho = "+".join(self.teclasCapturadas) + " +"
            self.capture_status.set(f"Capturando: {atalho}")
        
        return "break"
    
    def finalizar_captura(self):
        """Finaliza a captura de teclas."""
        if not self.capturando:
            return
        
        self.capturando = False
        self.root.unbind("<KeyPress>")
        
        self.capture_btn.config(
            text="🎯 Capturar",
            bg=COLORS["accent"],
            state=tk.NORMAL
        )
        
        if self.teclasCapturadas:
            atalho = "+".join(self.teclasCapturadas)
            self.hotkey_var.set(atalho)
            self.capture_status.set(f"✓ Capturado: {atalho}")
            
            # Voltar ao normal em 2 segundos
            self.root.after(2000, lambda: self.capture_status.set("Pronto para capturar"))
        else:
            self.capture_status.set("Nenhuma tecla capturada")
    
    def salvar_botao(self):
        """Salva o botão editado."""
        nome = self.name_var.get().strip()
        atalho = self.hotkey_var.get().strip()
        icon = self.icon_var.get().strip()
        
        if not nome:
            messagebox.showwarning("Aviso", "Nome é obrigatório!")
            return
        
        if not atalho:
            messagebox.showwarning("Aviso", "Atalho é obrigatório!")
            return
        
        # Salvar no config
        self.config["botoes"][str(self.botao_atual)] = {
            "nome": nome,
            "atalho": atalho,
            "imagem": icon
        }
        
        if salvar_config(self.config):
            messagebox.showinfo("Sucesso", f"Botão {self.botao_atual} salvo com sucesso!")
            self.selecionar_botao(self.botao_atual)  # Recarregar
        else:
            messagebox.showerror("Erro", "Erro ao salvar botão!")
    
    def limpar_formulario(self):
        """Limpa o formulário."""
        self.name_var.set("")
        self.hotkey_var.set("")
        self.icon_var.set("")
        self.atualizar_preview()
    
    def salvar_tudo(self):
        """Salva tudo e exibe mensagem."""
        if salvar_config(self.config):
            messagebox.showinfo("Sucesso", "✓ Todas as alterações foram salvas!")
        else:
            messagebox.showerror("Erro", "Erro ao salvar!")

# ─── PONTO DE ENTRADA ────────────────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()
    app = WanderDeckEditor(root)
    root.mainloop()
