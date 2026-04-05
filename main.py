# =============================================================================
# WanderDeck Pro — App Mobile (Kivy)
# Autor: G. Wander
# Dependências PC:  pip install kivy requests
# Para gerar APK:   veja buildozer.spec  (requer Linux/WSL/Colab)
# Execução (teste): python wanderdeck_mobile.py
# =============================================================================

import json
import os
import threading
import time

# ─── Kivy: desativa avisos antes de importar ─────────────────────────────────
os.environ.setdefault("KIVY_NO_ENV_CONFIG", "1")
os.environ.setdefault("KIVY_LOG_LEVEL", "warning")

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.utils import get_color_from_hex as hex_c
from kivy.metrics import dp

# ─── CONFIGURAÇÕES ────────────────────────────────────────────────────────────
TOTAL_BUTTONS = 16
GRID_COLS     = 4

# Arquivo local onde o IP do servidor é guardado no celular
# Altere se quiser salvar em outro caminho
IP_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "server_ip.json")

# ─── PALETA ──────────────────────────────────────────────────────────────────
P = dict(
    bg      = hex_c("#0f0f1a"),
    surface = hex_c("#1a1a2e"),
    card    = hex_c("#16213e"),
    card_on = hex_c("#0f3460"),
    accent  = hex_c("#e94560"),
    accent2 = hex_c("#533483"),
    text    = hex_c("#e0e0ff"),
    muted   = hex_c("#555577"),
    ok      = hex_c("#00d4aa"),
    border  = hex_c("#2a2a4a"),
)

# ─── PERSISTÊNCIA DE IP ───────────────────────────────────────────────────────

def ler_ip():
    """Retorna o dicionário {ip, port} salvo no celular."""
    if os.path.exists(IP_FILE):
        try:
            with open(IP_FILE) as f:
                return json.load(f)
        except Exception:
            pass
    return {"ip": "", "port": "5000"}

def salvar_ip(ip, port):
    with open(IP_FILE, "w") as f:
        json.dump({"ip": ip.strip(), "port": str(port).strip()}, f)

def url_base(info=None):
    if info is None:
        info = ler_ip()
    return f"http://{info['ip']}:{info['port']}"

# ─── HTTP HELPERS (sem dependência pesada) ───────────────────────────────────

def _fetch(path, method="GET", timeout=4):
    """Requisição HTTP simples usando urllib (já incluso no Python)."""
    import urllib.request
    import urllib.error
    info = ler_ip()
    url  = url_base(info) + path
    req  = urllib.request.Request(url, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, {}
    except Exception:
        return 0, {}

# ─── WIDGET: FUNDO COLORIDO ──────────────────────────────────────────────────

class BgWidget(Widget):
    """Widget que pinta o fundo com uma cor sólida."""
    def __init__(self, cor, **kw):
        super().__init__(**kw)
        self._cor = cor
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self._cor)
            Rectangle(pos=self.pos, size=self.size)

# ─── BOTÃO PERSONALIZADO ─────────────────────────────────────────────────────

class DeckButton(Button):
    """Botão da grade com cantos arredondados e feedback de toque."""

    def __init__(self, idx, nome, **kw):
        super().__init__(**kw)
        self.idx    = idx
        self.nome   = nome
        self.text   = nome or f"#{idx+1}"
        self.color  = P["text"]

        # Fonte responsiva
        self.font_size   = dp(12)
        self.bold        = True
        self.text_size   = (None, None)
        self.halign      = "center"
        self.valign      = "middle"
        self.padding     = (dp(6), dp(6))
        self.background_normal  = ""
        self.background_color   = (0, 0, 0, 0)   # Transparente — desenhamos manualmente

        self._cor_base = P["card_on"] if nome else P["card"]
        self.bind(pos=self._draw, size=self._draw,
                  on_press=self._press, on_release=self._release)

    def _draw(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self._cor_atual if hasattr(self, "_cor_atual") else self._cor_base)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(12)])

    def _press(self, *_):
        self._cor_atual = P["accent2"]
        self._draw()

    def _release(self, *_):
        self._cor_atual = self._cor_base
        self._draw()

    def feedback(self, ok: bool):
        """Pisca verde (ok) ou vermelho (erro) após o comando."""
        self._cor_atual = P["ok"] if ok else P["accent"]
        self._draw()
        Clock.schedule_once(lambda _: self._restore(), 0.55)

    def _restore(self, *_):
        self._cor_atual = self._cor_base
        self._draw()

# ─── TELA: GRADE DE BOTÕES ───────────────────────────────────────────────────

class TelaGrade(Screen):

    def __init__(self, **kw):
        super().__init__(**kw)
        self.botoes  = {}
        self._status = None
        self._construir()

    def _construir(self):
        raiz = BoxLayout(orientation="vertical", spacing=0, padding=0)

        # Fundo
        with raiz.canvas.before:
            Color(*P["bg"])
            self._bg_rect = Rectangle(pos=raiz.pos, size=raiz.size)
        raiz.bind(pos=lambda *_: setattr(self._bg_rect, "pos", raiz.pos),
                  size=lambda *_: setattr(self._bg_rect, "size", raiz.size))

        # ── Cabeçalho ────────────────────────────────────────────────────
        header = BoxLayout(size_hint_y=None, height=dp(52),
                           padding=[dp(14), dp(8)], spacing=dp(10))
        with header.canvas.before:
            Color(*P["surface"])
            self._hbg = Rectangle(pos=header.pos, size=header.size)
        header.bind(pos=lambda *_: setattr(self._hbg, "pos", header.pos),
                    size=lambda *_: setattr(self._hbg, "size", header.size))

        lbl_titulo = Label(text="WanderDeck Pro",
                           color=P["accent"],
                           bold=True, font_size=dp(15),
                           size_hint_x=1, halign="left")
        lbl_titulo.bind(size=lambda w, _: setattr(w, "text_size", w.size))
        header.add_widget(lbl_titulo)

        self._dot = Label(text="●", color=P["muted"],
                          font_size=dp(14), size_hint_x=None, width=dp(24))
        header.add_widget(self._dot)

        btn_cfg = Button(text="⚙", font_size=dp(18),
                         size_hint=(None, None), size=(dp(40), dp(40)),
                         background_normal="", background_color=(0,0,0,0),
                         color=P["muted"])
        btn_cfg.bind(on_release=lambda _: self._ir_config())
        header.add_widget(btn_cfg)

        raiz.add_widget(header)

        # ── Grade ─────────────────────────────────────────────────────────
        grade = GridLayout(cols=GRID_COLS,
                           padding=dp(10), spacing=dp(8))
        for i in range(TOTAL_BUTTONS):
            b = DeckButton(idx=i, nome="")
            b.bind(on_release=lambda btn, idx=i: self._tocar(idx, btn))
            self.botoes[i] = b
            grade.add_widget(b)

        raiz.add_widget(grade)

        # ── Rodapé ────────────────────────────────────────────────────────
        rodape = BoxLayout(size_hint_y=None, height=dp(30),
                           padding=[dp(10), dp(4)])
        with rodape.canvas.before:
            Color(*P["surface"])
            self._rbg = Rectangle(pos=rodape.pos, size=rodape.size)
        rodape.bind(pos=lambda *_: setattr(self._rbg, "pos", rodape.pos),
                    size=lambda *_: setattr(self._rbg, "size", rodape.size))

        self._lbl_status = Label(text="Conectando…",
                                  color=P["muted"], font_size=dp(11),
                                  halign="center")
        self._lbl_status.bind(size=lambda w, _: setattr(w, "text_size", w.size))
        rodape.add_widget(self._lbl_status)
        raiz.add_widget(rodape)

        self.add_widget(raiz)

    # ── Carrega nomes ao entrar na tela ───────────────────────────────────

    def on_enter(self, *_):
        threading.Thread(target=self._carregar_nomes, daemon=True).start()
        threading.Thread(target=self._loop_ping,      daemon=True).start()

    def _carregar_nomes(self):
        status, dados = _fetch("/api/config")
        if status == 200:
            botoes = dados.get("botoes", {})
            for i, b in self.botoes.items():
                d    = botoes.get(str(i), {})
                nome = d.get("nome", "").strip()
                Clock.schedule_once(lambda _, bt=b, n=nome: self._setar_nome(bt, n))

    def _setar_nome(self, btn, nome):
        btn.nome      = nome
        btn.text      = nome or f"#{btn.idx+1}"
        btn._cor_base = P["card_on"] if nome else P["card"]
        btn._draw()

    # ── Ping periódico ────────────────────────────────────────────────────

    def _loop_ping(self):
        while True:
            status, _ = _fetch("/api/ping")
            online = status == 200
            Clock.schedule_once(lambda _, ok=online: self._set_online(ok))
            time.sleep(8)

    def _set_online(self, online):
        self._dot.color          = P["ok"]    if online else P["accent"]
        self._lbl_status.text    = ("Conectado ao PC" if online
                                    else "PC desconectado — verifique a rede")
        self._lbl_status.color   = P["ok"] if online else P["accent"]

    # ── Tocar botão ───────────────────────────────────────────────────────

    def _tocar(self, idx, btn_widget):
        def _run():
            status, _ = _fetch(f"/api/executar/{idx}", method="POST")
            ok = (status == 200)
            Clock.schedule_once(lambda _: btn_widget.feedback(ok))
        threading.Thread(target=_run, daemon=True).start()

    # ── Ir para configurações ─────────────────────────────────────────────

    def _ir_config(self):
        self.manager.transition = SlideTransition(direction="left")
        self.manager.current    = "config"

# ─── TELA: CONFIGURAÇÃO DE IP ────────────────────────────────────────────────

class TelaConfig(Screen):

    def __init__(self, **kw):
        super().__init__(**kw)
        self._construir()

    def _construir(self):
        raiz = BoxLayout(orientation="vertical", padding=dp(20), spacing=dp(14))
        with raiz.canvas.before:
            Color(*P["bg"])
            self._bg = Rectangle(pos=raiz.pos, size=raiz.size)
        raiz.bind(pos=lambda *_: setattr(self._bg, "pos", raiz.pos),
                  size=lambda *_: setattr(self._bg, "size", raiz.size))

        # Título
        raiz.add_widget(Label(text="Configurar Servidor",
                               color=P["accent"], bold=True,
                               font_size=dp(18),
                               size_hint_y=None, height=dp(40)))

        raiz.add_widget(Label(
            text="IP do PC na rede local\n(Wi-Fi, LAN ou USB Hotspot)",
            color=P["muted"], font_size=dp(12),
            size_hint_y=None, height=dp(40),
            halign="center"))

        # Campos
        info = ler_ip()
        self.e_ip = self._campo(raiz, "Endereço IP  (ex: 192.168.1.10)", info["ip"])
        self.e_porta = self._campo(raiz, "Porta  (padrão: 5000)", info["port"])
        self.e_porta.input_filter = "int"

        # Botão testar
        self._lbl_teste = Label(text="", color=P["ok"],
                                font_size=dp(11), size_hint_y=None, height=dp(24))
        raiz.add_widget(self._lbl_teste)

        btn_testar = self._botao(raiz, "  Testar conexão  ",
                                  P["accent2"], P["text"], self._testar)

        raiz.add_widget(Widget())   # Espaçador

        btn_salvar = self._botao(raiz, "  Salvar e Voltar  ",
                                  P["ok"], P["surface"], self._salvar)

        btn_voltar = self._botao(raiz, "  Voltar  ",
                                  P["border"], P["muted"], self._voltar)

        self.add_widget(raiz)

    def _campo(self, parent, hint, valor=""):
        ti = TextInput(
            hint_text=hint, text=valor,
            multiline=False, font_size=dp(14),
            background_color=P["surface"],
            foreground_color=P["text"],
            cursor_color=P["ok"],
            hint_text_color=P["muted"],
            padding=[dp(12), dp(10)],
            size_hint_y=None, height=dp(48),
        )
        parent.add_widget(ti)
        return ti

    def _botao(self, parent, txt, bg, fg, cmd):
        b = Button(text=txt, color=fg,
                   background_normal="", background_color=bg,
                   font_size=dp(14), bold=True,
                   size_hint_y=None, height=dp(50))
        b.bind(on_release=lambda _: cmd())
        parent.add_widget(b)
        return b

    def _testar(self):
        ip   = self.e_ip.text.strip()
        port = self.e_porta.text.strip() or "5000"
        self._lbl_teste.text  = "Testando…"
        self._lbl_teste.color = P["muted"]

        def _run():
            import urllib.request
            url = f"http://{ip}:{port}/api/ping"
            try:
                with urllib.request.urlopen(url, timeout=4) as r:
                    ok = r.status == 200
            except Exception:
                ok = False
            def _ui(_):
                if ok:
                    self._lbl_teste.text  = f"Conectado em {ip}:{port}"
                    self._lbl_teste.color = P["ok"]
                else:
                    self._lbl_teste.text  = "Sem resposta — verifique o IP e o servidor"
                    self._lbl_teste.color = P["accent"]
            Clock.schedule_once(_ui)
        threading.Thread(target=_run, daemon=True).start()

    def _salvar(self):
        ip   = self.e_ip.text.strip()
        port = self.e_porta.text.strip() or "5000"
        if not ip:
            self._lbl_teste.text  = "Digite o IP do servidor."
            self._lbl_teste.color = P["accent"]
            return
        salvar_ip(ip, port)
        self._voltar()

    def _voltar(self):
        self.manager.transition = SlideTransition(direction="right")
        self.manager.current    = "grade"
        # Recarrega nomes com novo IP
        threading.Thread(
            target=self.manager.get_screen("grade")._carregar_nomes,
            daemon=True).start()

# ─── APP ─────────────────────────────────────────────────────────────────────

class WanderDeckApp(App):
    title = "WanderDeck Pro"

    def build(self):
        Window.clearcolor = P["bg"]

        sm = ScreenManager()
        sm.add_widget(TelaGrade(name="grade"))
        sm.add_widget(TelaConfig(name="config"))

        info = ler_ip()
        # Se ainda não tem IP configurado, abre direto nas configurações
        if not info["ip"]:
            sm.current = "config"
        else:
            sm.current = "grade"

        return sm


if __name__ == "__main__":
    WanderDeckApp().run()
